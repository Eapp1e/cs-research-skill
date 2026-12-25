#!/usr/bin/env python3
"""
Conditional-Persuasion Rebuttal Analyzer & Draft Linter P(Z=1 | X, Y) (v1.0).

Supports two complementary modes:
  1. Review Diagnosis & Matrix Scaffolding (`--reviews reviews_raw.md [--out rebuttal_matrix.md]`):
     - Parses multi-reviewer text (OpenReview / HotCRP / IEEE / Chinese journals) into R1.W1, R1.Q1...
     - Diagnoses each reviewer's Mindset Cluster X (X1 Open / X2 Skim / X3 Skeptic / X4 Harsh / X5 Purist)
     - Classifies every concern type & detects shared cross-reviewer concerns for Global Response
     - Pre-populates an executable `rebuttal_matrix.md`
  2. Rebuttal Draft Audit (`--reviews reviews_raw.md --draft response.md [--max-chars 5000] [--max-words 1000]`):
     - Verifies 100% R*.W*/Q* concern coverage
     - Flags defensive/blaming phrases (EN + ZH)
     - Blocks unresolved [TO RUN] / [TODO] / [TO VERIFY] numbers
     - Enforces venue character / word limits

Zero external dependencies (Python 3.8+ stdlib only).
"""

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

REVIEWER_HEADER_RE = re.compile(
    r"^(?:#{1,3}\s*)?(?:Reviewer\s*#?\s*(\d+|[A-Z])|R(\d+)\b|审稿人\s*(\d+|[一二三四五])|审稿意见\s*(\d+|[一二三四五]))",
    re.IGNORECASE,
)

MINDSET_SIGNALS: Dict[str, Tuple[str, List[str], str]] = {
    "X1_Constructive_Open": (
        "Constructive & Open",
        [r"\bwell[- ]written\b", r"\binteresting\b", r"\bglad to raise\b", r"\bwilling to increase\b", r"\bminor\b", r"\bsuggest(?:ion)?\b", r"值得肯定", r"建议补充"],
        "Deliver exact requested experiment/clarification + concrete revised snippet + warm concise thanks.",
    ),
    "X2_Skimming_Misunderstanding": (
        "Skimming / Misunderstanding",
        [r"\bunclear how\b", r"\bnot mentioned\b", r"\bdoes not (?:explain|report|show)\b", r"\bwhere is\b", r"\bmissed\b", r"未说明", r"不清楚是否"],
        "Zero blame! Thank reviewer for prompting clarity, point to exact existing Table/Section, and quote numbers directly.",
    ),
    "X3_Rigorous_Skeptic": (
        "Rigorous Skeptic / Empiricist",
        [r"\bablation\b", r"\bbaseline\b", r"\bstatistical\b", r"\bseed\b", r"\bfair comparison\b", r"\boverhead\b", r"\bscalab", r"消融", r"基线对比", r"统计显著"],
        "Lead with hard new numbers in a compact table, paired statistical tests, and controlled ablations; keep prose ultra-terse.",
    ),
    "X4_Harsh_Novelty_Dismissive": (
        "Harsh / Novelty-Dismissive",
        [r"\bincremental\b", r"\blimited novelty\b", r"\bstraightforward\b", r"\btrivial\b", r"\bjust a combination\b", r"\boverclaim\b", r"创新性不足", r"改进有限", r"简单拼接"],
        "Write primarily for the Area Chair & other reviewers: crisp 3-row technical differentiation table + non-trivial failure of naive A+B; stay impeccably factual.",
    ),
    "X5_Formal_Theory_Purist": (
        "Formal / Theory Purist",
        [r"\btheorem\b", r"\bproof\b", r"\bassumption\b", r"\bbound\b", r"\bconvergence\b", r"\bsoundness\b", r"\bcomplexity\b", r"证明", r"收敛性", r"理论界"],
        "Supply exact formal derivation / tightened bound / explicit assumption scope; acknowledge genuine boundary limits cleanly.",
    ),
}

CONCERN_RULES: List[Tuple[str, List[str]]] = [
    ("data_leakage_contamination", [r"\bcontaminat", r"\bleakage\b", r"\bdata leak", r"\btrain[- ]test overlap", r"数据泄露", r"数据污染"]),
    ("hyperparam_sensitivity", [r"\bhyperparam", r"\bsensitiv", r"\btuning\b", r"\bmagic number", r"超参", r"敏感性"]),
    ("missing_std_significance", [r"\bseed\b", r"\bstatist", r"\berror bar", r"\bvariance\b", r"\bp[- ]value", r"\bconfidence interval", r"统计显著", r"方差", r"多种子"]),
    ("qualitative_error_analysis", [r"\berror analysis", r"\bfailure case", r"\bqualitative", r"\bcase study", r"错误分析", r"失败案例"]),
    ("scalability_long_context", [r"\bscalab", r"\blarge[- ]scale", r"\blong[- ]context", r"\bmillion\b", r"可扩展", r"大规模"]),
    ("baseline_fairness", [r"\bbaseline", r"\bcompare", r"\bsota\b", r"\bfair", r"基线", r"对比方法"]),
    ("evidence_gap", [r"\bablation", r"\bdataset", r"\bexperiment", r"\bmissing result", r"消融", r"实验", r"数据集"]),
    ("novelty_positioning", [r"\bnovel", r"\bincremental", r"\bdiffer(?:ence|s)\b", r"\brelated work", r"\bprior work", r"创新", r"相关工作"]),
    ("efficiency_cost", [r"\blatency\b", r"\bmemory\b", r"\boverhead\b", r"\bcost\b", r"\bflops\b", r"\bruntime\b", r"开销", r"延迟", r"内存"]),
    ("theory_proof", [r"\btheorem\b", r"\bproof\b", r"\bbound\b", r"\bassumption", r"\bconverg", r"\bformal", r"定理", r"证明", r"复杂度"]),
    ("ethics_repro", [r"\bthreat model\b", r"\badaptive attack", r"\birb\b", r"\bethic", r"\breproduc", r"\banonym", r"威胁模型", r"伦理", r"复现"]),
    ("broader_impact_limitations", [r"\blimitation", r"\bbroader impact", r"\bsocietal", r"\bnegative impact", r"局限性", r"社会影响"]),
    ("scope_claim", [r"\boverclaim", r"\bgeneraliz", r"\bscope\b", r"夸大", r"泛化"]),
    ("presentation_figures", [r"\bfigure\b", r"\btable\b", r"\bplot\b", r"\blegend\b", r"\bfont\b", r"图不清", r"表格"]),
    ("writing_clarity", [r"\bunclear\b", r"\btypo", r"\bnotation\b", r"\bwriting\b", r"\bclarify\b", r"表述", r"符号"]),
]

DEFENSIVE_REBUTTAL_PATTERNS = [
    r"\byou misunderstood\b",
    r"\breviewer misunderstood\b",
    r"\bfailed to read\b",
    r"\byou missed\b",
    r"\bas we already clearly stated\b",
    r"\bas clearly shown in\b",
    r"\bobviously\b",
    r"您误解了",
    r"审稿人误解了",
    r"文中已经明确",
    r"您没有注意到",
]

VAGUE_PROMISE_PATTERNS = [
    r"\bwe will (?:add|include|conduct|run) (?:this|these|more|additional) (?:experiments?|ablations?|analysis) in the (?:camera[- ]ready|final version)\b",
    r"\bwe leave (?:this|it) (?:to|for) future work\b",
    r"\bcompletely solves?\b",
    r"将在终稿中补充实验",
]

UNRESOLVED_REBUTTAL_RE = re.compile(r"(\[TO\s*RUN[^\]]*\]|\[TODO[^\]]*\]|\[TO\s*VERIFY[^\]]*\]|\bTBD\b)", re.IGNORECASE)


def classify_concern(text: str) -> str:
    low = text.lower()
    for ctype, pats in CONCERN_RULES:
        if any(re.search(p, low) for p in pats):
            return ctype
    return "misunderstanding" if re.search(r"\bwhy\b|\bhow\b|\bdoes\b|是否|为何", low) else "other"


def diagnose_mindset(review_text: str) -> Tuple[str, str, List[str], str]:
    low = review_text.lower()
    best_id = "X3_Rigorous_Skeptic"
    best_hits: List[str] = []
    best_score = -1
    for cid, (label, pats, strat) in MINDSET_SIGNALS.items():
        hits = []
        for p in pats:
            m = re.search(p, low)
            if m:
                hits.append(m.group(0))
        if len(hits) > best_score:
            best_score = len(hits)
            best_id = cid
            best_hits = hits
    label, _, strat = MINDSET_SIGNALS[best_id]
    return best_id, label, best_hits, strat


def parse_reviews(raw_text: str) -> List[Dict[str, object]]:
    blocks: List[Tuple[str, List[str]]] = []
    cur_label = "R1"
    cur_lines: List[str] = []

    for ln in raw_text.splitlines():
        m = REVIEWER_HEADER_RE.match(ln.strip())
        if m:
            if cur_lines:
                blocks.append((cur_label, cur_lines))
            ident = next((g for g in m.groups() if g is not None), str(len(blocks) + 1))
            cur_label = f"R{ident}" if not str(ident).upper().startswith("R") else str(ident).upper()
            cur_lines = []
        else:
            cur_lines.append(ln)
    if cur_lines:
        blocks.append((cur_label, cur_lines))

    reviewers: List[Dict[str, object]] = []
    for r_id, lines in blocks:
        full_txt = "\n".join(lines).strip()
        if not full_txt:
            continue
        m_id, m_label, m_hits, m_strat = diagnose_mindset(full_txt)
        concerns: List[Dict[str, str]] = []
        mode = "W"
        w_idx = 0
        q_idx = 0
        for ln in lines:
            s = ln.strip()
            if not s:
                continue
            if re.match(r"^(?:#{1,4}\s*)?(?:Questions?|Q\b|问题)", s, re.IGNORECASE):
                mode = "Q"
                continue
            if re.match(r"^(?:#{1,4}\s*)?(?:Weaknesses?|Major\s+Comments?|不足|缺点|主要意见)", s, re.IGNORECASE):
                mode = "W"
                continue
            if re.match(r"^(?:#{1,4}\s*)?(?:Strengths?|Summary|优点|总结)", s, re.IGNORECASE):
                mode = "S"
                continue
            if mode == "S":
                continue

            # Explicit ID like W1: / Q1: / 1. / -
            m_item = re.match(r"^(?:[-*+]\s+)?(?:([WQ]\d+)[\.:：)\s]+|(\d+)[\.、:：)\s]+)(.+)$", s, re.IGNORECASE)
            if m_item:
                explicit = m_item.group(1)
                body = m_item.group(3).strip()
                if explicit:
                    cid = f"{r_id}.{explicit.upper()}"
                else:
                    if mode == "Q":
                        q_idx += 1
                        cid = f"{r_id}.Q{q_idx}"
                    else:
                        w_idx += 1
                        cid = f"{r_id}.W{w_idx}"
                concerns.append({"id": cid, "type": classify_concern(body), "summary": body[:200]})

        reviewers.append(
            {
                "reviewer": r_id,
                "mindset_id": m_id,
                "mindset_label": m_label,
                "signal_phrases": m_hits,
                "strategy_vector": m_strat,
                "concerns": concerns,
            }
        )
    return reviewers


def build_rebuttal_matrix_md(reviewers: List[Dict[str, object]], shared: Dict[str, List[str]]) -> str:
    lines = [
        "# Conditional-Persuasion Rebuttal Matrix $P(Z=1 \\mid X, Y)$",
        "",
        "## 1. Cross-Reviewer Mindset Diagnosis",
        "| Reviewer | Diagnosed Mindset ($X$) | Signal Phrases | Strategy Vector ($Y$) | Concerns |",
        "| :--- | :--- | :--- | :--- | :---: |",
    ]
    for r in reviewers:
        sigs = ", ".join(f"`{s}`" for s in r["signal_phrases"][:4]) or "_general_"
        lines.append(
            f"| **{r['reviewer']}** | `{r['mindset_id']}` ({r['mindset_label']}) | {sigs} | {r['strategy_vector']} | {len(r['concerns'])} |"
        )
    lines.append("")
    if shared:
        lines.append("## 2. Shared Cross-Reviewer Concerns (Global Response Candidates)")
        for ctype, cids in shared.items():
            lines.append(f"- **`{ctype}`** raised by {', '.join(cids)} -> Address once concisely in **Global Response**, then cross-reference per reviewer.")
        lines.append("")

    # Two-Audience Rebuttal: Area Chair / Meta-Reviewer Executive Brief
    harsh_revs = [r["reviewer"] for r in reviewers if r["mindset_id"] == "X4_Harsh_Novelty_Dismissive"]
    total_c = sum(len(r["concerns"]) for r in reviewers)
    lines.extend([
        "## 2B. Area Chair Executive Brief (Two-Audience Strategy)",
        f"- **Scope**: {len(reviewers)} reviewer(s), {total_c} concrete item(s), {len(shared)} shared cross-reviewer theme(s).",
        f"- **Score-Lever Priority**: Resolve shared themes first; {'anchor factual differentiation table for AC regarding ' + ', '.join(harsh_revs) if harsh_revs else 'deliver exact requested numbers and manuscript edits cleanly'}.",
        "- **AC Summary Template**: `We thank all reviewers and the AC. We resolved all shared concerns via (1) [new verified experiment/table], (2) [clarified formulation/proof], and (3) [concrete manuscript revisions highlighted in blue].`",
        "",
    ])

    lines.append("## 3. Per-Concern Execution Plan")
    for r in reviewers:
        for c in r["concerns"]:
            lines.extend(
                [
                    f"### `{c['id']}` ({c['type']})",
                    f"- **Reviewer Comment**: {c['summary']}",
                    f"- **Mindset Strategy ({r['mindset_label']})**: {r['strategy_vector']}",
                    "- **Direct Answer (Sentence 1)**: `[TODO: state bottom-line verdict up front]`",
                    "- **Evidence Pointer**: `[TO VERIFY: existing Table/Section OR [TO RUN: experiment]]`",
                    "- **Concrete Manuscript Revision**: `[TODO: exact section/table update]`",
                    "",
                ]
            )
    return "\n".join(lines)


def audit_rebuttal_draft(
    reviewers: List[Dict[str, object]], draft_path: Path, max_chars: int = 0, max_words: int = 0
) -> Dict[str, object]:
    draft_txt = draft_path.read_text(encoding="utf-8", errors="replace")
    errors: List[str] = []
    warnings: List[str] = []

    all_cids = [c["id"] for r in reviewers for c in r["concerns"]]
    missing_cids = [cid for cid in all_cids if cid.lower() not in draft_txt.lower()]
    for cid in missing_cids:
        errors.append(f"[UNADDRESSED-CONCERN] Review item '{cid}' is not explicitly referenced in rebuttal draft.")

    for m in UNRESOLVED_REBUTTAL_RE.finditer(draft_txt):
        errors.append(f"[UNRESOLVED-PLACEHOLDER] Rebuttal draft contains '{m.group(0)}' — resolve before submitting.")

    for pat in DEFENSIVE_REBUTTAL_PATTERNS:
        m = re.search(pat, draft_txt, re.IGNORECASE)
        if m:
            warnings.append(f"[DEFENSIVE-TONE] Avoid blaming/defensive phrase: '{m.group(0)}'.")

    for pat in VAGUE_PROMISE_PATTERNS:
        m = re.search(pat, draft_txt, re.IGNORECASE)
        if m:
            warnings.append(f"[VAGUE-PROMISE] Unsubstantiated deferral/over-promise: '{m.group(0)}' — supply concrete evidence or revised text now.")

    char_count = len(draft_txt)
    word_count = len(re.findall(r"[A-Za-z0-9'-]+|[\u4e00-\u9fff]", draft_txt))
    if max_chars > 0 and char_count > max_chars:
        errors.append(f"[CHAR-BUDGET-EXCEEDED] Rebuttal is {char_count} chars (venue limit: {max_chars} chars).")
    if max_words > 0 and word_count > max_words:
        errors.append(f"[WORD-BUDGET-EXCEEDED] Rebuttal is {word_count} words (venue limit: {max_words} words).")

    cov_pct = round(100.0 * (len(all_cids) - len(missing_cids)) / len(all_cids), 1) if all_cids else 100.0
    return {
        "total_concerns": len(all_cids),
        "addressed_concerns": len(all_cids) - len(missing_cids),
        "coverage_pct": cov_pct,
        "char_count": char_count,
        "word_count": word_count,
        "errors": errors,
        "warnings": warnings,
        "passed": len(errors) == 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze peer reviews with P(Z|X,Y), scaffold rebuttal_matrix.md & audit rebuttal drafts.")
    parser.add_argument("--reviews", "-r", type=Path, required=True, help="Raw external reviews markdown/text file")
    parser.add_argument("--out", "-o", type=Path, default=None, help="Output path for generated rebuttal_matrix.md")
    parser.add_argument("--draft", "-d", type=Path, default=None, help="Optional drafted rebuttal file to audit")
    parser.add_argument("--max-chars", type=int, default=0, help="Venue character limit (e.g., 5000 for OpenReview)")
    parser.add_argument("--max-words", type=int, default=0, help="Venue word limit")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Emit JSON report")
    args = parser.parse_args()

    if not args.reviews.exists():
        print(f"ERROR: Reviews file not found: {args.reviews}", file=sys.stderr)
        return 2

    reviewers = parse_reviews(args.reviews.read_text(encoding="utf-8", errors="replace"))
    by_type: Dict[str, List[str]] = defaultdict(list)
    by_type_revs: Dict[str, set] = defaultdict(set)
    for r in reviewers:
        for c in r["concerns"]:
            by_type[c["type"]].append(c["id"])
            by_type_revs[c["type"]].add(r["reviewer"])
    shared = {k: v for k, v in by_type.items() if len(by_type_revs[k]) >= 2}

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(build_rebuttal_matrix_md(reviewers, shared), encoding="utf-8")

    draft_audit = None
    if args.draft:
        if not args.draft.exists():
            print(f"ERROR: Draft file not found: {args.draft}", file=sys.stderr)
            return 2
        draft_audit = audit_rebuttal_draft(reviewers, args.draft, max_chars=args.max_chars, max_words=args.max_words)

    payload = {"reviewers": reviewers, "shared_concerns": shared, "draft_audit": draft_audit}
    if args.as_json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(f"=== Rebuttal Analyzer P(Z|X,Y) ({len(reviewers)} reviewer(s)) ===")
        for r in reviewers:
            print(f"  {r['reviewer']}: {r['mindset_id']} ({len(r['concerns'])} concerns) | signals={r['signal_phrases'][:4]}")
        if shared:
            print("  Shared concerns (Global Response):", shared)
        if args.out:
            print(f"  Generated matrix: {args.out}")
        if draft_audit:
            print(
                f"  Draft Audit: coverage={draft_audit['coverage_pct']}% | chars={draft_audit['char_count']} "
                f"| words={draft_audit['word_count']} | passed={draft_audit['passed']}"
            )
            for e in draft_audit["errors"]:
                print(f"    ERROR: {e}")
            for w in draft_audit["warnings"]:
                print(f"    WARN:  {w}")
    if draft_audit is not None:
        return 0 if draft_audit["passed"] else 1
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())

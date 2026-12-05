#!/usr/bin/env python3
"""
Stage 1 Idea Card & Research Contract Auditor (GATE 1 Validator, v1.0).

Deterministically validates `idea_card.md` and `research_contract.md` before expensive
experiments or drafting begin:
  1. Verbatim original user query preserved (non-empty, no [TODO]).
  2. All 5 "Higher / Faster / Stronger" dimensions scored (1.0-5.0) and compared
     against target venue tier minimum thresholds (Tier S/A vs B vs C/ZH vs 0).
  3. Concrete 48-hour Falsification Kill Test (`H1` + `H0`) present without TODOs.
  4. Research Contract has >=2 closest prior-work differentiations, concrete claims C1..Ck,
     target venue ladder, and explicit human approval sign-off (`[x]`).
  5. Outputs PASS / PIVOT / KILL verdict with concrete tier-recalibration advice.

Zero external dependencies (Python 3.8+ stdlib only).
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

TIER_MIN_BARS: Dict[str, Dict[str, float]] = {
    "S": {"significance": 4.5, "novelty": 4.5, "soundness": 4.0, "feasibility": 4.0, "defensibility": 4.5},
    "A": {"significance": 4.0, "novelty": 4.0, "soundness": 4.0, "feasibility": 4.0, "defensibility": 4.0},
    "B": {"significance": 3.0, "novelty": 3.0, "soundness": 3.5, "feasibility": 4.0, "defensibility": 3.5},
    "C": {"significance": 3.0, "novelty": 2.5, "soundness": 3.0, "feasibility": 4.0, "defensibility": 3.0},
    "ZH": {"significance": 3.0, "novelty": 3.0, "soundness": 3.5, "feasibility": 4.0, "defensibility": 3.0},
    "0": {"significance": 2.5, "novelty": 2.5, "soundness": 2.5, "feasibility": 3.5, "defensibility": 2.5},
}

DIM_PATTERNS: List[Tuple[str, re.Pattern]] = [
    ("significance", re.compile(r"(?:Problem\s+Significance|Significance|问题重要性)[^\n:]*:\s*`?(\d+(?:\.\d+)?)\s*/\s*5`?", re.IGNORECASE)),
    ("novelty", re.compile(r"(?:Core\s+Mechanism\s+Novelty|Core\s+Mechanism\s+Delta|Novelty|创新性)[^\n:]*:\s*`?(\d+(?:\.\d+)?)\s*/\s*5`?", re.IGNORECASE)),
    ("soundness", re.compile(r"(?:Causal\s*/\s*Theoretical\s+Soundness|Theoretical\s*/\s*Causal\s+Soundness|Soundness|理论.*?合理性)[^\n:]*:\s*`?(\d+(?:\.\d+)?)\s*/\s*5`?", re.IGNORECASE)),
    ("feasibility", re.compile(r"(?:Resource\s+Feasibility|Verifiability\s*&\s*Resource\s+Feasibility|Feasibility|可行性)[^\n:]*:\s*`?(\d+(?:\.\d+)?)\s*/\s*5`?", re.IGNORECASE)),
    ("defensibility", re.compile(r"(?:Defensibility\s+vs\s+(?:Closest\s+)?Prior\s+Art|Defensibility|差异化防御)[^\n:]*:\s*`?(\d+(?:\.\d+)?)\s*/\s*5`?", re.IGNORECASE)),
]

TODO_RE = re.compile(r"\[TODO[^\]]*\]|\bTBD\b", re.IGNORECASE)


def suggest_best_fit_tier(scores: Dict[str, float]) -> str:
    if len(scores) < 5:
        return "UNKNOWN"
    for tier in ("S", "A", "B", "C", "0"):
        bars = TIER_MIN_BARS[tier]
        if all(scores[k] >= bars[k] for k in bars):
            return tier
    return "0 (Workshop / Needs Reframe)"


def audit_stage1(project_root: Path, tier_override: str = "") -> Dict[str, object]:
    root = project_root.resolve()
    state_path = root / "paper_state.json"
    idea_path = root / "idea_card.md"
    contract_path = root / "research_contract.md"

    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
    target_tier = (tier_override or state.get("venue_plan", {}).get("primary", {}).get("tier") or "A").upper()
    if target_tier not in TIER_MIN_BARS:
        target_tier = "A"

    errors: List[str] = []
    warnings: List[str] = []
    scores: Dict[str, float] = {}

    # 1. Audit idea_card.md
    if not idea_path.exists():
        errors.append("[MISSING-FILE] idea_card.md not found.")
    else:
        idea_txt = idea_path.read_text(encoding="utf-8", errors="replace")
        # Check verbatim query (EN or ZH)
        m_q = re.search(r"##\s*(?:Original User Query|原始(?:用户)?(?:需求|问题|意图))[^\n]*\n([\s\S]*?)(?:\n##|\Z)", idea_txt, re.IGNORECASE)
        if not m_q or not m_q.group(1).strip() or TODO_RE.search(m_q.group(1)):
            errors.append("[IDEA-QUERY] Verbatim Original User Query is missing or contains [TODO].")

        # Extract 5-dim scores
        for dim, pat in DIM_PATTERNS:
            m = pat.search(idea_txt)
            if not m:
                errors.append(f"[IDEA-SCORE-MISSING] Missing 1-5 score for dimension '{dim}' in idea_card.md.")
            else:
                val = float(m.group(1))
                if not (0.0 <= val <= 5.0):
                    errors.append(f"[IDEA-SCORE-RANGE] Dimension '{dim}' score {val} out of [0, 5] range.")
                else:
                    scores[dim] = val

        # Check Falsification Kill Test (H1 & H0, EN or ZH)
        m_f = re.search(r"##\s*(?:48-Hour Falsification|Falsification|证伪(?:实验|测试|计划))[^\n]*\n([\s\S]*?)(?:\n##|\Z)", idea_txt, re.IGNORECASE)
        if not m_f or TODO_RE.search(m_f.group(1)):
            errors.append("[FALSIFICATION-MISSING] 48-Hour Falsification Kill Test (H1/H0) is missing or contains [TODO].")
        else:
            fbody = m_f.group(1)
            if not re.search(r"\bH1\b|Hypothesis|主假设", fbody, re.IGNORECASE) or not re.search(r"\bH0\b|Null|零假设|替代解释", fbody, re.IGNORECASE):
                warnings.append("[FALSIFICATION-INCOMPLETE] Falsification block should state both primary hypothesis (H1) and null/alternative explanation (H0).")

    # Compare 5-dim scores against target tier bar
    below_bar: List[str] = []
    bars = TIER_MIN_BARS[target_tier]
    for dim, min_val in bars.items():
        if dim in scores and scores[dim] < min_val:
            below_bar.append(f"{dim}={scores[dim]}/5 (Tier {target_tier} min={min_val})")

    best_fit = suggest_best_fit_tier(scores)
    if below_bar:
        warnings.append(
            f"[TIER-MISMATCH] Idea scores below Tier {target_tier} thresholds: {', '.join(below_bar)}. "
            f"Best calibrated fit: Tier {best_fit}."
        )

    # 2. Audit research_contract.md
    human_approved = False
    competitor_count = 0
    claim_count = 0
    if not contract_path.exists():
        errors.append("[MISSING-FILE] research_contract.md not found.")
    else:
        ctxt = contract_path.read_text(encoding="utf-8", errors="replace")
        todo_hits = TODO_RE.findall(ctxt)
        if todo_hits:
            errors.append(f"[CONTRACT-TODO] research_contract.md still contains {len(todo_hits)} unresolved [TODO]/TBD placeholder(s).")

        # Count concrete closest prior works (numbered list under Closest Prior Works)
        m_comp = re.search(r"Closest[^\n]*Prior Works[^\n]*\n([\s\S]*?)(?:\n##|\Z)", ctxt, re.IGNORECASE)
        if m_comp:
            for ln in m_comp.group(1).splitlines():
                if re.match(r"^\s*\d+\.\s+\S+", ln) and not TODO_RE.search(ln) and "[Author" not in ln:
                    competitor_count += 1
        if competitor_count < 2:
            errors.append(f"[CONTRACT-COMPETITORS] Need >=2 concrete closest prior works with checkable differences (found {competitor_count}).")

        # Count planned contributions C1..Ck
        m_clm = re.search(r"Planned Contributions[^\n]*\n([\s\S]*?)(?:\n##|\Z)", ctxt, re.IGNORECASE)
        if m_clm:
            for ln in m_clm.group(1).splitlines():
                if re.match(r"^\s*[-*]\s+\*\*C\d+\*\*", ln) and not TODO_RE.search(ln) and "[...]" not in ln:
                    claim_count += 1
        if claim_count < 1:
            errors.append("[CONTRACT-CLAIMS] Need at least 1 concrete planned contribution (C1..Ck) without placeholders.")

        # Human Gate 1 sign-off check
        human_approved = bool(re.search(r"-\s*\[[xX]\]\s*Scope,\s*venue\s*tier", ctxt, re.IGNORECASE))
        if not human_approved:
            warnings.append("[GATE1-UNSIGNED] Human approval checkbox in research_contract.md is not yet checked (`[x]`).")

    # Determine Verdict: PASS / PIVOT / KILL
    avg_score = round(sum(scores.values()) / len(scores), 2) if scores else 0.0
    if scores and (scores.get("feasibility", 5.0) < 2.0 or scores.get("defensibility", 5.0) < 2.0 or avg_score < 2.3):
        verdict = "KILL"
    elif below_bar or len(errors) > 0:
        verdict = "PIVOT" if (below_bar and not errors) else "BLOCKED"
    else:
        verdict = "PASS"

    return {
        "target_tier": target_tier,
        "best_fit_tier": best_fit,
        "scores": scores,
        "avg_score": avg_score,
        "competitors_verified": competitor_count,
        "planned_contributions": claim_count,
        "human_gate1_signed": human_approved,
        "verdict": verdict,
        "errors": errors,
        "warnings": warnings,
        "passed": verdict == "PASS",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Stage 1 idea_card.md and research_contract.md (GATE 1).")
    parser.add_argument("--project", "-p", type=Path, required=True, help="Path to paper project root")
    parser.add_argument("--tier", "-t", default="", help="Override target tier (S/A/B/C/ZH/0)")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    if not args.project.exists():
        print(f"ERROR: Project directory not found: {args.project}", file=sys.stderr)
        return 2

    res = audit_stage1(args.project, tier_override=args.tier)
    if args.as_json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"=== Stage 1 Idea & Research Contract Audit (Target Tier `{res['target_tier']}`) ===")
        print(
            f"Verdict: {res['verdict']} | Avg 5-Dim Score: {res['avg_score']}/5 "
            f"| Best-Fit Tier: {res['best_fit_tier']} | Competitors: {res['competitors_verified']} "
            f"| Contributions: {res['planned_contributions']} | Gate-1 Signed: {res['human_gate1_signed']}"
        )
        if res["errors"]:
            print("\nERRORS (Blocking):")
            for e in res["errors"]:
                print(f"  - {e}")
        if res["warnings"]:
            print("\nWARNINGS / ADVICE:")
            for w in res["warnings"]:
                print(f"  - {w}")
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())

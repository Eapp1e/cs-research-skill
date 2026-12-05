#!/usr/bin/env python3
"""
Unified CS Paper Gate Runner & Submission Readiness Auditor v2.0.

Orchestrates ALL deterministic local auditors across the full 8-stage publishing lifecycle:
  - Stage S1 (`--stage S1`): Idea Card & Research Contract (`idea_and_contract_auditor`)
  - Stage S2 (`--stage S2`): Literature Evidence Ledger & MECE Positioning (`lit_evidence_auditor`)
  - Stage S6/S7 (`--stage S6`, default): Full Submission Readiness Bundle:
      1. Workspace artifact completeness
      2. Prose / De-AI / Acronyms / Term Drift / Cross-Refs / Double-Blind (`draft_quality_checker v3.0`)
      3. BibTeX & Citation Integrity (`bib_citation_auditor v2.0`)
      4. Claim-Evidence, Raw Logs, Abstract-vs-Body & Code Hyperparams (`claim_evidence_validator v3.0`)
      5. Equations, Symbols & Formula-vs-Code Reduction/StopGrad (`formula_code_auditor`)
      6. Images, PDF/SVG Anonymity Metadata & Subfield-Mandatory Sections (`submission_and_artifact_auditor`)
  - Stage S7B (`--stage S7B`): Rebuttal Coverage, Tone & Budget Audit (`rebuttal_analyzer`)
  - Stage S8 (`--stage S8`): Camera-Ready Code & Open-Source Artifact Audit (`submission_and_artifact_auditor --mode artifact`)

Supports `--advance` to safely mark approved gates in `paper_state.json` ONLY when the gate passes!

Zero external dependencies (Python 3.8+ stdlib only).
"""

import argparse
import datetime
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

from _checks import bib as bib_citation_auditor
from _checks import claims as claim_evidence_validator
from _checks import draft as draft_quality_checker
from _checks import formula as formula_code_auditor
from _checks import idea as idea_and_contract_auditor
from _checks import lit as lit_evidence_auditor
from _checks import submission as submission_and_artifact_auditor
import rebuttal as rebuttal_analyzer


def _update_state(state_path: Path, state: Dict[str, object], event: Dict[str, object], advance_gate: Optional[str] = None, next_stage: Optional[str] = None) -> None:
    if not state_path.exists():
        return
    state.setdefault("history", []).append(event)
    if advance_gate:
        state.setdefault("gates_approved", {})[advance_gate] = True
    if next_stage:
        state["current_stage"] = next_stage
    state_path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def run_gate_bundle(
    project_root: Path,
    stage: str = "S6",
    anonymity: bool = False,
    online_bib: bool = False,
    code_dir: Optional[Path] = None,
    strict_lit: bool = False,
    write_report: bool = True,
    advance: bool = False,
) -> Dict[str, object]:
    root = project_root.resolve()
    st_upper = stage.upper()
    today = datetime.date.today().isoformat()
    state_path = root / "paper_state.json"
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}

    # Stage S1 Gate: Idea & Research Contract
    if st_upper == "S1":
        res_s1 = idea_and_contract_auditor.audit_stage1(root)
        if write_report:
            _update_state(
                state_path,
                state,
                {"date": today, "event": "gate_s1_audit", "verdict": res_s1["verdict"]},
                advance_gate="gate_1_research_contract" if (advance and res_s1["passed"] and res_s1["human_gate1_signed"]) else None,
                next_stage="S2" if (advance and res_s1["passed"] and res_s1["human_gate1_signed"]) else None,
            )
        return {"stage": "S1", "verdict": res_s1["verdict"], "readiness_score": 100 if res_s1["passed"] else 40, "blocking_errors": len(res_s1["errors"]), "warnings": len(res_s1["warnings"]), "detail": res_s1}

    # Stage S2 Gate: Literature Ledger & Positioning
    if st_upper == "S2":
        res_s2 = lit_evidence_auditor.audit_literature(root)
        verdict = "READY" if res_s2["passed"] else "BLOCKED"
        if write_report:
            _update_state(state_path, state, {"date": today, "event": "gate_s2_audit", "verdict": verdict}, next_stage="S3" if (advance and res_s2["passed"]) else None)
        return {"stage": "S2", "verdict": verdict, "readiness_score": 100 if res_s2["passed"] else 40, "blocking_errors": len(res_s2["errors"]), "warnings": len(res_s2["warnings"]), "detail": res_s2}

    # Stage S7B Gate: Rebuttal Audit
    if st_upper == "S7B":
        rev_raw = root / "rebuttal" / "reviews_raw.md"
        reb_draft = root / "rebuttal" / "response.md"
        if not rev_raw.exists() or not reb_draft.exists():
            return {"stage": "S7B", "verdict": "BLOCKED", "readiness_score": 0, "blocking_errors": 1, "warnings": 0, "detail": {"errors": ["Need both rebuttal/reviews_raw.md and rebuttal/response.md"]}}
        revs = rebuttal_analyzer.parse_reviews(rev_raw.read_text(encoding="utf-8", errors="replace"))
        da = rebuttal_analyzer.audit_rebuttal_draft(revs, reb_draft)
        verdict = "READY" if da["passed"] else "BLOCKED"
        if write_report:
            _update_state(state_path, state, {"date": today, "event": "gate_s7b_rebuttal", "verdict": verdict}, advance_gate="gate_5_submission_or_rebuttal" if (advance and da["passed"]) else None)
        return {"stage": "S7B", "verdict": verdict, "readiness_score": 100 if da["passed"] else 40, "blocking_errors": len(da["errors"]), "warnings": len(da["warnings"]), "detail": da}

    # Stage S8 Gate: Open-Source Artifact Release
    if st_upper == "S8":
        target_code = code_dir if code_dir else (root / "code" if (root / "code").exists() else root)
        res_s8 = submission_and_artifact_auditor.audit_artifact(target_code)
        verdict = "READY" if (res_s8["passed"] and len(res_s8["warnings"]) <= 1) else ("NEEDS_POLISH" if res_s8["passed"] else "BLOCKED")
        if write_report:
            _update_state(state_path, state, {"date": today, "event": "gate_s8_artifact", "verdict": verdict}, next_stage="S8_DONE" if (advance and res_s8["passed"]) else None)
        return {"stage": "S8", "verdict": verdict, "readiness_score": max(0, 100 - len(res_s8["errors"]) * 20 - len(res_s8["warnings"]) * 5), "blocking_errors": len(res_s8["errors"]), "warnings": len(res_s8["warnings"]), "detail": res_s8}

    # Default Stage S6 / S7: Full Submission Readiness Bundle
    lang = state.get("language", "auto")
    if anonymity is False and state.get("venue_plan", {}).get("primary", {}).get("double_blind"):
        anonymity = True

    paper_dir = root / "paper"
    bib_path = paper_dir / "refs.bib"
    map_path = root / "claim_evidence_map.md"
    results_dir = root / "experiments" / "results"
    eff_code = code_dir if code_dir else (root / "code" if (root / "code").exists() else None)

    missing_artifacts: List[str] = []
    for rel in ("paper_state.json", "research_contract.md", "paper_story.md", "claim_evidence_map.md", "paper/main.tex", "paper/refs.bib"):
        if not (root / rel).exists():
            missing_artifacts.append(rel)

    fig_files = list((root / "figures" / "out").glob("*.pdf")) + list((root / "figures" / "out").glob("*.png")) if (root / "figures" / "out").exists() else []

    draft_res = draft_quality_checker.check_target(paper_dir, lang=lang, anonymity=anonymity) if paper_dir.exists() else {"errors": ["Missing paper/"], "warnings": [], "metrics": {}, "passed": False}
    bib_res = bib_citation_auditor.audit(paper_dir, bib_path, online=online_bib) if (paper_dir.exists() and bib_path.exists()) else {"errors": ["Missing paper/refs.bib"], "warnings": [], "bib_entries": 0, "cited_keys": 0, "passed": False}
    claim_res = claim_evidence_validator.validate(map_path, root, results_dir, paper_dir=paper_dir, code_dir=eff_code) if map_path.exists() else {"errors": ["Missing claim_evidence_map.md"], "warnings": [], "coverage_pct": 0.0, "passed": False}
    formula_res = formula_code_auditor.audit_formulas_and_code(paper_dir, code_dir=eff_code) if paper_dir.exists() else {"errors": [], "warnings": [], "equations_found": 0, "passed": True}
    sub_res = submission_and_artifact_auditor.audit_submission(root, double_blind=anonymity)
    lit_res = lit_evidence_auditor.audit_literature(root) if strict_lit else {"errors": [], "warnings": [], "passed": True}

    blocking_errors = (
        len(missing_artifacts)
        + len(draft_res.get("errors", []))
        + len(bib_res.get("errors", []))
        + len(claim_res.get("errors", []))
        + len(formula_res.get("errors", []))
        + len(sub_res.get("errors", []))
        + len(lit_res.get("errors", []))
    )
    total_warnings = (
        len(draft_res.get("warnings", []))
        + len(bib_res.get("warnings", []))
        + len(claim_res.get("warnings", []))
        + len(formula_res.get("warnings", []))
        + len(sub_res.get("warnings", []))
        + len(lit_res.get("warnings", []))
    )

    score = 100
    score -= min(40, len(missing_artifacts) * 10)
    score -= min(30, len(draft_res.get("errors", [])) * 8)
    score -= min(25, len(bib_res.get("errors", [])) * 8)
    score -= min(30, len(claim_res.get("errors", [])) * 10)
    score -= min(20, len(formula_res.get("errors", [])) * 10)
    score -= min(25, len(sub_res.get("errors", [])) * 10)
    score -= min(20, len(lit_res.get("errors", [])) * 8)
    score -= min(20, total_warnings * 2)
    if not fig_files:
        score -= 5
    score = max(0, score)

    if blocking_errors == 0 and total_warnings <= 2 and score >= 85:
        verdict = "READY"
    elif blocking_errors == 0:
        verdict = "NEEDS_POLISH"
    else:
        verdict = "BLOCKED"

    summary = {
        "stage": st_upper,
        "project": str(root),
        "title": state.get("project_title", root.name),
        "subfield": state.get("cs_subfield", "?"),
        "tier": state.get("venue_plan", {}).get("primary", {}).get("tier", "?"),
        "language": lang,
        "double_blind_checked": anonymity,
        "readiness_score": score,
        "verdict": verdict,
        "blocking_errors": blocking_errors,
        "warnings": total_warnings,
        "figures_rendered": len(fig_files),
        "missing_artifacts": missing_artifacts,
        "draft_audit": draft_res,
        "bib_audit": {k: v for k, v in bib_res.items() if k != "l3_citing_contexts"},
        "claim_audit": claim_res,
        "formula_audit": formula_res,
        "submission_audit": sub_res,
        "lit_audit": lit_res if strict_lit else None,
    }

    if write_report:
        md_lines = [
            f"# Submission Readiness & Gate Audit Bundle v2.0 ({today})",
            "",
            f"- **Project**: `{summary['title']}` (`{summary['subfield']}` · Tier `{summary['tier']}` · Lang `{lang}`)",
            f"- **Verdict**: **`{verdict}`** | **Readiness Score**: **`{score}/100`**",
            f"- **Blocking Errors**: `{blocking_errors}` | **Warnings**: `{total_warnings}` | **Double-Blind**: `{anonymity}` | **Figures**: `{len(fig_files)}`",
            "",
            "## 1. Multi-Gate Scorecard",
            "| Gate | Passed | Errors | Warnings |",
            "| :--- | :---: | :---: | :---: |",
            f"| Workspace Artifacts | {'PASS' if not missing_artifacts else 'FAIL'} | {len(missing_artifacts)} | 0 |",
            f"| Prose / De-AI / Acronyms / Refs / Anonymity | {'PASS' if draft_res['passed'] else 'FAIL'} | {len(draft_res['errors'])} | {len(draft_res['warnings'])} |",
            f"| BibTeX & Citations | {'PASS' if bib_res['passed'] else 'FAIL'} | {len(bib_res['errors'])} | {len(bib_res['warnings'])} |",
            f"| Claim–Evidence, Logs & Code Hyperparams | {'PASS' if claim_res['passed'] else 'FAIL'} | {len(claim_res['errors'])} | {len(claim_res['warnings'])} |",
            f"| Formulas, Notation & Code Alignment | {'PASS' if formula_res['passed'] else 'FAIL'} | {len(formula_res['errors'])} | {len(formula_res['warnings'])} |",
            f"| Submission Preflight (Images/PDF-Meta/Subfield) | {'PASS' if sub_res['passed'] else 'FAIL'} | {len(sub_res['errors'])} | {len(sub_res['warnings'])} |",
            "",
        ]
        all_errs = (
            [f"[MISSING-ARTIFACT] {m}" for m in missing_artifacts]
            + draft_res["errors"] + bib_res["errors"] + claim_res["errors"]
            + formula_res["errors"] + sub_res["errors"] + lit_res["errors"]
        )
        all_warns = (
            draft_res["warnings"] + bib_res["warnings"] + claim_res["warnings"]
            + formula_res["warnings"] + sub_res["warnings"] + lit_res["warnings"]
        )
        if all_errs:
            md_lines.append("## 2. Blocking Errors (P0 — Must Fix Before Submission)")
            md_lines.extend(f"- {e}" for e in all_errs)
            md_lines.append("")
        if all_warns:
            md_lines.append("## 3. Warnings (P1/P2 — Polish)")
            md_lines.extend(f"- {w}" for w in all_warns[:50])
            md_lines.append("")

        reviews_dir = root / "reviews"
        reviews_dir.mkdir(parents=True, exist_ok=True)
        (reviews_dir / "audit_bundle.md").write_text("\n".join(md_lines), encoding="utf-8")

        _update_state(
            state_path,
            state,
            {"date": today, "event": f"gate_{st_upper.lower()}_audit", "verdict": verdict, "score": score, "blocking_errors": blocking_errors},
            advance_gate="gate_4_pre_submission_audit" if (advance and verdict == "READY") else None,
            next_stage="S7" if (advance and verdict == "READY") else None,
        )

    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Unified stage-aware CS paper gate runner v2.0 (S1/S2/S6/S7/S7B/S8).")
    parser.add_argument("--project", "-p", type=Path, required=True, help="Path to paper workspace root")
    parser.add_argument("--stage", default="S6", choices=["S1", "S2", "S6", "S7", "S7B", "S8"], help="Pipeline stage gate to audit")
    parser.add_argument("--anonymity", action="store_true", help="Force double-blind anonymity scan")
    parser.add_argument("--online-bib", action="store_true", help="Enable live Crossref/DBLP/OpenAlex/arXiv lookup")
    parser.add_argument("--strict-lit", action="store_true", help="Also enforce Stage 2 L3 evidence_ledger coverage during S6/S7")
    parser.add_argument("--code", type=Path, default=None, help="Optional code/config directory")
    parser.add_argument("--advance", action="store_true", help="Advance stage & gate approval in paper_state.json if passed")
    parser.add_argument("--no-write", action="store_true", help="Read-only mode (do not write audit_bundle.md or paper_state.json)")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    if not args.project.exists():
        print(f"ERROR: Project directory not found: {args.project}", file=sys.stderr)
        return 2

    res = run_gate_bundle(
        args.project,
        stage=args.stage,
        anonymity=args.anonymity,
        online_bib=args.online_bib,
        code_dir=args.code,
        strict_lit=args.strict_lit,
        write_report=not args.no_write,
        advance=args.advance,
    )

    if args.as_json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"=== CS Paper Gate Runner v2.0 [Stage {res['stage']}] ===")
        print(f"Verdict: {res['verdict']} | Readiness Score: {res['readiness_score']}/100 | Blocking Errors: {res['blocking_errors']} | Warnings: {res['warnings']}")
    return 0 if res["verdict"] in ("READY", "NEEDS_POLISH", "PASS") else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())

#!/usr/bin/env python3
"""
Unified CS Paper Gate Runner & Submission Readiness Auditor v3.0.

Orchestrates deterministic local auditors across the full 8-stage publishing lifecycle:
  - Stage S1 (`--stage S1`): Idea Card & Research Contract (`_checks/idea.py`)
  - Stage S2 (`--stage S2`): Literature Evidence Ledger & MECE Positioning (`_checks/lit.py`)
  - Stage S5 (`--stage S5`): Fast Drafting, De-AI, Cross-Refs & Formula Sync (`_checks/draft.py` + `_checks/formula.py`)
  - Stage S6/S7 (`--stage S6`, default): Full Submission Readiness Bundle:
      1. Workspace artifact completeness
      2. Prose / De-AI / Acronyms / Term Drift / Cross-Refs / Env Balance / Double-Blind (`_checks/draft.py`)
      3. BibTeX & Citation Integrity (`_checks/bib.py`)
      4. Claim-Evidence, Raw Logs, Abstract-vs-Body & Code Hyperparams (`_checks/claims.py`)
      5. Equations, Symbols & Formula-vs-Code Reduction/StopGrad (`_checks/formula.py`)
      6. Images, PDF/SVG Anonymity Metadata & Subfield-Mandatory Sections (`_checks/submission.py`)
  - Stage S7B (`--stage S7B`): Rebuttal Coverage, Tone & Budget Audit (`rebuttal.py`)
  - Stage S8 (`--stage S8`): Camera-Ready Code & Open-Source Artifact Audit (`_checks/submission.py --mode artifact`)
  - Full Dashboard (`--stage ALL`): Runs S1, S2, S5, S6, S7B (if present), S8 (if code present) in one summary.

New in v3.0:
  - Automatically appends quantitative milestone rows into `evaluation_log.md` and updates stage status in `work_plan.md`
    (unless `--no-write` is set).
  - Supports `--advance` to mark approved gates in `paper_state.json` ONLY when passed.

Zero external dependencies (Python 3.8+ stdlib only).
"""

import argparse
import datetime
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from _checks import bib
from _checks import claims
from _checks import draft
from _checks import formula
from _checks import idea
from _checks import lit
from _checks import submission
import experiments
import rebuttal


def _update_state(
    state_path: Path,
    state: Dict[str, object],
    event: Dict[str, object],
    advance_gate: Optional[str] = None,
    next_stage: Optional[str] = None,
) -> None:
    if not state_path.exists():
        return
    state.setdefault("history", []).append(event)
    if advance_gate:
        state.setdefault("gates_approved", {})[advance_gate] = True
    if next_stage:
        state["current_stage"] = next_stage
    state_path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _sync_plan_and_eval_log(
    root: Path,
    stage: str,
    today: str,
    verdict: str,
    score: int,
    blocking_errors: int,
    warnings: int,
    metrics_note: str,
) -> None:
    """Sync automated gate results back into `work_plan.md` and `evaluation_log.md` when present."""
    plan_path = root / "work_plan.md"
    stage_key = "S7" if stage in ("S7", "S7B") else stage
    status_badge = "DONE" if verdict in ("READY", "PASS") else ("POLISH" if verdict == "NEEDS_POLISH" else "BLOCKED")
    if plan_path.exists():
        txt = plan_path.read_text(encoding="utf-8", errors="replace")
        pat = re.compile(rf"^(\|\s*\*\*{re.escape(stage_key)}\*\*\s*\|.*\|)\s*`[^`]+`\s*\|$", re.MULTILINE)
        new_txt = pat.sub(rf"\1 `{status_badge}` |", txt, count=1)
        if new_txt != txt:
            plan_path.write_text(new_txt, encoding="utf-8")

    eval_path = root / "evaluation_log.md"
    if eval_path.exists():
        etxt = eval_path.read_text(encoding="utf-8", errors="replace")
        cov = "PASS" if blocking_errors == 0 else "GAP"
        decision = "PROCEED" if verdict in ("READY", "PASS") else ("POLISH" if verdict == "NEEDS_POLISH" else "FIX")
        row = (
            f"| `{stage} Audit` | `{today}` | `{cov}` | `score={score}/100, warn={warnings}; {metrics_note}` "
            f"| `-` | `-` | `-` | `-` | `-` | `{blocking_errors}` | `{decision}` |"
        )
        marker = "## 2. Detailed Stage Assessments"
        if marker in etxt:
            etxt = etxt.replace(marker, row + "\n\n" + marker, 1)
        else:
            etxt = etxt.rstrip() + "\n" + row + "\n"
        eval_path.write_text(etxt, encoding="utf-8")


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

    # Stage ALL: Cross-stage dashboard
    if st_upper == "ALL":
        stages_out: Dict[str, Dict[str, object]] = {}
        for st in ("S1", "S2", "S3", "S5", "S6"):
            r = run_gate_bundle(
                root,
                stage=st,
                anonymity=anonymity,
                online_bib=False,
                code_dir=code_dir,
                strict_lit=strict_lit,
                write_report=False,
                advance=False,
            )
            stages_out[st] = {
                "verdict": r["verdict"],
                "readiness_score": r["readiness_score"],
                "blocking_errors": r["blocking_errors"],
                "warnings": r["warnings"],
            }
        if (root / "rebuttal" / "reviews_raw.md").exists() and (root / "rebuttal" / "response.md").exists():
            r7 = run_gate_bundle(root, stage="S7B", write_report=False)
            stages_out["S7B"] = {
                "verdict": r7["verdict"],
                "readiness_score": r7["readiness_score"],
                "blocking_errors": r7["blocking_errors"],
                "warnings": r7["warnings"],
            }
        if code_dir or (root / "code").exists():
            r8 = run_gate_bundle(root, stage="S8", code_dir=code_dir, write_report=False)
            stages_out["S8"] = {
                "verdict": r8["verdict"],
                "readiness_score": r8["readiness_score"],
                "blocking_errors": r8["blocking_errors"],
                "warnings": r8["warnings"],
            }
        avg_score = round(sum(int(v["readiness_score"]) for v in stages_out.values()) / max(1, len(stages_out)))
        tot_blk = sum(int(v["blocking_errors"]) for v in stages_out.values())
        tot_warn = sum(int(v["warnings"]) for v in stages_out.values())
        overall_verdict = "READY" if tot_blk == 0 else ("PARTIAL" if stages_out["S6"]["blocking_errors"] == 0 else "BLOCKED")
        return {
            "stage": "ALL",
            "project": str(root),
            "title": state.get("project_title", root.name),
            "verdict": overall_verdict,
            "readiness_score": avg_score,
            "blocking_errors": tot_blk,
            "warnings": tot_warn,
            "stages": stages_out,
        }

    # Stage S1 Gate: Idea & Research Contract
    if st_upper == "S1":
        res_s1 = idea.audit_stage1(root)
        score_s1 = 100 if res_s1["passed"] else 40
        if write_report:
            _update_state(
                state_path,
                state,
                {"date": today, "event": "gate_s1_audit", "verdict": res_s1["verdict"]},
                advance_gate="gate_1_research_contract" if (advance and res_s1["passed"] and res_s1["human_gate1_signed"]) else None,
                next_stage="S2" if (advance and res_s1["passed"] and res_s1["human_gate1_signed"]) else None,
            )
            _sync_plan_and_eval_log(root, "S1", today, str(res_s1["verdict"]), score_s1, len(res_s1["errors"]), len(res_s1["warnings"]), "idea+contract")
        return {"stage": "S1", "verdict": res_s1["verdict"], "readiness_score": score_s1, "blocking_errors": len(res_s1["errors"]), "warnings": len(res_s1["warnings"]), "detail": res_s1}

    # Stage S2 Gate: Literature Ledger & Positioning
    if st_upper == "S2":
        res_s2 = lit.audit_literature(root)
        verdict = "READY" if res_s2["passed"] else "BLOCKED"
        score_s2 = 100 if res_s2["passed"] else 40
        if write_report:
            _update_state(state_path, state, {"date": today, "event": "gate_s2_audit", "verdict": verdict}, next_stage="S3" if (advance and res_s2["passed"]) else None)
            _sync_plan_and_eval_log(root, "S2", today, verdict, score_s2, len(res_s2["errors"]), len(res_s2["warnings"]), f"l3_cov={res_s2.get('l3_coverage_pct', 0)}%")
        return {"stage": "S2", "verdict": verdict, "readiness_score": score_s2, "blocking_errors": len(res_s2["errors"]), "warnings": len(res_s2["warnings"]), "detail": res_s2}

    # Stage S3 Gate: Experiments, Datasets & Raw Result Integrity (GATE 2)
    if st_upper == "S3":
        res_s3 = experiments.audit_project_stage3(root)
        blk = len(res_s3["errors"])
        wrn = len(res_s3["warnings"])
        sc3 = max(0, 100 - blk * 20 - min(25, wrn * 5))
        verdict = "READY" if (blk == 0 and wrn <= 1) else ("NEEDS_POLISH" if blk == 0 else "BLOCKED")
        if write_report:
            _update_state(
                state_path,
                state,
                {"date": today, "event": "gate_s3_experiments", "verdict": verdict, "score": sc3},
                advance_gate="gate_2_experiment_integrity" if (advance and verdict == "READY") else None,
                next_stage="S4" if (advance and verdict == "READY") else None,
            )
            _sync_plan_and_eval_log(root, "S3", today, verdict, sc3, blk, wrn, f"res_files={res_s3['result_files']}, tsv={res_s3['tsv_trials']}")
        return {"stage": "S3", "verdict": verdict, "readiness_score": sc3, "blocking_errors": blk, "warnings": wrn, "detail": res_s3}

    # Stage S5 Gate: Fast Prose, De-AI, Cross-Refs & Formula Alignment
    if st_upper == "S5":
        lang = state.get("language", "auto")
        paper_dir = root / "paper"
        eff_code = code_dir if code_dir else (root / "code" if (root / "code").exists() else None)
        d_res = draft.check_target(paper_dir, lang=lang, anonymity=anonymity) if paper_dir.exists() else {"errors": ["Missing paper/"], "warnings": [], "metrics": {}, "passed": False}
        f_res = formula.audit_formulas_and_code(paper_dir, code_dir=eff_code) if paper_dir.exists() else {"errors": [], "warnings": [], "equations_found": 0, "passed": True}
        blk = len(d_res["errors"]) + len(f_res["errors"])
        wrn = len(d_res["warnings"]) + len(f_res["warnings"])
        sc5 = max(0, 100 - blk * 12 - min(30, wrn * 3))
        verdict = "READY" if (blk == 0 and wrn <= 2) else ("NEEDS_POLISH" if blk == 0 else "BLOCKED")
        if write_report:
            _update_state(
                state_path,
                state,
                {"date": today, "event": "gate_s5_draft", "verdict": verdict, "score": sc5},
                advance_gate="gate_3_draft_complete" if (advance and verdict == "READY") else None,
                next_stage="S6" if (advance and verdict == "READY") else None,
            )
            _sync_plan_and_eval_log(root, "S5", today, verdict, sc5, blk, wrn, f"eqs={f_res.get('equations_found', 0)}")
        return {"stage": "S5", "verdict": verdict, "readiness_score": sc5, "blocking_errors": blk, "warnings": wrn, "draft_audit": d_res, "formula_audit": f_res}

    # Stage S7B Gate: Rebuttal Audit
    if st_upper == "S7B":
        rev_raw = root / "rebuttal" / "reviews_raw.md"
        reb_draft = root / "rebuttal" / "response.md"
        if not rev_raw.exists() or not reb_draft.exists():
            return {"stage": "S7B", "verdict": "BLOCKED", "readiness_score": 0, "blocking_errors": 1, "warnings": 0, "detail": {"errors": ["Need both rebuttal/reviews_raw.md and rebuttal/response.md"]}}
        revs = rebuttal.parse_reviews(rev_raw.read_text(encoding="utf-8", errors="replace"))
        da = rebuttal.audit_rebuttal_draft(revs, reb_draft)
        verdict = "READY" if da["passed"] else "BLOCKED"
        sc7 = 100 if da["passed"] else 40
        if write_report:
            _update_state(state_path, state, {"date": today, "event": "gate_s7b_rebuttal", "verdict": verdict}, advance_gate="gate_5_submission_or_rebuttal" if (advance and da["passed"]) else None)
            _sync_plan_and_eval_log(root, "S7B", today, verdict, sc7, len(da["errors"]), len(da["warnings"]), f"cov={da['coverage_pct']}%")
        return {"stage": "S7B", "verdict": verdict, "readiness_score": sc7, "blocking_errors": len(da["errors"]), "warnings": len(da["warnings"]), "detail": da}

    # Stage S8 Gate: Open-Source Artifact Release
    if st_upper == "S8":
        target_code = code_dir if code_dir else (root / "code" if (root / "code").exists() else root)
        res_s8 = submission.audit_artifact(target_code)
        verdict = "READY" if (res_s8["passed"] and len(res_s8["warnings"]) <= 1) else ("NEEDS_POLISH" if res_s8["passed"] else "BLOCKED")
        sc8 = max(0, 100 - len(res_s8["errors"]) * 20 - len(res_s8["warnings"]) * 5)
        if write_report:
            _update_state(state_path, state, {"date": today, "event": "gate_s8_artifact", "verdict": verdict}, next_stage="S8_DONE" if (advance and res_s8["passed"]) else None)
            _sync_plan_and_eval_log(root, "S8", today, verdict, sc8, len(res_s8["errors"]), len(res_s8["warnings"]), "artifact_audit")
        return {"stage": "S8", "verdict": verdict, "readiness_score": sc8, "blocking_errors": len(res_s8["errors"]), "warnings": len(res_s8["warnings"]), "detail": res_s8}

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

    draft_res = draft.check_target(paper_dir, lang=lang, anonymity=anonymity) if paper_dir.exists() else {"errors": ["Missing paper/"], "warnings": [], "metrics": {}, "passed": False}
    bib_res = bib.audit(paper_dir, bib_path, online=online_bib) if (paper_dir.exists() and bib_path.exists()) else {"errors": ["Missing paper/refs.bib"], "warnings": [], "bib_entries": 0, "cited_keys": 0, "passed": False}
    claim_res = claims.validate(map_path, root, results_dir, paper_dir=paper_dir, code_dir=eff_code) if map_path.exists() else {"errors": ["Missing claim_evidence_map.md"], "warnings": [], "coverage_pct": 0.0, "passed": False}
    formula_res = formula.audit_formulas_and_code(paper_dir, code_dir=eff_code) if paper_dir.exists() else {"errors": [], "warnings": [], "equations_found": 0, "passed": True}
    sub_res = submission.audit_submission(root, double_blind=anonymity)
    lit_res = lit.audit_literature(root) if strict_lit else {"errors": [], "warnings": [], "passed": True}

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
            f"# Submission Readiness & Gate Audit Bundle v3.0 ({today})",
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
        _sync_plan_and_eval_log(
            root,
            st_upper,
            today,
            verdict,
            score,
            blocking_errors,
            total_warnings,
            f"cites={bib_res.get('cited_keys', 0)}, figs={len(fig_files)}, claims={claim_res.get('coverage_pct', 0)}%",
        )

    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Unified stage-aware CS paper gate runner v3.1 (S1/S2/S3/S5/S6/S7/S7B/S8/ALL).")
    parser.add_argument("--project", "-p", type=Path, required=True, help="Path to paper workspace root")
    parser.add_argument("--stage", default="S6", choices=["S1", "S2", "S3", "S5", "S6", "S7", "S7B", "S8", "ALL"], help="Pipeline stage gate to audit")
    parser.add_argument("--anonymity", action="store_true", help="Force double-blind anonymity scan")
    parser.add_argument("--online-bib", action="store_true", help="Enable live Crossref/DBLP/OpenAlex/arXiv lookup")
    parser.add_argument("--strict-lit", action="store_true", help="Also enforce Stage 2 L3 evidence_ledger coverage during S6/S7")
    parser.add_argument("--code", type=Path, default=None, help="Optional code/config directory")
    parser.add_argument("--advance", action="store_true", help="Advance stage & gate approval in paper_state.json if passed")
    parser.add_argument("--no-write", action="store_true", help="Read-only mode (do not write audit_bundle.md, evaluation_log.md, or paper_state.json)")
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
        print(f"=== CS Paper Gate Runner v3.0 [Stage {res['stage']}] ===")
        print(f"Verdict: {res['verdict']} | Readiness Score: {res['readiness_score']}/100 | Blocking Errors: {res['blocking_errors']} | Warnings: {res['warnings']}")
        if res["stage"] == "ALL":
            for st, info in res.get("stages", {}).items():
                print(f"  - {st:3s}: {info['verdict']:12s} | score={info['readiness_score']:3d}/100 | errors={info['blocking_errors']} | warnings={info['warnings']}")
    return 0 if res["verdict"] in ("READY", "NEEDS_POLISH", "PASS", "PARTIAL") else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())

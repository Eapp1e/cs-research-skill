#!/usr/bin/env python3
"""
Claim–Evidence, Paper-Number & Code-Hyperparameter Validator v2.0.

Performs 3 deterministic audits:
  1. Claim Map Audit (`claim_evidence_map.md`): TODO blockers, coverage %, missing artifact files,
     headline numbers cross-checked against raw `experiments/results/*.json|csv`.
  2. Manuscript-vs-Log Audit (`--paper`): Extracts percentage/metric scalars from `.tex`/`.md` prose
     AND LaTeX `\begin{table}` cells to detect stale/hallucinated paper numbers not present in raw logs.
  3. Code/Config Hyperparameter Sync (`--code`): Extracts stated hyperparameters in paper prose
     (learning rate, batch size, epochs, dropout, weight decay, top-k) and cross-checks against
     `.yaml`/`.yml`/`.json`/`.toml`/`.py` config values in the repository!

Zero external dependencies (Python 3.8+ stdlib only).
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

NUM_RE = re.compile(r"(?<![A-Za-z0-9_])(-?\d+(?:\.\d+)?)(%?)(?![A-Za-z0-9_])")
METRIC_NUM_RE = re.compile(
    r"(?<![A-Za-z0-9_])(\d+\.\d+)\s*(?:\\%|%|ms|s|GB|MB|x|×|FPS|TOPS|GFLOPs|TFLOPs|dB|BLEU|mIoU|F1|AUC)?(?![A-Za-z0-9_])"
)

HYPERPARAM_PATTERNS: List[Tuple[str, re.Pattern, List[str]]] = [
    (
        "learning_rate",
        re.compile(r"(?:learning\s+rate|lr)\s*(?:of|=|is|:)?\s*([0-9]+(?:\.[0-9]+)?(?:e[-+]?\d+)?)", re.IGNORECASE),
        ["learning_rate", "lr", "base_lr", "init_lr"],
    ),
    (
        "batch_size",
        re.compile(r"(?:batch\s+size|bs)\s*(?:of|=|is|:)?\s*(\d+)", re.IGNORECASE),
        ["batch_size", "per_device_train_batch_size", "train_batch_size", "bs"],
    ),
    (
        "epochs",
        re.compile(r"(?:for\s+(\d+)\s+epochs|epochs?\s*(?:of|=|is|:)?\s*(\d+))", re.IGNORECASE),
        ["epochs", "num_epochs", "num_train_epochs", "max_epochs"],
    ),
    (
        "dropout",
        re.compile(r"dropout(?:\s+rate)?\s*(?:of|=|is|:)?\s*(0?\.\d+)", re.IGNORECASE),
        ["dropout", "dropout_rate", "attn_dropout", "hidden_dropout"],
    ),
    (
        "weight_decay",
        re.compile(r"weight\s+decay\s*(?:of|=|is|:)?\s*([0-9]+(?:\.[0-9]+)?(?:e[-+]?\d+)?)", re.IGNORECASE),
        ["weight_decay", "wd"],
    ),
]


def parse_float_safe(s: str) -> Optional[float]:
    try:
        return float(s.strip().rstrip("%"))
    except ValueError:
        return None


def collect_result_numbers(results_dir: Optional[Path]) -> Tuple[Set[float], List[str]]:
    values: Set[float] = set()
    sources: List[str] = []
    if not results_dir or not results_dir.exists():
        return values, sources

    def walk_json(obj: object) -> None:
        if isinstance(obj, bool):
            return
        if isinstance(obj, (int, float)):
            val = float(obj)
            values.add(val)
            if 0.0 < abs(val) <= 1.0:
                values.add(round(val * 100.0, 4))
        elif isinstance(obj, dict):
            for v in obj.values():
                walk_json(v)
        elif isinstance(obj, list):
            for item in obj:
                walk_json(item)

    for jf in sorted(results_dir.rglob("*.json")):
        try:
            walk_json(json.loads(jf.read_text(encoding="utf-8", errors="replace")))
            sources.append(jf.name)
        except Exception:
            continue

    for cf in sorted(results_dir.rglob("*.csv")):
        try:
            with cf.open("r", encoding="utf-8", errors="replace", newline="") as f:
                for row in csv.reader(f):
                    for cell in row:
                        val = parse_float_safe(cell)
                        if val is not None:
                            values.add(val)
                            if 0.0 < abs(val) <= 1.0:
                                values.add(round(val * 100.0, 4))
            sources.append(cf.name)
        except Exception:
            continue

    return values, sources


def collect_code_hyperparams(code_dir: Optional[Path]) -> Dict[str, Set[float]]:
    """Extract numeric hyperparameter values from YAML/JSON/TOML/Python config files."""
    found: Dict[str, Set[float]] = {name: set() for name, _, _ in HYPERPARAM_PATTERNS}
    if not code_dir or not code_dir.exists():
        return found

    exts = ("*.yaml", "*.yml", "*.json", "*.toml", "*.py")
    files: List[Path] = []
    for ext in exts:
        files.extend(code_dir.rglob(ext))

    key_val_re = re.compile(r"['\"]?([a-zA-Z_][a-zA-Z0-9_]*)['\"]?\s*[:=]\s*([0-9]+(?:\.[0-9]+)?(?:[eE][-+]?\d+)?)")
    for fp in sorted(set(files)):
        try:
            txt = fp.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for m in key_val_re.finditer(txt):
            k = m.group(1).lower()
            v = parse_float_safe(m.group(2))
            if v is None:
                continue
            for hp_name, _, aliases in HYPERPARAM_PATTERNS:
                if k in aliases:
                    found[hp_name].add(v)
    return found


def number_matches_any(num: float, pool: Set[float], abs_tol: float = 0.06) -> bool:
    for v in pool:
        if abs(v - num) <= max(abs_tol, abs(v) * 0.002):
            return True
    return False


def parse_claim_map(map_path: Path) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    for line in map_path.read_text(encoding="utf-8", errors="replace").splitlines():
        stripped = line.strip()
        if not stripped.startswith("|") or stripped.startswith("| :---") or "| Claim ID |" in stripped:
            continue
        parts = [p.strip().strip("`") for p in stripped.strip("|").split("|")]
        if len(parts) >= 7:
            rows.append(
                {
                    "claim_id": parts[0],
                    "section": parts[1],
                    "claim": parts[2],
                    "numbers": parts[3],
                    "artifact": parts[4],
                    "scope": parts[5],
                    "status": parts[6],
                }
            )
    return rows


def audit_paper_numbers_and_hyperparams(
    paper_dir: Optional[Path], result_pool: Set[float], code_hps: Dict[str, Set[float]]
) -> Tuple[List[str], List[str]]:
    """Scan paper .tex/.md files for stale decimal metric numbers, Abstract-vs-Body drift, and mismatched code hyperparameters."""
    errors: List[str] = []
    warnings: List[str] = []
    if not paper_dir or not paper_dir.exists():
        return errors, warnings

    files = [paper_dir] if paper_dir.is_file() else sorted(list(paper_dir.rglob("*.tex")) + list(paper_dir.rglob("*.md")))
    abstract_nums: List[Tuple[str, float, str]] = []
    conclusion_nums: List[Tuple[str, float, str]] = []
    body_nums: Set[float] = set()

    for fp in files:
        raw = fp.read_text(encoding="utf-8", errors="replace")
        is_tex = fp.suffix.lower() == ".tex"
        is_abs_file = "abstract" in fp.name.lower()
        is_conc_file = "conclusion" in fp.name.lower()
        in_abs_env = is_abs_file
        in_conc_env = is_conc_file
        for lineno, line in enumerate(raw.splitlines(), 1):
            code = re.sub(r"(?<!\\)%.*", "", line) if is_tex else line
            if is_tex and "\\begin{abstract}" in code:
                in_abs_env = True
            if is_tex and "\\end{abstract}" in code:
                in_abs_env = False
            if re.search(r"(?:\\section\*?\{(?:Conclusion|结束语|结论)|^##\s+(?:Conclusion|结束语|结论))", code, re.IGNORECASE):
                in_conc_env = True
            if re.match(r"^\s*\\(?:documentclass|usepackage|geometry|setlength|newcommand|vspace|hspace)", code):
                continue

            # Extract metric scalars for log-matching AND Abstract/Conclusion-vs-Body cross-check
            for m in METRIC_NUM_RE.finditer(code):
                token = m.group(0)
                has_unit = bool(re.search(r"(\\%|%|ms|GB|MB|FPS|BLEU|mIoU|F1|AUC|x|×)", token))
                in_table_row = "&" in code and "\\\\" in code
                val = parse_float_safe(m.group(1))
                if val is None or (0.0 <= val <= 0.1 and "p <" in code.lower()):
                    continue
                if has_unit or in_table_row:
                    if in_abs_env:
                        abstract_nums.append((token, val, f"{fp.name}:{lineno}"))
                    elif in_conc_env:
                        conclusion_nums.append((token, val, f"{fp.name}:{lineno}"))
                    else:
                        body_nums.add(val)
                if result_pool and (has_unit or in_table_row):
                    if not number_matches_any(val, result_pool):
                        warnings.append(
                            f"[PAPER-NUM-UNMATCHED] {fp.name}:{lineno} -> '{token}' not found in raw experiment logs!"
                        )

            # Cross-check stated hyperparameters against repo code/configs
            for hp_name, pat, _ in HYPERPARAM_PATTERNS:
                if not code_hps.get(hp_name):
                    continue
                for m in pat.finditer(code):
                    raw_num = next((g for g in m.groups() if g is not None), None)
                    val = parse_float_safe(raw_num or "")
                    if val is None:
                        continue
                    if not any(abs(val - cv) <= max(1e-9, abs(cv) * 1e-4) for cv in code_hps[hp_name]):
                        errors.append(
                            f"[CODE-HYPERPARAM-MISMATCH] {fp.name}:{lineno} states {hp_name}={raw_num}, "
                            f"but repo code/config has {sorted(code_hps[hp_name])}!"
                        )

    # Abstract-vs-Body & Conclusion-vs-Body internal number consistency (catches stale summary numbers after table updates!)
    if abstract_nums and body_nums:
        for tok, val, loc in abstract_nums:
            if not number_matches_any(val, body_nums, abs_tol=0.05):
                warnings.append(
                    f"[ABSTRACT-BODY-DRIFT] {loc} claims '{tok}' in Abstract, but that value does not appear in body/tables!"
                )
    if conclusion_nums and body_nums:
        for tok, val, loc in conclusion_nums:
            if not number_matches_any(val, body_nums, abs_tol=0.05):
                warnings.append(
                    f"[CONCLUSION-BODY-DRIFT] {loc} claims '{tok}' in Conclusion, but that value does not appear in body/tables!"
                )
    return errors, warnings


def validate(
    map_path: Path, project_root: Path, results_dir: Path, paper_dir: Optional[Path] = None, code_dir: Optional[Path] = None
) -> Dict[str, object]:
    rows = parse_claim_map(map_path)
    result_pool, result_files = collect_result_numbers(results_dir)
    code_hps = collect_code_hyperparams(code_dir)

    errors: List[str] = []
    warnings: List[str] = []
    verified_count = 0

    for r in rows:
        cid = r["claim_id"]
        status = r["status"].upper()
        if "TODO" in status or "TODO" in r["claim"].upper() or "TODO" in r["numbers"].upper():
            errors.append(f"[UNVERIFIED-CLAIM] {cid} ({r['section']}): status='{r['status']}' contains unresolved TODO.")
        elif "VERIFIED" in status or "SUPPORTED" in status:
            verified_count += 1
        else:
            warnings.append(f"[STATUS-UNCLEAR] {cid}: unrecognized status '{r['status']}' (use VERIFIED or TODO).")

        art = r["artifact"]
        if any(sep in art for sep in ("/", "\\")) and "http" not in art.lower() and "todo" not in art.lower():
            candidate = project_root / art
            if not candidate.exists():
                errors.append(f"[MISSING-ARTIFACT] {cid}: referenced evidence file not found -> '{art}'")

        if result_pool and "TODO" not in r["numbers"].upper():
            for m in NUM_RE.finditer(r["numbers"]):
                val = float(m.group(1))
                if (val.is_integer() and 0 <= val <= 10) or (1990 <= val <= 2030 and val.is_integer()):
                    continue
                if not number_matches_any(val, result_pool):
                    warnings.append(
                        f"[NUMBER-UNMATCHED] {cid}: headline number '{m.group(0)}' not matched in {len(result_files)} result file(s) under {results_dir.name}/"
                    )

    p_errs, p_warns = audit_paper_numbers_and_hyperparams(paper_dir, result_pool, code_hps)
    errors.extend(p_errs)
    warnings.extend(p_warns)

    total = len(rows)
    coverage = round(100.0 * verified_count / total, 1) if total else 0.0
    if total == 0:
        errors.append("[EMPTY-MAP] No claim rows found in claim_evidence_map.md.")

    return {
        "total_claims": total,
        "verified_claims": verified_count,
        "coverage_pct": coverage,
        "result_files_indexed": len(result_files),
        "unique_result_scalars": len(result_pool),
        "code_hyperparams_indexed": {k: sorted(v) for k, v in code_hps.items() if v},
        "errors": errors,
        "warnings": warnings,
        "passed": len(errors) == 0 and coverage == 100.0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate claim_evidence_map.md, paper numbers vs raw logs, and paper vs code hyperparameters.")
    parser.add_argument("--map", dest="map_path", type=Path, required=True, help="Path to claim_evidence_map.md")
    parser.add_argument("--root", type=Path, default=None, help="Paper project root (defaults to parent of --map)")
    parser.add_argument("--results", type=Path, default=None, help="Directory containing raw JSON/CSV experiment results")
    parser.add_argument("--paper", type=Path, default=None, help="Optional paper directory/.tex to audit numbers & hyperparams against logs/code")
    parser.add_argument("--code", type=Path, default=None, help="Optional code/config directory to verify hyperparameters against paper prose")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    if not args.map_path.exists():
        print(f"ERROR: Claim map not found: {args.map_path}", file=sys.stderr)
        return 2

    root = args.root.resolve() if args.root else args.map_path.resolve().parent
    res_dir = args.results.resolve() if args.results else (root / "experiments" / "results")
    paper_dir = args.paper.resolve() if args.paper else (root / "paper" if (root / "paper").exists() else None)
    code_dir = args.code.resolve() if args.code else (root / "code" if (root / "code").exists() else None)

    out = validate(args.map_path, root, res_dir, paper_dir=paper_dir, code_dir=code_dir)
    if args.as_json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(f"=== Claim-Evidence & Code-Sync Audit v2.0 ({args.map_path.name}) ===")
        print(
            f"Claims Verified: {out['verified_claims']}/{out['total_claims']} ({out['coverage_pct']}%) | "
            f"Result Files: {out['result_files_indexed']} ({out['unique_result_scalars']} scalars) | "
            f"Code HPs Indexed: {list(out['code_hyperparams_indexed'].keys())}"
        )
        if out["errors"]:
            print("\nERRORS (Blocking):")
            for e in out["errors"]:
                print(f"  - {e}")
        if out["warnings"]:
            print("\nWARNINGS (Verify manually):")
            for w in out["warnings"]:
                print(f"  - {w}")
    return 0 if out["passed"] else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())

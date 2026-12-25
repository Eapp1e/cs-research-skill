#!/usr/bin/env python3
"""
Reproducible CS Experiment Runner, Hardware Profiler & Log Auditor (v2.0).

Pairs with `scripts/datasets.py` (catalog, leakage forensics, clean, split, IAA, Croissant)
and `scripts/stats.py` (multi-seed CI, Wilcoxon/Holm-Bonferroni & LaTeX/MD tables):

  1. Hardware, GPU, CUDA & Git Reproducibility Snapshot (`--env-check --project .`)
  2. Crash-Safe Multi-Seed & Grid/Ablation Runner (`--run --resume --dry-run --smoke`):
     - Injects deterministic seeds, logs raw outputs, detects [OOM-FAILURE], [NAN-DIVERGENCE],
       [RUN-TIMEOUT], and [ZERO-VARIANCE-SEEDS], appends to `experiments/results.tsv`,
       and exports `experiments/results/stats_input.csv` directly for `scripts/stats.py`.
  3. Existing Log/JSON Parser & Health Auditor (`--parse-logs experiments/logs --out stats_input.csv`)
  4. Backward-Compatible Dataset Shortcuts (`--datasets`, `--search`, `--audit-data` -> delegates to `datasets.py`)

Zero external dependencies (Python 3.8+ stdlib only).
"""

import argparse
import csv
import datetime
import hashlib
import itertools
import json
import math
import os
import platform
import re
import shutil
import statistics
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import datasets as datasets_mod

OOM_RE = re.compile(r"(?:CUDA out of memory|OutOfMemoryError|torch\.OutOfMemoryError|RuntimeError:.*out of memory|Cannot allocate memory|std::bad_alloc)", re.IGNORECASE)
NAN_LOG_RE = re.compile(r"(?:\bloss\s*[:=]\s*nan\b|\bgrad(?:ient)?\s*[:=]\s*nan\b|\bnan detected\b|\bmetric\s*[:=]\s*nan\b|:\s*nan\b|=\s*inf\b)", re.IGNORECASE)
METRIC_KV_RE = re.compile(r"\b([A-Za-z][A-Za-z0-9_.-]{0,30})\s*[:=]\s*([-+]?(?:\d+\.\d+|\d+)(?:[eE][-+]?\d+)?|nan|inf|-inf)\b", re.IGNORECASE)
RESERVED_LOG_KEYS = {"epoch", "step", "iter", "iteration", "batch", "pid", "port", "rank", "world_size", "seed", "lr"}


def collect_hardware_env(project_root: Optional[Path] = None) -> Dict[str, Any]:
    info: Dict[str, Any] = {
        "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
        "os": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "python": platform.python_version(),
        "cpu_count": os.cpu_count() or 0,
        "gpus": [],
        "cuda_driver": None,
        "git_commit": None,
        "git_dirty": None,
        "disk_free_gb": None,
        "warnings": [],
    }
    try:
        du = shutil.disk_usage(str(project_root or Path.cwd()))
        info["disk_free_gb"] = round(du.free / (1024 ** 3), 2)
    except Exception:
        pass

    if shutil.which("nvidia-smi"):
        try:
            p = subprocess.run(
                ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
                capture_output=True, text=True, timeout=5,
            )
            if p.returncode == 0 and p.stdout.strip():
                for ln in p.stdout.strip().splitlines():
                    parts = [x.strip() for x in ln.split(",")]
                    if len(parts) >= 2:
                        info["gpus"].append({"name": parts[0], "vram": parts[1]})
                        if len(parts) >= 3:
                            info["cuda_driver"] = parts[2]
        except Exception:
            pass

    if shutil.which("git") and project_root:
        try:
            p_sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=str(project_root), capture_output=True, text=True, timeout=4)
            if p_sha.returncode == 0:
                info["git_commit"] = p_sha.stdout.strip()
            p_st = subprocess.run(["git", "status", "--porcelain"], cwd=str(project_root), capture_output=True, text=True, timeout=4)
            if p_st.returncode == 0:
                info["git_dirty"] = bool(p_st.stdout.strip())
                if info["git_dirty"]:
                    info["warnings"].append("[GIT-DIRTY] Uncommitted local changes detected — commit before launching official paper runs!")
        except Exception:
            pass

    gpu_str = f"{len(info['gpus'])}x {info['gpus'][0]['name']} ({info['gpus'][0]['vram']})" if info["gpus"] else "CPU-only"
    info["paper_setup_sentence"] = (
        f"All experiments were executed on {info['os']} with {info['cpu_count']} CPU cores, "
        f"{gpu_str}, and Python {info['python']}."
    )

    if project_root:
        out_p = project_root / "experiments" / "hardware_env.json"
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(info, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        info["saved_to"] = str(out_p)
    return info


def extract_metrics_from_text(text: str) -> Tuple[Dict[str, float], List[str]]:
    """Extract numeric metrics from stdout/logs (JSON objects or key=val / key: val lines) & detect anomalies."""
    metrics: Dict[str, float] = {}
    anomalies: List[str] = []

    if OOM_RE.search(text):
        anomalies.append("[OOM-FAILURE] Out-of-memory detected (remedy: reduce micro-batch, enable grad accumulation / bf16 / gradient checkpointing).")
    if NAN_LOG_RE.search(text):
        anomalies.append("[NAN-DIVERGENCE] NaN/Inf detected in metrics or loss (remedy: lower LR, enable gradient clipping & warmup, inspect fp16 overflow).")

    for ln in text.splitlines():
        s = ln.strip()
        if not s:
            continue
        if s.startswith("{") and s.endswith("}"):
            try:
                obj = json.loads(s)
                if isinstance(obj, dict):
                    for k, v in obj.items():
                        if isinstance(v, (int, float)) and not isinstance(v, bool):
                            if math.isnan(v) or math.isinf(v):
                                anomalies.append(f"[NAN-DIVERGENCE] Metric '{k}' reported non-finite value ({v}).")
                            elif k.lower() not in RESERVED_LOG_KEYS:
                                metrics[k] = float(v)
                    continue
            except Exception:
                pass
        for m in METRIC_KV_RE.finditer(s):
            k, raw_v = m.group(1), m.group(2).lower()
            if k.lower() in RESERVED_LOG_KEYS:
                continue
            if raw_v in ("nan", "inf", "-inf"):
                anomalies.append(f"[NAN-DIVERGENCE] Metric '{k}' reported non-finite value '{raw_v}'.")
            else:
                try:
                    metrics[k] = float(raw_v)
                except ValueError:
                    pass

    return metrics, sorted(set(anomalies))


def parse_grid_spec(grid_str: str) -> List[Dict[str, str]]:
    if not (grid_str or "").strip():
        return [{}]
    axes: List[Tuple[str, List[str]]] = []
    for part in grid_str.split(";"):
        part = part.strip()
        if not part or "=" not in part:
            continue
        k, vals = part.split("=", 1)
        v_list = [x.strip() for x in vals.split(",") if x.strip()]
        if v_list:
            axes.append((k.strip(), v_list))
    if not axes:
        return [{}]
    keys = [k for k, _ in axes]
    return [dict(zip(keys, prod)) for prod in itertools.product(*(vs for _, vs in axes))]


def _export_stats_csv(runs: List[Dict[str, Any]], csv_path: Path) -> int:
    ok_runs = [r for r in runs if r.get("status") == "OK" and isinstance(r.get("metrics"), dict) and r["metrics"]]
    if not ok_runs:
        return 0
    metric_keys = sorted({k for r in ok_runs for k in r["metrics"].keys()})
    fieldnames = ["dataset", "method", "seed"] + metric_keys
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in ok_runs:
            row: Dict[str, Any] = {
                "dataset": r.get("dataset", "default"),
                "method": r.get("method", "default"),
                "seed": r.get("seed", 0),
            }
            for mk in metric_keys:
                row[mk] = r["metrics"].get(mk, "")
            w.writerow(row)
    return len(ok_runs)


def _check_multiseed_health(runs: List[Dict[str, Any]]) -> List[str]:
    warns: List[str] = []
    by_group: Dict[Tuple[str, str, str], List[float]] = defaultdict(list)
    for r in runs:
        if r.get("status") != "OK":
            continue
        ds = str(r.get("dataset", "default"))
        meth = str(r.get("method", "default"))
        for mk, mv in (r.get("metrics") or {}).items():
            if isinstance(mv, (int, float)) and not math.isnan(mv) and not math.isinf(mv):
                by_group[(ds, meth, mk)].append(float(mv))
    for (ds, meth, mk), vals in sorted(by_group.items()):
        if len(vals) < 3:
            warns.append(f"[LOW-SEEDS] ({ds}, {meth}, {mk}) has only n={len(vals)} seed(s); target >=3 for statistical significance.")
        elif len(vals) >= 3 and statistics.pstdev(vals) == 0.0:
            warns.append(f"[ZERO-VARIANCE-SEEDS] ({ds}, {meth}, {mk}) returned identical value {vals[0]} across all {len(vals)} seeds — verify seed is not hardcoded!")
    return warns


def run_experiment_matrix(
    project_root: Path,
    cmd_template: str,
    seeds: List[int],
    grid_spec: str = "",
    dataset: str = "default",
    default_method: str = "ours",
    primary_metric: str = "",
    parent_run_id: str = "root",
    hypothesis: str = "",
    timeout_sec: int = 3600,
    resume: bool = False,
    dry_run: bool = False,
    smoke: bool = False,
) -> Dict[str, Any]:
    root = project_root.resolve()
    res_dir = root / "experiments" / "results"
    log_dir = root / "experiments" / "logs"
    tsv_path = root / "experiments" / "results.tsv"
    res_dir.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)

    combos = parse_grid_spec(grid_spec)
    eff_seeds = seeds[:1] if smoke else seeds
    eff_combos = combos[:1] if smoke else combos

    planned_jobs: List[Dict[str, Any]] = []
    for combo in eff_combos:
        method_val = combo.get("method", default_method)
        extra_tag = "_".join(f"{k}{v}" for k, v in sorted(combo.items()) if k != "method")
        method_label = f"{method_val}_{extra_tag}" if extra_tag else method_val
        for sd in eff_seeds:
            params = {"dataset": dataset, "method": method_val, "seed": str(sd), **combo}
            cmd = cmd_template.format(**params)
            cfg_hash = hashlib.sha1(json.dumps(params, sort_keys=True).encode("utf-8")).hexdigest()[:8]
            safe_m = re.sub(r"[^A-Za-z0-9_.-]+", "_", method_label)
            safe_d = re.sub(r"[^A-Za-z0-9_.-]+", "_", dataset)
            run_id = f"{safe_d}_{safe_m}_s{sd}_{cfg_hash}"
            planned_jobs.append({"run_id": run_id, "dataset": dataset, "method": method_label, "seed": sd, "params": params, "cmd": cmd, "config_hash": cfg_hash})

    if dry_run:
        return {"mode": "dry_run", "total_jobs": len(planned_jobs), "jobs": [{"run_id": j["run_id"], "cmd": j["cmd"]} for j in planned_jobs], "passed": True}

    if not tsv_path.exists():
        tsv_path.write_text("run_id\tparent_run_id\ttimestamp\thypothesis\tchange_summary\tprimary_metric\tbaseline_delta\tseed_n\tdecision\tnotes\n", encoding="utf-8")

    all_runs: List[Dict[str, Any]] = []
    skipped_resume = 0
    errors: List[str] = []

    for job in planned_jobs:
        run_json = res_dir / f"{job['run_id']}.json"
        if resume and run_json.exists():
            prev = json.loads(run_json.read_text(encoding="utf-8"))
            if prev.get("status") == "OK":
                skipped_resume += 1
                all_runs.append(prev)
                continue

        env = os.environ.copy()
        env["PYTHONHASHSEED"] = str(job["seed"])
        env["CS_SEED"] = str(job["seed"])
        env["CS_RUN_ID"] = job["run_id"]
        env["PYTHONUTF8"] = "1"

        t0 = time.monotonic()
        status = "OK"
        rc = 0
        raw_out = ""
        anomalies: List[str] = []
        try:
            proc = subprocess.run(
                job["cmd"], shell=True, cwd=str(root), env=env,
                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout_sec,
            )
            rc = proc.returncode
            raw_out = (proc.stdout or "") + ("\n--- STDERR ---\n" + proc.stderr if proc.stderr else "")
            if rc != 0:
                status = "FAILED"
        except subprocess.TimeoutExpired as te:
            rc = 124
            status = "TIMEOUT"
            raw_out = str(te.stdout or "") + "\n" + str(te.stderr or "")
            anomalies.append(f"[RUN-TIMEOUT] Run '{job['run_id']}' exceeded {timeout_sec}s timeout.")

        wall_sec = round(time.monotonic() - t0, 3)
        (log_dir / f"{job['run_id']}.log").write_text(raw_out, encoding="utf-8")
        metrics, log_anom = extract_metrics_from_text(raw_out)
        anomalies.extend(log_anom)
        if any("[OOM-FAILURE]" in a or "[NAN-DIVERGENCE]" in a for a in anomalies):
            status = "FAILED"

        record = {
            "run_id": job["run_id"],
            "parent_run_id": parent_run_id,
            "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
            "dataset": job["dataset"],
            "method": job["method"],
            "seed": job["seed"],
            "params": job["params"],
            "config_hash": job["config_hash"],
            "command": job["cmd"],
            "exit_code": rc,
            "wall_sec": wall_sec,
            "status": status,
            "metrics": metrics,
            "anomalies": sorted(set(anomalies)),
            "log_file": f"experiments/logs/{job['run_id']}.log",
        }
        run_json.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        all_runs.append(record)

        if status != "OK":
            errors.append(f"[RUN-{status}] {job['run_id']} (rc={rc}): {'; '.join(record['anomalies']) or 'non-zero exit'}")

        pm_key = primary_metric if primary_metric in metrics else (next(iter(metrics.keys())) if metrics else "none")
        pm_val = f"{pm_key}={metrics[pm_key]}" if pm_key in metrics else "N/A"
        decision = "KEEP" if status == "OK" else "REVERT"
        note_clean = "; ".join(record["anomalies"]).replace("\t", " ") or f"wall={wall_sec}s"
        chg = ",".join(f"{k}={v}" for k, v in sorted(job["params"].items()) if k != "dataset")
        with tsv_path.open("a", encoding="utf-8") as tf:
            tf.write(
                f"{job['run_id']}\t{parent_run_id}\t{record['timestamp']}\t"
                f"{(hypothesis or 'experiment_sweep').replace(chr(9), ' ')}\t{chg}\t{pm_val}\t-\t{len(eff_seeds)}\t{decision}\t{note_clean}\n"
            )

    stats_csv = res_dir / "stats_input.csv"
    exported_rows = _export_stats_csv(all_runs, stats_csv)
    warnings = _check_multiseed_health(all_runs)

    return {
        "mode": "run",
        "total_jobs": len(planned_jobs),
        "succeeded": sum(1 for r in all_runs if r["status"] == "OK"),
        "failed": sum(1 for r in all_runs if r["status"] != "OK"),
        "skipped_resume": skipped_resume,
        "stats_csv": str(stats_csv) if exported_rows else None,
        "stats_rows": exported_rows,
        "results_tsv": str(tsv_path),
        "errors": errors,
        "warnings": warnings,
        "runs": all_runs,
        "passed": len(errors) == 0,
    }


def parse_existing_logs(log_dir: Path, out_csv: Optional[Path] = None, default_dataset: str = "default") -> Dict[str, Any]:
    root = log_dir.resolve()
    errors: List[str] = []
    runs: List[Dict[str, Any]] = []

    if not root.exists():
        return {"passed": False, "errors": [f"[MISSING-LOG-DIR] Directory not found: {root}"], "warnings": [], "runs": []}

    files = sorted([f for f in root.rglob("*") if f.is_file() and f.suffix.lower() in (".log", ".txt", ".json")])
    for fp in files:
        if fp.name in ("hardware_env.json", "summary.json", "stats_input.csv", "cleaning_manifest.json", "croissant.json"):
            continue
        txt = fp.read_text(encoding="utf-8", errors="replace")
        if fp.suffix.lower() == ".json":
            try:
                obj = json.loads(txt)
                if isinstance(obj, dict) and "metrics" in obj:
                    runs.append(obj)
                    if obj.get("status") not in (None, "OK"):
                        errors.append(f"[FAILED-RUN] {fp.name}: status={obj.get('status')} {obj.get('anomalies', [])}")
                    continue
            except Exception:
                pass

        metrics, anomalies = extract_metrics_from_text(txt)
        stem = fp.stem
        m_seed = re.search(r"(?:_|-|\b)s(?:eed)?(\d+)\b", stem, re.IGNORECASE)
        seed = int(m_seed.group(1)) if m_seed else 0
        meth = re.sub(r"(?:_|-)?s(?:eed)?\d+.*$", "", stem, flags=re.IGNORECASE) or stem
        status = "FAILED" if anomalies else ("OK" if metrics else "EMPTY")
        if status == "FAILED":
            errors.append(f"[LOG-ANOMALY] {fp.name}: {'; '.join(anomalies)}")
        runs.append({"run_id": stem, "dataset": default_dataset, "method": meth, "seed": seed, "status": status, "metrics": metrics, "anomalies": anomalies, "source_file": fp.name})

    warnings = _check_multiseed_health(runs)
    exported = _export_stats_csv(runs, out_csv) if out_csv else 0
    return {
        "mode": "parse_logs",
        "files_parsed": len(runs),
        "ok_runs": sum(1 for r in runs if r.get("status") == "OK"),
        "failed_runs": sum(1 for r in runs if r.get("status") == "FAILED"),
        "stats_csv": str(out_csv) if (out_csv and exported) else None,
        "stats_rows": exported,
        "errors": errors,
        "warnings": warnings,
        "passed": len(errors) == 0,
    }


def audit_project_stage3(project_root: Path) -> Dict[str, Any]:
    """Stage S3 (GATE 2) deterministic experiment & dataset integrity gate for `audit.py --stage S3`."""
    root = project_root.resolve()
    errors: List[str] = []
    warnings: List[str] = []

    proto = root / "experiments" / "protocol.md"
    res_dir = root / "experiments" / "results"
    tsv_path = root / "experiments" / "results.tsv"
    card_path = root / "experiments" / "dataset_card.md"
    env_path = root / "experiments" / "hardware_env.json"

    if not proto.exists():
        errors.append("[MISSING-PROTOCOL] experiments/protocol.md not found.")
    else:
        if "[TODO" in proto.read_text(encoding="utf-8", errors="replace"):
            warnings.append("[PROTOCOL-TODO] experiments/protocol.md still contains '[TODO]' placeholders.")

    result_files = sorted([f for f in res_dir.rglob("*") if f.is_file() and f.suffix.lower() in (".json", ".csv")]) if res_dir.exists() else []
    if not result_files:
        errors.append("[NO-EXPERIMENT-RESULTS] No machine-readable result files (.json/.csv) found under experiments/results/.")

    if not card_path.exists():
        warnings.append("[NO-DATASET-CARD] experiments/dataset_card.md missing — run `datasets.py --audit ... --card-out experiments/dataset_card.md`.")
    else:
        ctxt = card_path.read_text(encoding="utf-8", errors="replace")
        if "Gate Verdict**: `BLOCKED`" in ctxt or "| `LEAK` |" in ctxt:
            errors.append("[BLOCKED-DATASET-CARD] experiments/dataset_card.md indicates unresolved dataset leakage/errors — clean via `datasets.py --clean` & re-audit!")

    if not env_path.exists():
        warnings.append("[NO-HARDWARE-ENV] experiments/hardware_env.json missing — run `experiments.py --env-check --project .`.")

    tsv_runs = 0
    if tsv_path.exists():
        tsv_lines = [ln for ln in tsv_path.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
        tsv_runs = max(0, len(tsv_lines) - 1)
    if tsv_runs == 0 and result_files:
        warnings.append("[EMPTY-RESULTS-TSV] experiments/results.tsv has 0 logged trials (record tree-search runs & keep/revert decisions).")

    parsed_runs: List[Dict[str, Any]] = []
    for jf in [f for f in result_files if f.suffix.lower() == ".json"]:
        try:
            obj = json.loads(jf.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            errors.append(f"[CORRUPT-RESULT-JSON] Failed to parse {jf.name}")
            continue
        if isinstance(obj, dict) and "status" in obj and "metrics" in obj:
            parsed_runs.append(obj)
            if obj.get("status") != "OK":
                errors.append(f"[FAILED-RESULT] {jf.name}: status={obj.get('status')} anomalies={obj.get('anomalies', [])}")
            for mk, mv in (obj.get("metrics") or {}).items():
                if isinstance(mv, float) and (math.isnan(mv) or math.isinf(mv)):
                    errors.append(f"[NAN-RESULT] {jf.name}: metric '{mk}' is non-finite ({mv})!")
        elif isinstance(obj, dict):
            for mk, mv in obj.items():
                if isinstance(mv, float) and (math.isnan(mv) or math.isinf(mv)):
                    errors.append(f"[NAN-RESULT] {jf.name}: metric '{mk}' is non-finite ({mv})!")

    if parsed_runs:
        warnings.extend(_check_multiseed_health(parsed_runs))

    return {
        "stage": "S3",
        "result_files": len(result_files),
        "structured_runs": len(parsed_runs),
        "tsv_trials": tsv_runs,
        "errors": errors,
        "warnings": warnings,
        "passed": len(errors) == 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Reproducible CS Experiment Runner, Hardware Profiler & Log Auditor (v2.0).")
    # Delegated dataset shortcuts (full dataset CLI lives in scripts/datasets.py)
    parser.add_argument("--datasets", action="store_true", help="List curated CS benchmarks (delegates to datasets.py)")
    parser.add_argument("--subfield", "-s", default="", help="CS subfield filter")
    parser.add_argument("--search", default="", help="Keyword filter + live HuggingFace Hub dataset search")
    parser.add_argument("--offline", action="store_true", help="Skip live HuggingFace Hub query")
    parser.add_argument("--audit-data", type=Path, default=None, help="Audit dataset splits (delegates to datasets.py)")
    parser.add_argument("--train", type=Path, default=None, help="Explicit train split path")
    parser.add_argument("--val", type=Path, default=None, help="Explicit val split path")
    parser.add_argument("--test", type=Path, default=None, help="Explicit test split path")
    parser.add_argument("--label-col", default="", help="Label column")
    parser.add_argument("--text-col", default="", help="Text column")
    parser.add_argument("--id-col", default="", help="Entity/group ID column")
    parser.add_argument("--time-col", default="", help="Timestamp column")
    parser.add_argument("--card-out", type=Path, default=None, help="Datasheet markdown output path")

    parser.add_argument("--env-check", action="store_true", help="Snapshot OS/CPU/GPU/CUDA/Python/Git into experiments/hardware_env.json")
    parser.add_argument("--run", action="store_true", help="Execute a reproducible multi-seed / grid experiment sweep")
    parser.add_argument("--project", "-p", type=Path, default=Path("."), help="Paper workspace root (default: .)")
    parser.add_argument("--cmd", default="", help="Command template with {seed}, {method}, {dataset}, grid keys")
    parser.add_argument("--seeds", default="42,43,44", help="Comma-separated random seeds")
    parser.add_argument("--grid", default="", help="Semicolon-separated grid axes e.g. 'method=base,ours;lr=1e-4,3e-4'")
    parser.add_argument("--dataset", default="default", help="Dataset label for --run or --parse-logs")
    parser.add_argument("--method", default="ours", help="Default method label when 'method' not in --grid")
    parser.add_argument("--primary-metric", default="", help="Primary metric logged in results.tsv")
    parser.add_argument("--parent-run", default="root", help="Parent run_id for tree-search lineage")
    parser.add_argument("--hypothesis", default="", help="Short hypothesis logged in results.tsv")
    parser.add_argument("--timeout", type=int, default=3600, help="Per-run timeout in seconds")
    parser.add_argument("--resume", action="store_true", help="Skip already-OK runs")
    parser.add_argument("--dry-run", action="store_true", help="Preview expanded commands without executing")
    parser.add_argument("--smoke", action="store_true", help="Run 1 seed x 1 config smoke test")
    parser.add_argument("--parse-logs", type=Path, default=None, help="Parse existing .log/.txt/.json run outputs into stats_input.csv")
    parser.add_argument("--out", "-o", type=Path, default=None, help="Output CSV path for --parse-logs")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    if args.datasets or (args.search and not args.audit_data and not args.run and not args.parse_logs):
        curated = datasets_mod.query_curated_benchmarks(args.subfield, args.search)
        hf_res, hf_err = ([], "") if (not args.search or args.offline) else datasets_mod.search_huggingface_datasets(args.search)
        payload = {"curated": curated, "huggingface": hf_res, "hf_note": hf_err}
        print(json.dumps(payload, indent=2, ensure_ascii=False) if args.as_json else datasets_mod.format_datasets_md(curated, hf_res, hf_err, args.subfield, args.search))
        return 0

    if args.audit_data or args.train or args.test:
        res = datasets_mod.audit_dataset(
            data_target=args.audit_data, train_path=args.train, val_path=args.val, test_path=args.test,
            label_col=args.label_col, text_col=args.text_col, id_col=args.id_col, time_col=args.time_col,
            card_out=args.card_out,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False) if args.as_json else datasets_mod.render_dataset_card_md(res))
        return 0 if res["passed"] else 1

    if args.env_check:
        env_info = collect_hardware_env(args.project.resolve() if args.project else None)
        if args.as_json:
            print(json.dumps(env_info, indent=2, ensure_ascii=False))
        else:
            print("=== Hardware & Reproducibility Snapshot ===")
            print(f"  {env_info['paper_setup_sentence']}")
            if env_info.get("git_commit"):
                print(f"  Git: {env_info['git_commit']} (dirty={env_info['git_dirty']})")
            if env_info.get("saved_to"):
                print(f"  Saved: {env_info['saved_to']}")
            for w in env_info["warnings"]:
                print(f"  WARN:  {w}")
        return 0

    if args.run:
        if not args.cmd.strip():
            print("ERROR: --cmd '<command template>' is required with --run.", file=sys.stderr)
            return 2
        seeds = [int(x.strip()) for x in args.seeds.split(",") if x.strip()]
        res = run_experiment_matrix(
            project_root=args.project, cmd_template=args.cmd, seeds=seeds, grid_spec=args.grid,
            dataset=args.dataset, default_method=args.method, primary_metric=args.primary_metric,
            parent_run_id=args.parent_run, hypothesis=args.hypothesis, timeout_sec=args.timeout,
            resume=args.resume, dry_run=args.dry_run, smoke=args.smoke,
        )
        if args.as_json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            if res["mode"] == "dry_run":
                print(f"=== Dry-Run Preview ({res['total_jobs']} job(s)) ===")
                for j in res["jobs"]:
                    print(f"  [{j['run_id']}] {j['cmd']}")
            else:
                print(f"=== Experiment Matrix Complete: {res['succeeded']}/{res['total_jobs']} OK (failed={res['failed']}, resumed={res['skipped_resume']}) ===")
                if res.get("stats_csv"):
                    print(f"  Stats CSV:   {res['stats_csv']} ({res['stats_rows']} rows) -> pipe directly into scripts/stats.py!")
                print(f"  Tree Ledger: {res['results_tsv']}")
                for e in res["errors"]:
                    print(f"  ERROR: {e}")
                for w in res["warnings"]:
                    print(f"  WARN:  {w}")
        return 0 if res["passed"] else 1

    if args.parse_logs:
        res = parse_existing_logs(args.parse_logs, out_csv=args.out, default_dataset=args.dataset)
        if args.as_json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            print(f"=== Log Audit ({res['files_parsed']} file(s): ok={res['ok_runs']}, failed={res['failed_runs']}) ===")
            if res.get("stats_csv"):
                print(f"  Exported CSV: {res['stats_csv']} ({res['stats_rows']} rows)")
            for e in res["errors"]:
                print(f"  ERROR: {e}")
            for w in res["warnings"]:
                print(f"  WARN:  {w}")
        return 0 if res["passed"] else 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())

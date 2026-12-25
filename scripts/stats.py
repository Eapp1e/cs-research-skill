#!/usr/bin/env python3
"""
Multi-Seed Statistical Rigor & Publication LaTeX/Markdown Table Builder (v2.0).

Eliminates hand-copied table typos and weak single-seed reporting:
  1. Reads raw multi-seed CSV or JSON experiment runs (`method`, `dataset`, `seed`, metrics...).
  2. Computes per-(dataset, method, metric): n, mean, sample SD, median, IQR, 95% bootstrap CI.
  3. Flags `n < 3` seed-insufficiency warnings automatically.
  4. Computes paired sign-flip permutation p-value, paired Wilcoxon signed-rank p-value,
     Holm-Bonferroni multiple-comparison adjusted `p_holm`, and Cliff's delta effect size vs `--ours`.
  5. Supports `--delta` to report absolute & relative gain vs strongest baseline.
  6. Exports publication-grade LaTeX `booktabs` (`--tex-out`) and Markdown (`--md-out`) tables.

Zero external dependencies (Python 3.8+ stdlib only).
"""

import argparse
import csv
import itertools
import json
import math
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple


def load_runs(input_path: Path) -> List[Dict[str, object]]:
    suf = input_path.suffix.lower()
    if suf == ".json":
        data = json.loads(input_path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and "runs" in data:
            return list(data["runs"])
        if isinstance(data, list):
            return data
        raise ValueError("JSON input must be a list of run dicts or {'runs': [...]}")
    if suf == ".csv":
        rows: List[Dict[str, object]] = []
        with input_path.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                parsed: Dict[str, object] = {}
                for k, v in row.items():
                    if k is None:
                        continue
                    ks = k.strip()
                    vs = (v or "").strip()
                    if ks in ("method", "dataset", "task", "model"):
                        parsed[ks] = vs
                    else:
                        try:
                            parsed[ks] = float(vs)
                        except ValueError:
                            parsed[ks] = vs
                rows.append(parsed)
        return rows
    raise ValueError(f"Unsupported file format: {suf} (use .csv or .json)")


def percentile(sorted_vals: Sequence[float], p: float) -> float:
    if not sorted_vals:
        return 0.0
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    k = (len(sorted_vals) - 1) * p
    lo = math.floor(k)
    hi = math.ceil(k)
    if lo == hi:
        return sorted_vals[int(k)]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def bootstrap_ci95(vals: Sequence[float], n_boot: int = 2000, seed: int = 42) -> Tuple[float, float]:
    n = len(vals)
    if n == 0:
        return (0.0, 0.0)
    if n == 1:
        return (vals[0], vals[0])
    rng = random.Random(seed)
    means = []
    for _ in range(n_boot):
        sample = [vals[rng.randrange(n)] for _ in range(n)]
        means.append(sum(sample) / n)
    means.sort()
    return (round(percentile(means, 0.025), 4), round(percentile(means, 0.975), 4))


def paired_sign_flip_pvalue(xs: Sequence[float], ys: Sequence[float], seed: int = 42) -> Optional[float]:
    """Exact two-sided paired sign-flip permutation test (exact for n<=12, MC 10k for n>12)."""
    n = min(len(xs), len(ys))
    if n < 2:
        return None
    diffs = [xs[i] - ys[i] for i in range(n)]
    obs = abs(sum(diffs) / n)
    if obs == 0.0:
        return 1.0
    if n <= 12:
        extreme = 0
        total = 1 << n
        for signs in itertools.product((-1.0, 1.0), repeat=n):
            stat = abs(sum(s * d for s, d in zip(signs, diffs)) / n)
            if stat >= obs - 1e-12:
                extreme += 1
        return round(extreme / total, 5)
    rng = random.Random(seed)
    trials = 10000
    extreme = 0
    for _ in range(trials):
        stat = abs(sum((1.0 if rng.random() < 0.5 else -1.0) * d for d in diffs) / n)
        if stat >= obs - 1e-12:
            extreme += 1
    return round((extreme + 1) / (trials + 1), 5)


def paired_wilcoxon_pvalue(xs: Sequence[float], ys: Sequence[float]) -> Optional[float]:
    """Two-sided paired Wilcoxon signed-rank test (exact for non-zero n<=12, normal approx for n>12)."""
    n_raw = min(len(xs), len(ys))
    diffs = [xs[i] - ys[i] for i in range(n_raw) if abs(xs[i] - ys[i]) > 1e-12]
    n = len(diffs)
    if n < 2:
        return None
    # Assign average ranks to |diffs|
    indexed = sorted(enumerate(abs(d) for d in diffs), key=lambda kv: kv[1])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(indexed[j + 1][1] - indexed[i][1]) <= 1e-12:
            j += 1
        avg_rank = (i + j + 2) / 2.0
        for k in range(i, j + 1):
            ranks[indexed[k][0]] = avg_rank
        i = j + 1

    w_pos = sum(r for r, d in zip(ranks, diffs) if d > 0)
    w_tot = sum(ranks)
    obs_dev = abs(w_pos - w_tot / 2.0)

    if n <= 12:
        extreme = 0
        total = 1 << n
        for signs in itertools.product((0, 1), repeat=n):
            s_pos = sum(r for r, bit in zip(ranks, signs) if bit)
            if abs(s_pos - w_tot / 2.0) >= obs_dev - 1e-12:
                extreme += 1
        return round(extreme / total, 5)

    mean_w = n * (n + 1) / 4.0
    var_w = n * (n + 1) * (2 * n + 1) / 24.0
    if var_w <= 0:
        return 1.0
    z = max(0.0, obs_dev - 0.5) / math.sqrt(var_w)
    return round(min(1.0, math.erfc(z / math.sqrt(2.0))), 5)


def holm_bonferroni_adjust(pvals: Sequence[Optional[float]]) -> List[Optional[float]]:
    """Step-down Holm-Bonferroni family-wise error correction preserving original order."""
    indexed = [(i, p) for i, p in enumerate(pvals) if p is not None]
    m = len(indexed)
    out: List[Optional[float]] = [None] * len(pvals)
    if m == 0:
        return out
    indexed.sort(key=lambda kv: kv[1])
    running_max = 0.0
    for rank, (orig_i, p) in enumerate(indexed):
        adj = min(1.0, p * (m - rank))
        running_max = max(running_max, adj)
        out[orig_i] = round(running_max, 5)
    return out


def cliffs_delta(xs: Sequence[float], ys: Sequence[float]) -> Tuple[float, str]:
    """Non-parametric Cliff's delta effect size with Romano et al. magnitude thresholds."""
    if not xs or not ys:
        return 0.0, "negligible"
    gt = sum(1 for x in xs for y in ys if x > y)
    lt = sum(1 for x in xs for y in ys if x < y)
    d = (gt - lt) / (len(xs) * len(ys))
    ad = abs(d)
    if ad < 0.147:
        mag = "negligible"
    elif ad < 0.33:
        mag = "small"
    elif ad < 0.474:
        mag = "medium"
    else:
        mag = "large"
    return round(d, 4), mag


def escape_tex(text: str) -> str:
    """Escape LaTeX special characters in text cells (prevents pdflatex crash on underscores)."""
    for ch, rep in (("\\", "\\textbackslash{}"), ("_", "\\_"), ("%", "\\%"), ("&", "\\&"), ("#", "\\#")):
        text = text.replace(ch, rep)
    return text


def summarize_and_build(
    runs: List[Dict[str, object]],
    metrics: List[str],
    lower_better: List[str],
    ours_name: str = "",
    decimals: int = 2,
    include_delta: bool = False,
    caption: str = "Main quantitative comparison (mean $\\pm$ SD across seeds).",
    label: str = "tab:main_results",
) -> Tuple[Dict[str, object], str, str]:
    lower_set = {m.strip().lower() for m in lower_better}
    grouped: Dict[str, Dict[str, Dict[str, List[Tuple[str, float]]]]] = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    methods_order: List[str] = []
    datasets_order: List[str] = []

    for r in runs:
        ds = str(r.get("dataset") or r.get("task") or "Default")
        meth = str(r.get("method") or r.get("model") or "Unknown")
        sd = str(r.get("seed", len(grouped[ds][meth])))
        if ds not in datasets_order:
            datasets_order.append(ds)
        if meth not in methods_order:
            methods_order.append(meth)
        for m in metrics:
            if m in r and isinstance(r[m], (int, float)):
                grouped[ds][meth][m].append((sd, float(r[m])))

    warnings: List[str] = []
    stats_out: Dict[str, Dict[str, Dict[str, Dict[str, object]]]] = {}

    for ds in datasets_order:
        stats_out[ds] = {}
        for meth in methods_order:
            stats_out[ds][meth] = {}
            for m in metrics:
                pairs = sorted(grouped[ds][meth].get(m, []), key=lambda x: x[0])
                vals = [v for _, v in pairs]
                n = len(vals)
                if n == 0:
                    continue
                if n < 3:
                    warnings.append(f"[LOW-SEEDS] ({ds}, {meth}, {m}) has only n={n} seed(s) (recommend >=3 seeds).")
                mean_v = sum(vals) / n
                sd_v = statistics.stdev(vals) if n >= 2 else 0.0
                s_vals = sorted(vals)
                med_v = statistics.median(s_vals)
                iqr_v = percentile(s_vals, 0.75) - percentile(s_vals, 0.25)
                ci_lo, ci_hi = bootstrap_ci95(vals)
                stats_out[ds][meth][m] = {
                    "n": n,
                    "mean": round(mean_v, 4),
                    "std": round(sd_v, 4),
                    "median": round(med_v, 4),
                    "iqr": round(iqr_v, 4),
                    "ci95": [ci_lo, ci_hi],
                    "values": vals,
                }

    # Significance tests comparing `ours_name` against every other method + Holm-Bonferroni adjustment
    sig_tests: List[Dict[str, object]] = []
    if ours_name and ours_name in methods_order:
        for ds in datasets_order:
            for m in metrics:
                ours_cell = stats_out[ds].get(ours_name, {}).get(m)
                if not ours_cell:
                    continue
                ours_vals = ours_cell["values"]
                family_entries: List[Dict[str, object]] = []
                for other in methods_order:
                    if other == ours_name:
                        continue
                    oth_cell = stats_out[ds].get(other, {}).get(m)
                    if not oth_cell:
                        continue
                    pval = paired_sign_flip_pvalue(ours_vals, oth_cell["values"])
                    wpval = paired_wilcoxon_pvalue(ours_vals, oth_cell["values"])
                    delta, mag = cliffs_delta(ours_vals, oth_cell["values"])
                    family_entries.append(
                        {
                            "dataset": ds,
                            "metric": m,
                            "ours": ours_name,
                            "baseline": other,
                            "paired_perm_p": pval,
                            "wilcoxon_p": wpval,
                            "p_holm": None,
                            "cliffs_delta": delta,
                            "effect_magnitude": mag,
                        }
                    )
                adj = holm_bonferroni_adjust([e["paired_perm_p"] for e in family_entries])
                for e, ph in zip(family_entries, adj):
                    e["p_holm"] = ph
                    sig_tests.append(e)

    # Identify best & second-best per (ds, metric), plus Delta vs best baseline
    ranks: Dict[Tuple[str, str], Tuple[Optional[str], Optional[str]]] = {}
    deltas_vs_best_base: Dict[Tuple[str, str], Dict[str, object]] = {}
    for ds in datasets_order:
        for m in metrics:
            cands = [(meth, stats_out[ds][meth][m]["mean"]) for meth in methods_order if m in stats_out[ds].get(meth, {})]
            rev = m.lower() not in lower_set
            cands.sort(key=lambda x: x[1], reverse=rev)
            best = cands[0][0] if len(cands) >= 1 else None
            second = cands[1][0] if len(cands) >= 2 else None
            ranks[(ds, m)] = (best, second)

            if ours_name and m in stats_out[ds].get(ours_name, {}):
                base_cands = [(meth, val) for meth, val in cands if meth != ours_name]
                if base_cands:
                    b_name, b_mean = base_cands[0]
                    o_mean = float(stats_out[ds][ours_name][m]["mean"])
                    d_abs = round(o_mean - b_mean, 4)
                    d_pct = round(100.0 * (o_mean - b_mean) / abs(b_mean), 2) if abs(b_mean) > 1e-12 else 0.0
                    deltas_vs_best_base[(ds, m)] = {
                        "best_baseline": b_name,
                        "delta_abs": d_abs,
                        "delta_pct": d_pct,
                    }

    # Check if `ours` beats the strongest multi-seed baseline significantly (p < 0.05) per (ds, metric)
    ours_sig_map: Dict[Tuple[str, str], str] = {}
    if ours_name:
        for ds in datasets_order:
            for m in metrics:
                rel = [t for t in sig_tests if t["dataset"] == ds and t["metric"] == m and t["paired_perm_p"] is not None]
                if not rel:
                    continue
                multi_cands = [
                    (meth, stats_out[ds][meth][m]["mean"])
                    for meth in methods_order
                    if meth != ours_name and m in stats_out[ds].get(meth, {}) and stats_out[ds][meth][m]["n"] >= 2
                ]
                if not multi_cands:
                    continue
                multi_cands.sort(key=lambda x: x[1], reverse=(m.lower() not in lower_set))
                strongest_base = multi_cands[0][0]
                hit = next((t for t in rel if t["baseline"] == strongest_base), None)
                if hit and hit["paired_perm_p"] is not None:
                    if hit["paired_perm_p"] < 0.01:
                        ours_sig_map[(ds, m)] = "$^{**}$"
                    elif hit["paired_perm_p"] < 0.05:
                        ours_sig_map[(ds, m)] = "$^{*}$"

    fmt = f"{{:.{decimals}f}}"

    # Render LaTeX booktabs table
    col_specs = "l" + ("c" * (len(datasets_order) * len(metrics)))
    tex_lines = [
        "% Auto-generated by stats.py v2.0 — DO NOT hand-edit numbers!",
        "\\begin{table}[t]",
        "\\centering",
        f"\\caption{{{caption}}}",
        f"\\label{{{label}}}",
        f"\\begin{{tabular}}{{{col_specs}}}",
        "\\toprule",
    ]
    if len(datasets_order) > 1:
        top_hdr = ["Method"]
        cmids = []
        col_idx = 2
        for ds in datasets_order:
            top_hdr.append(f"\\multicolumn{{{len(metrics)}}}{{c}}{{{escape_tex(ds)}}}")
            cmids.append(f"\\cmidrule(lr){{{col_idx}-{col_idx + len(metrics) - 1}}}")
            col_idx += len(metrics)
        tex_lines.append(" & ".join(top_hdr) + " \\\\")
        tex_lines.append(" ".join(cmids))
        sub_hdr = [""] + [f"{escape_tex(m)} ($\\downarrow$)" if m.lower() in lower_set else f"{escape_tex(m)} ($\\uparrow$)" for _ in datasets_order for m in metrics]
        tex_lines.append(" & ".join(sub_hdr) + " \\\\")
    else:
        hdr = ["Method"] + [f"{escape_tex(m)} ($\\downarrow$)" if m.lower() in lower_set else f"{escape_tex(m)} ($\\uparrow$)" for m in metrics]
        tex_lines.append(" & ".join(hdr) + " \\\\")
    tex_lines.append("\\midrule")

    # Render Markdown table alongside LaTeX
    md_cols = [
        f"{ds} / {m} ({'↓' if m.lower() in lower_set else '↑'})" if len(datasets_order) > 1 else f"{m} ({'↓' if m.lower() in lower_set else '↑'})"
        for ds in datasets_order
        for m in metrics
    ]
    md_lines = [
        "| Method | " + " | ".join(md_cols) + " |",
        "| :--- | " + " | ".join([":---:"] * len(md_cols)) + " |",
    ]

    for meth in methods_order:
        esc_meth = escape_tex(meth)
        tex_cells = [f"\\textbf{{{esc_meth}}}" if meth == ours_name else esc_meth]
        md_cells = [f"**{meth}**" if meth == ours_name else meth]
        for ds in datasets_order:
            for m in metrics:
                cell = stats_out[ds].get(meth, {}).get(m)
                if not cell:
                    tex_cells.append("--")
                    md_cells.append("--")
                    continue
                val_tex = f"{fmt.format(cell['mean'])} $\\pm$ {fmt.format(cell['std'])}"
                val_md = f"{fmt.format(cell['mean'])} ± {fmt.format(cell['std'])}"
                best_m, sec_m = ranks[(ds, m)]
                if meth == best_m:
                    val_tex = f"\\textbf{{{val_tex}}}"
                    val_md = f"**{val_md}**"
                elif meth == sec_m:
                    val_tex = f"\\underline{{{val_tex}}}"
                if meth == ours_name and (ds, m) in ours_sig_map:
                    val_tex += ours_sig_map[(ds, m)]
                    val_md += "**" if ours_sig_map[(ds, m)] == "$^{**}$" else "*"
                tex_cells.append(val_tex)
                md_cells.append(val_md)
        tex_lines.append(" & ".join(tex_cells) + " \\\\")
        md_lines.append("| " + " | ".join(md_cells) + " |")

    if include_delta and ours_name and deltas_vs_best_base:
        tex_lines.append("\\midrule")
        d_tex = ["$\\Delta$ vs. Best Baseline"]
        d_md = ["**Δ vs. Best Baseline**"]
        for ds in datasets_order:
            for m in metrics:
                info = deltas_vs_best_base.get((ds, m))
                if not info:
                    d_tex.append("--")
                    d_md.append("--")
                    continue
                sign = "+" if info["delta_abs"] >= 0 else ""
                d_tex.append(f"{sign}{fmt.format(info['delta_abs'])} ({sign}{info['delta_pct']:.1f}\\%)")
                d_md.append(f"{sign}{fmt.format(info['delta_abs'])} ({sign}{info['delta_pct']:.1f}%)")
        tex_lines.append(" & ".join(d_tex) + " \\\\")
        md_lines.append("| " + " | ".join(d_md) + " |")

    tex_lines.extend(["\\bottomrule", "\\end{tabular}", "\\end{table}", ""])
    md_lines.append("")

    clean_stats = {
        ds: {
            meth: {m: {k: v for k, v in cell.items() if k != "values"} for m, cell in mdict.items()}
            for meth, mdict in ddict.items()
        }
        for ds, ddict in stats_out.items()
    }
    report = {
        "datasets": datasets_order,
        "methods": methods_order,
        "metrics": metrics,
        "stats": clean_stats,
        "significance_tests": sig_tests,
        "deltas_vs_best_baseline": {f"{ds}|{m}": v for (ds, m), v in deltas_vs_best_base.items()},
        "warnings": warnings,
    }
    return report, "\n".join(tex_lines), "\n".join(md_lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute multi-seed statistics, paired permutation/Wilcoxon + Holm-Bonferroni p-values, Cliff's delta & LaTeX/MD tables.")
    parser.add_argument("--input", "-i", type=Path, required=True, help="Raw multi-seed runs (.csv or .json)")
    parser.add_argument("--metrics", "-m", required=True, help="Comma-separated metric columns (e.g., accuracy,latency_ms)")
    parser.add_argument("--lower-better", default="", help="Comma-separated metrics where lower is better (e.g., latency_ms,ppl)")
    parser.add_argument("--ours", default="", help="Name of your method for bold label & paired significance tests")
    parser.add_argument("--decimals", type=int, default=2, help="Uniform decimal places in tables")
    parser.add_argument("--delta", action="store_true", help="Include Delta vs. Best Baseline summary row")
    parser.add_argument("--caption", default="Quantitative comparison (mean $\\pm$ SD across seeds; best in \\textbf{bold}, second \\underline{underlined}).")
    parser.add_argument("--label", default="tab:main_results")
    parser.add_argument("--tex-out", type=Path, default=None, help="Output LaTeX table file path")
    parser.add_argument("--md-out", type=Path, default=None, help="Output Markdown table file path")
    parser.add_argument("--json-out", type=Path, default=None, help="Output verified summary stats JSON path")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Print JSON summary to stdout")
    args = parser.parse_args()

    if not args.input.exists():
        print(f"ERROR: Input file not found: {args.input}", file=sys.stderr)
        return 2

    runs = load_runs(args.input)
    metrics = [x.strip() for x in args.metrics.split(",") if x.strip()]
    lower_b = [x.strip() for x in args.lower_better.split(",") if x.strip()]

    report, tex, md = summarize_and_build(
        runs,
        metrics=metrics,
        lower_better=lower_b,
        ours_name=args.ours,
        decimals=args.decimals,
        include_delta=args.delta,
        caption=args.caption,
        label=args.label,
    )

    if args.tex_out:
        args.tex_out.parent.mkdir(parents=True, exist_ok=True)
        args.tex_out.write_text(tex, encoding="utf-8")
    if args.md_out:
        args.md_out.parent.mkdir(parents=True, exist_ok=True)
        args.md_out.write_text(md, encoding="utf-8")
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if args.as_json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(tex)
        if report["significance_tests"]:
            print("% Paired Significance Summary:")
            for st in report["significance_tests"]:
                print(
                    f"%   [{st['dataset']} | {st['metric']}] {st['ours']} vs {st['baseline']}: "
                    f"perm_p={st['paired_perm_p']}, wilcoxon_p={st['wilcoxon_p']}, "
                    f"p_holm={st['p_holm']}, Cliff's d={st['cliffs_delta']} ({st['effect_magnitude']})"
                )
        for w in report["warnings"]:
            print(f"% WARN: {w}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())

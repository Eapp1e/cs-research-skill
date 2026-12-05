#!/usr/bin/env python3
"""
CS Publication Figure Style Kit, Chart Recipes & Layout QA Helper v2.0.

Enforces 5 hard publication rules:
  1. Exact venue physical column widths (zero LaTeX rescaling)
  2. Vector-first export (PDF + SVG) + 300-600 DPI PNG + grayscale QA preview
  3. Okabe-Ito colorblind-safe palette + redundant line/marker encoding
  4. Readable typography (>=6pt floor) + aligned figure-level panel labels (a)/(b)/(c)
  5. Automatic CJK + Times/Serif font configuration with unicode_minus=False

Upgrades in v2.0:
  - Programmatic `audit_layout(fig)` detecting:
      * Tick label bounding-box overlaps (X and Y)
      * Font sizes below 6.0 pt floor
      * Text artists clipped outside figure bounds
      * Missing font / CJK glyph fallback warnings
  - 4 ready-to-use CS publication chart recipes:
      * `plot_pareto_frontier` (Accuracy vs Latency/Cost with "Better" arrow)
      * `plot_latency_cdf` (Systems CDF with P95/P99 vertical markers)
      * `plot_small_n_boxstrip` (Pitfall P1 safe: box + individual jitter points for n<10)
      * `plot_ablation_horizontal` (Sorted horizontal bars from 0 with baseline line)

Gracefully handles environments without matplotlib/Pillow installed.
"""

import argparse
import json
import sys
import warnings
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

VENUE_WIDTH_PRESETS: Dict[str, Tuple[float, float]] = {
    "ieee_single": (3.48, 2.45),
    "ieee_double": (7.16, 2.80),
    "acm_single": (3.33, 2.40),
    "acm_double": (7.00, 2.80),
    "neurips_full": (5.50, 2.80),
    "neurips_half": (2.68, 2.15),
    "icml_single": (3.25, 2.35),
    "icml_double": (6.75, 2.75),
    "nature_single": (3.50, 2.60),   # 89 mm
    "nature_double": (7.20, 3.10),   # 183 mm
    "zh_single": (3.07, 2.30),       # ~7.8 cm (计算机学报/软件学报单栏)
    "zh_double": (6.50, 2.80),       # ~16.5 cm (中文核心通栏)
}

OKABE_ITO: List[str] = [
    "#0072B2",  # Blue (Primary / Ours)
    "#D55E00",  # Vermillion (Key Baseline / Alert)
    "#009E73",  # Bluish Green
    "#E69F00",  # Orange
    "#CC79A7",  # Reddish Purple
    "#56B4E9",  # Sky Blue
    "#000000",  # Black
    "#F0E442",  # Yellow (use with dark edge only)
]

LINE_STYLES = ["-", "--", "-.", ":", "-", "--"]
MARKERS = ["o", "s", "^", "D", "v", "P"]

CJK_CANDIDATES = [
    "Noto Sans CJK SC",
    "Source Han Sans SC",
    "Microsoft YaHei",
    "SimHei",
    "SimSun",
    "PingFang SC",
    "WenQuanYi Zen Hei",
]


def setup_publication_style(preset: str = "ieee_single", lang: str = "en", serif: bool = False) -> Tuple[float, float]:
    """Configure matplotlib rcParams for publication-grade CS figures and return (width, height)."""
    import matplotlib as mpl
    import matplotlib.font_manager as fm

    if preset not in VENUE_WIDTH_PRESETS:
        raise ValueError(f"Unknown preset '{preset}'. Available: {sorted(VENUE_WIDTH_PRESETS)}")

    w, h = VENUE_WIDTH_PRESETS[preset]
    available_fonts = {f.name for f in fm.fontManager.ttflist}

    cjk_found = [cjk for cjk in CJK_CANDIDATES if cjk in available_fonts]
    if lang == "zh" and not cjk_found:
        warnings.warn(
            "No CJK font found in matplotlib font cache; Chinese glyphs may render as boxes. "
            "Install Noto Sans CJK SC or SimHei/Microsoft YaHei."
        )

    if lang == "zh":
        # Put Times/Arial first for crisp ASCII/digits if paired with CJK fallback, OR CJK first for guaranteed coverage
        base = ["Times New Roman", "SimSun"] if serif else []
        font_list = base + cjk_found + ["DejaVu Sans"]
    else:
        font_list = (["Times New Roman", "DejaVu Serif"] if serif else ["Arial", "Helvetica", "DejaVu Sans"]) + cjk_found

    mpl.rcParams.update(
        {
            "figure.figsize": (w, h),
            "figure.dpi": 150,
            "savefig.dpi": 600,
            "font.family": "serif" if serif else "sans-serif",
            "font.sans-serif": font_list,
            "font.serif": font_list,
            "font.size": 8.0,
            "axes.titlesize": 8.5,
            "axes.labelsize": 8.0,
            "xtick.labelsize": 7.0,
            "ytick.labelsize": 7.0,
            "legend.fontsize": 7.0,
            "legend.frameon": False,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.linewidth": 0.75,
            "axes.grid": True,
            "grid.linestyle": "--",
            "grid.alpha": 0.25,
            "grid.linewidth": 0.5,
            "lines.linewidth": 1.4,
            "lines.markersize": 4.2,
            "axes.unicode_minus": False,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
        }
    )
    return w, h


def add_panel_labels(fig, axes: Sequence, labels: Optional[Sequence[str]] = None, dx: float = -0.01, dy: float = 0.015) -> None:
    """Align panel labels (a), (b), (c) uniformly in figure coordinates inside canvas bounds."""
    fig.canvas.draw()
    # Ensure sufficient headroom at top so panel labels never clip canvas
    max_y1 = max(ax.get_position().y1 for ax in axes)
    if max_y1 > 0.91:
        fig.subplots_adjust(top=0.90)
        fig.canvas.draw()
    lbls = labels or [f"({chr(ord('a') + i)})" for i in range(len(axes))]
    for ax, lbl in zip(axes, lbls):
        bbox = ax.get_position()
        x = max(0.005, bbox.x0 + dx)
        y = min(0.985, bbox.y1 + dy)
        fig.text(x, y, lbl, fontsize=8.5, fontweight="bold", va="bottom", ha="left")


def _boxes_overlap(b1, b2, pad: float = 0.5) -> bool:
    return not (
        b1.x1 - pad <= b2.x0
        or b2.x1 - pad <= b1.x0
        or b1.y1 - pad <= b2.y0
        or b2.y1 - pad <= b1.y0
    )


def _in_range_tick_labels(ax, axis: str):
    """Return only rendered tick labels whose tick coordinate lies within the visible axis limits."""
    lo, hi = (ax.get_xlim() if axis == "x" else ax.get_ylim())
    lo, hi = min(lo, hi), max(lo, hi)
    eps = abs(hi - lo) * 1e-6 + 1e-9
    ticks = ax.get_xaxis().get_major_ticks() if axis == "x" else ax.get_yaxis().get_major_ticks()
    kept = []
    for t in ticks:
        loc = t.get_loc()
        if lo - eps <= loc <= hi + eps:
            lbl = t.label1
            if lbl.get_visible() and lbl.get_text().strip():
                kept.append(lbl)
    return kept


def audit_layout(fig, min_font_pt: float = 6.0) -> Dict[str, List[str]]:
    """Deterministic visual QA check: tick overlap, tiny fonts (<6pt), and text clipping."""
    import matplotlib.text as mtext

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    fig_bbox = fig.get_window_extent(renderer=renderer)

    issues: Dict[str, List[str]] = {
        "tiny_fonts": [],
        "tick_overlaps": [],
        "clipped_text": [],
        "legend_overlaps": [],
    }

    # Collect all tick Text artists (including Matplotlib's unrendered out-of-range ticks)
    all_tick_artists = set()
    active_tick_artists = set()
    for ax in fig.axes:
        for t in ax.get_xaxis().get_major_ticks() + ax.get_yaxis().get_major_ticks():
            all_tick_artists.add(t.label1)
            all_tick_artists.add(t.label2)
        for lbl in _in_range_tick_labels(ax, "x") + _in_range_tick_labels(ax, "y"):
            active_tick_artists.add(lbl)

    # 1. Check all rendered text objects for font size floor & figure bounds clipping
    for artist in fig.findobj(mtext.Text):
        if artist in all_tick_artists and artist not in active_tick_artists:
            continue
        txt = artist.get_text().strip()
        if not txt or not artist.get_visible():
            continue
        fsize = float(artist.get_fontsize())
        if fsize < min_font_pt:
            issues["tiny_fonts"].append(f"Text '{txt[:30]}' uses {fsize:.1f}pt (< {min_font_pt}pt floor)")
        try:
            tb = artist.get_window_extent(renderer=renderer)
            if tb.width > 0 and tb.height > 0:
                margin = 4.0
                if (
                    tb.x0 < fig_bbox.x0 - margin
                    or tb.x1 > fig_bbox.x1 + margin
                    or tb.y0 < fig_bbox.y0 - margin
                    or tb.y1 > fig_bbox.y1 + margin
                ):
                    issues["clipped_text"].append(f"Text '{txt[:30]}' extends outside figure bounds")
        except Exception:
            pass

    # 2. Check tick-label collisions on every axis (in-range ticks only)
    for ax_idx, ax in enumerate(fig.axes):
        for axis_name in ("x", "y"):
            boxes = []
            for lbl in _in_range_tick_labels(ax, axis_name):
                try:
                    bb = lbl.get_window_extent(renderer=renderer)
                    if bb.width > 0 and bb.height > 0:
                        boxes.append((lbl.get_text().strip(), bb))
                except Exception:
                    continue
            for i in range(len(boxes) - 1):
                if _boxes_overlap(boxes[i][1], boxes[i + 1][1]):
                    issues["tick_overlaps"].append(
                        f"Axis {ax_idx} {axis_name}-ticks overlap: '{boxes[i][0]}' vs '{boxes[i + 1][0]}'"
                    )
                    break

    # 3. Check legend-vs-data collisions (plotted vertices piercing legend box)
    for ax_idx, ax in enumerate(fig.axes):
        leg = ax.get_legend()
        if leg is None or not leg.get_visible():
            continue
        try:
            lbox = leg.get_window_extent(renderer=renderer)
        except Exception:
            continue
        hit_count = 0
        for line in ax.get_lines():
            if not line.get_visible() or line.get_label().startswith("_"):
                continue
            xdata, ydata = line.get_xdata(), line.get_ydata()
            if len(xdata) == 0:
                continue
            pts = ax.transData.transform(list(zip(xdata, ydata)))
            for px, py in pts:
                if lbox.x0 + 2 <= px <= lbox.x1 - 2 and lbox.y0 + 2 <= py <= lbox.y1 - 2:
                    hit_count += 1
        for col in ax.collections:
            offsets = col.get_offsets()
            if len(offsets) == 0:
                continue
            pts = ax.transData.transform(offsets)
            for px, py in pts:
                if lbox.x0 + 2 <= px <= lbox.x1 - 2 and lbox.y0 + 2 <= py <= lbox.y1 - 2:
                    hit_count += 1
        if hit_count > 0:
            issues["legend_overlaps"].append(
                f"Axis {ax_idx} legend overlaps {hit_count} plotted data point(s) — relocate legend or expand ylim."
            )

    return issues


def audit_and_export(fig, out_base: Path, dpi: int = 300, make_grayscale: bool = True, apply_tight_layout: bool = True) -> Dict[str, object]:
    """Export PDF + SVG + PNG (+ grayscale QA PNG) while running deterministic layout & glyph QA."""
    out_base = Path(out_base)
    out_base.parent.mkdir(parents=True, exist_ok=True)

    captured: List[str] = []
    with warnings.catch_warnings(record=True) as wlog:
        warnings.simplefilter("always")
        if apply_tight_layout:
            fig.tight_layout(pad=0.35)
        layout_issues = audit_layout(fig)
        pdf_path = out_base.with_suffix(".pdf")
        svg_path = out_base.with_suffix(".svg")
        png_path = out_base.with_suffix(".png")
        fig.savefig(pdf_path, bbox_inches="tight")
        fig.savefig(svg_path, bbox_inches="tight")
        fig.savefig(png_path, dpi=dpi, bbox_inches="tight")
        for w in wlog:
            captured.append(str(w.message))

    gray_path = None
    if make_grayscale:
        try:
            from PIL import Image

            img = Image.open(png_path).convert("L")
            gray_path = out_base.with_name(out_base.name + "_gray.png")
            img.save(gray_path)
        except ImportError:
            pass

    glyph_issues = [msg for msg in captured if "missing from" in msg.lower() or "glyph" in msg.lower()]
    total_layout_bugs = sum(len(v) for v in layout_issues.values())
    return {
        "outputs": {
            "pdf": str(pdf_path),
            "svg": str(svg_path),
            "png": str(png_path),
            "grayscale_qa": str(gray_path) if gray_path else None,
        },
        "warnings": captured,
        "glyph_issues": glyph_issues,
        "layout_issues": layout_issues,
        "qa_passed": len(glyph_issues) == 0 and total_layout_bugs == 0,
    }


# ===================== CS PUBLICATION CHART RECIPES =====================

def plot_pareto_frontier(
    ax,
    points: Sequence[Tuple[str, float, float, bool]],
    xlabel: str,
    ylabel: str,
    better_dir: str = "top-left",
) -> None:
    """Plot Accuracy-vs-Latency/Cost Pareto scatter. points=[(name, x, y, is_ours), ...]."""
    for idx, (name, x, y, is_ours) in enumerate(points):
        color = OKABE_ITO[0] if is_ours else OKABE_ITO[(idx % 5) + 1]
        marker = "*" if is_ours else MARKERS[idx % len(MARKERS)]
        size = 95 if is_ours else 36
        ax.scatter([x], [y], color=color, marker=marker, s=size, zorder=4 if is_ours else 3, edgecolors="white", linewidths=0.5)
        ax.annotate(name, (x, y), xytext=(4, 3), textcoords="offset points", fontsize=6.8, fontweight="bold" if is_ours else "normal")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if better_dir == "top-left":
        ax.annotate("Better", xy=(0.08, 0.92), xytext=(0.24, 0.78), xycoords="axes fraction",
                    arrowprops=dict(arrowstyle="->", lw=0.9, color="#333333"), fontsize=6.8, color="#333333")


def plot_latency_cdf(ax, series: Dict[str, Sequence[float]], xlabel: str = "Latency (ms)") -> None:
    """Plot systems latency CDF with explicit P95 and P99 horizontal guide lines."""
    for idx, (label, vals) in enumerate(series.items()):
        s = sorted(vals)
        n = len(s)
        ys = [(i + 1) / n for i in range(n)]
        ax.plot(s, ys, label=label, color=OKABE_ITO[idx % len(OKABE_ITO)], linestyle=LINE_STYLES[idx % len(LINE_STYLES)])
    ax.axhline(0.95, color="#666666", linestyle=":", linewidth=0.7)
    ax.axhline(0.99, color="#333333", linestyle="--", linewidth=0.7)
    ax.text(ax.get_xlim()[1], 0.95, " P95", va="center", ha="left", fontsize=6.5, color="#555555")
    ax.text(ax.get_xlim()[1], 0.99, " P99", va="center", ha="left", fontsize=6.5, color="#222222")
    ax.set_ylim(0.0, 1.03)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("CDF")
    ax.legend(loc="lower right")


def plot_small_n_boxstrip(ax, groups: Dict[str, Sequence[float]], ylabel: str) -> None:
    """Pitfall P1-safe chart for small sample sizes (n < 10): boxplot + individual raw points."""
    labels = list(groups.keys())
    data = [list(groups[k]) for k in labels]
    ax.boxplot(data, positions=range(len(labels)), widths=0.45, showfliers=False,
               medianprops=dict(color="#111111", linewidth=1.2), boxprops=dict(linewidth=0.8))
    for i, vals in enumerate(data):
        xs = [i + ((j - (len(vals) - 1) / 2.0) * 0.05) for j in range(len(vals))]
        ax.scatter(xs, vals, color=OKABE_ITO[i % len(OKABE_ITO)], s=18, zorder=4, alpha=0.85)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels)
    ax.set_ylabel(ylabel)


def plot_ablation_horizontal(ax, items: Sequence[Tuple[str, float]], xlabel: str, full_ref: Optional[float] = None) -> None:
    """Horizontal ablation bar chart starting strictly at 0 (Pitfall P4 safe)."""
    names = [x[0] for x in items]
    vals = [x[1] for x in items]
    y_pos = list(range(len(names)))
    colors = [OKABE_ITO[0] if i == 0 else "#7F8C8D" for i in range(len(names))]
    ax.barh(y_pos, vals, color=colors, height=0.58)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(names)
    ax.invert_yaxis()
    ax.set_xlim(left=0)
    if full_ref is not None:
        ax.axvline(full_ref, color=OKABE_ITO[1], linestyle="--", linewidth=0.9)
    ax.set_xlabel(xlabel)


def plot_scaling_curves_ci(
    ax,
    xs: Sequence[float],
    series: Dict[str, Tuple[Sequence[float], Sequence[float]]],
    xlabel: str,
    ylabel: str,
    log_x: bool = False,
) -> None:
    """Plot multi-seed mean curves with shaded +/- SD or 95% CI bands (AI/ML scaling & training)."""
    for idx, (label, (means, errs)) in enumerate(series.items()):
        c = OKABE_ITO[idx % len(OKABE_ITO)]
        ls = LINE_STYLES[idx % len(LINE_STYLES)]
        mk = MARKERS[idx % len(MARKERS)]
        lo = [m - e for m, e in zip(means, errs)]
        hi = [m + e for m, e in zip(means, errs)]
        ax.plot(xs, means, label=label, color=c, linestyle=ls, marker=mk)
        ax.fill_between(xs, lo, hi, color=c, alpha=0.16, linewidth=0)
    if log_x:
        ax.set_xscale("log")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.legend(loc="lower right")


def plot_security_roc_logfpr(
    ax,
    curves: Dict[str, Tuple[Sequence[float], Sequence[float]]],
    highlight_fpr: float = 1e-3,
) -> None:
    """Security/ML log-FPR ROC curve highlighting TPR at low FPR (e.g., 1e-3)."""
    for idx, (label, (fprs, tprs)) in enumerate(curves.items()):
        c = OKABE_ITO[idx % len(OKABE_ITO)]
        ls = LINE_STYLES[idx % len(LINE_STYLES)]
        # Estimate TPR near highlight_fpr
        tpr_at = min(zip(fprs, tprs), key=lambda kv: abs(kv[0] - highlight_fpr))[1]
        ax.plot(fprs, tprs, label=f"{label} ({tpr_at * 100:.1f}%)", color=c, linestyle=ls)
    ax.set_xscale("log")
    ax.set_xlim(1e-4, 1.0)
    ax.set_ylim(0.0, 1.03)
    ax.axvline(highlight_fpr, color="#444444", linestyle=":", linewidth=0.9)
    ax.set_xlabel("False Positive Rate (log scale)")
    ax.set_ylabel("True Positive Rate")
    ax.legend(loc="lower right", title=f"TPR @ FPR={highlight_fpr:g}", title_fontsize=6.5)


def plot_heatmap_annotated(
    ax,
    matrix: Sequence[Sequence[float]],
    row_labels: Sequence[str],
    col_labels: Sequence[str],
    cmap: str = "viridis",
    fmt: str = ".2f",
) -> None:
    """Colorblind-safe annotated matrix heatmap with auto-contrasting white/black cell text."""
    im = ax.imshow(matrix, cmap=cmap, aspect="auto")
    flat = [v for row in matrix for v in row]
    mid = (min(flat) + max(flat)) / 2.0 if flat else 0.0
    ax.set_xticks(range(len(col_labels)))
    ax.set_xticklabels(col_labels)
    ax.set_yticks(range(len(row_labels)))
    ax.set_yticklabels(row_labels)
    ax.grid(False)
    for i, row in enumerate(matrix):
        for j, val in enumerate(row):
            txt_color = "white" if val < mid else "#111111"
            ax.text(j, i, format(val, fmt), ha="center", va="center", color=txt_color, fontsize=6.8)
    return im


def plot_grouped_bar_sig(
    ax,
    categories: Sequence[str],
    series: Dict[str, Tuple[Sequence[float], Sequence[float]]],
    ylabel: str,
    sig_stars: Optional[Dict[int, str]] = None,
) -> None:
    """Grouped bar chart from 0 (Pitfall P4 safe) with error bars and optional significance markers."""
    n_groups = len(categories)
    n_series = len(series)
    width = 0.72 / max(1, n_series)
    xs = list(range(n_groups))
    max_tops = [0.0] * n_groups
    hatches = ["", "///", "...", "xxx", "\\\\\\"]
    for s_idx, (label, (means, errs)) in enumerate(series.items()):
        offset = (s_idx - (n_series - 1) / 2.0) * width
        pos = [x + offset for x in xs]
        hpat = hatches[s_idx % len(hatches)]
        ax.bar(
            pos,
            means,
            width=width * 0.92,
            yerr=errs,
            capsize=2.0,
            color=OKABE_ITO[s_idx % len(OKABE_ITO)],
            edgecolor="white",
            linewidth=0.6,
            hatch=hpat,
            label=label,
            error_kw=dict(linewidth=0.75, ecolor="#111111"),
        )
        for g_idx, (m, e) in enumerate(zip(means, errs)):
            max_tops[g_idx] = max(max_tops[g_idx], m + e)
    if sig_stars:
        y_span = max(max_tops) if max_tops else 1.0
        for g_idx, star in sig_stars.items():
            if 0 <= g_idx < n_groups:
                ax.text(g_idx, max_tops[g_idx] + y_span * 0.03, star, ha="center", va="bottom", fontsize=7.5, fontweight="bold")
        ax.set_ylim(0, y_span * 1.18)
    else:
        ax.set_ylim(bottom=0)
    ax.set_xticks(xs)
    ax.set_xticklabels(categories)
    ax.set_ylabel(ylabel)
    ax.legend(loc="upper left", ncol=min(n_series, 3))


def run_demo_test(out_dir: Path, preset: str, lang: str = "en") -> int:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("INFO: matplotlib is not installed in this Python environment. Install via `pip install matplotlib` to render figures.")
        return 0

    setup_publication_style(preset=preset, lang=lang)
    fig, ax = plt.subplots()
    xs = [1, 2, 4, 8, 16]
    if lang == "zh":
        ax.plot(xs, [62.1, 68.4, 74.2, 79.8, 84.5], color=OKABE_ITO[0], linestyle=LINE_STYLES[0], marker=MARKERS[0], label="本文方法")
        ax.plot(xs, [61.5, 65.0, 69.1, 72.3, 75.0], color=OKABE_ITO[1], linestyle=LINE_STYLES[1], marker=MARKERS[1], label="基线方法 (-9.5%)")
        ax.set_xlabel("扩展规模 (N)")
        ax.set_ylabel("准确率 (%)")
    else:
        ax.plot(xs, [62.1, 68.4, 74.2, 79.8, 84.5], color=OKABE_ITO[0], linestyle=LINE_STYLES[0], marker=MARKERS[0], label="Ours")
        ax.plot(xs, [61.5, 65.0, 69.1, 72.3, 75.0], color=OKABE_ITO[1], linestyle=LINE_STYLES[1], marker=MARKERS[1], label="Baseline")
        ax.set_xlabel("Scale Factor (N)")
        ax.set_ylabel("Accuracy (%)")
    ax.legend(loc="lower right")
    report = audit_and_export(fig, out_dir / f"demo_{preset}_{lang}")
    plt.close(fig)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["qa_passed"] else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="CS Publication Figure Style Kit, Recipes & Layout QA Helper v2.0.")
    parser.add_argument("--list-presets", action="store_true", help="List all venue column-width presets and Okabe-Ito colors")
    parser.add_argument("--demo-test", type=Path, default=None, help="Render a demo QA figure into the specified directory")
    parser.add_argument("--preset", default="ieee_single", help="Preset for --demo-test")
    parser.add_argument("--lang", default="en", choices=["en", "zh"], help="Language for --demo-test")
    args = parser.parse_args()

    if args.list_presets or args.demo_test is None:
        print("Venue Width Presets (width_in, height_in):")
        for k, (w, h) in VENUE_WIDTH_PRESETS.items():
            print(f"  - {k:15s}: {w:.2f} x {h:.2f} in")
        print("Okabe-Ito Palette:", ", ".join(OKABE_ITO))
        if args.demo_test is None:
            return 0

    return run_demo_test(args.demo_test, args.preset, lang=args.lang)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())

# 04 · Stage 3–4: Experiments, Integrity Audit & Publication Figures

Distilled from `wanshuiyin/Auto-claude-code-research-in-sleep` (`experiment-audit`, `ablation-planner`), `fcakyon/labrat`, `Haojae/scipilot-figure-skill`, `ChenLiu-1996/figures4papers`, and `HKUSTDial/Supervisor-Skills`.

---

## Part A: Stage 3 — Experiment Protocol & Ablation Planning

### 1. Argumentative Duty Rule (Every Experiment Has One Job)
An experiment section is **NOT a lab log**—it is a structured legal brief. Every table and figure in `experiments/protocol.md` must serve one of 4 explicit duties:
1. **Main Claim Verification (E2E)**: Does our method beat/match strong, fair, current baselines on primary benchmarks/workloads?
2. **Causal Mechanism Proof (Ablations)**: Removing/replacing component $M_i$ drops performance by $\Delta_i$, proving gains come from *our claimed mechanism* rather than incidental engineering.
3. **Efficiency & Scaling Boundary**: Quantify exact resource units—**never conflate** active parameters, total parameters, FLOPs, tokens, wall-clock latency, tail latency (P95/P99), peak VRAM/RAM, or monetary cost.
4. **Robustness, Failure Modes & Alternative Explanations**: Sensitivity to key hyperparameters, OOD/stress regimes, negative controls, and honest error/failure analysis.

### 2. Fairness & Statistical Rigor Checklist
- **Same-Step / Same-Budget Parity**: Compare baselines at identical epochs, token budgets, training compute, or hardware specs. Never compare your tuned 2026 run against a weak un-tuned baseline or stale copied numbers with mismatched preprocessing.
- **Multi-Seed Variance & Significance**: Run ≥3 seeds (≥5 for noisy RL/small-N/HCI studies). Report `mean ± std` (or median + IQR for skewed latency/systems data) and appropriate significance tests (paired t-test / Wilcoxon signed-rank / bootstrap CI / Cliff's delta).
- **Config Diff Before Launch**: Always diff your experiment config against the reference baseline config before launching multi-hour jobs; never delete checkpoints or overwrite raw logs.
- **Structured Machine-Readable Logs**: Save every official run output as JSON/CSV under `experiments/results/` with `run_id`, `seed`, `dataset`, `method`, `config_hash`, `git_commit`, and raw metrics so `scripts/claim_evidence_validator.py` can cross-check every paper number deterministically.

### 3. Bottom-Up 4-Layer Experiment Integrity Audit (GATE 2)
Before writing a single claim in the paper, audit raw code and logs against the **4 Classic AI/Auto-Research Fraud Failure Modes**:
1. **Fake / Circular Ground Truth**: Does evaluation compare against genuine independent labels/oracles, or synthetically leaked model outputs?
2. **Metric Normalization Manipulation**: Are metrics standard community definitions (exact-match, F1, BLEU, mIoU, P99 latency, throughput), or self-normalized/clipped in a way that inflates apparent gains?
3. **Phantom / Stale Results**: Does every reported metric map to an actual, reproducible script and log file from the *final* code revision (not an abandoned branch)?
4. **Scope / Cherry-Picking Inflation**: Are pilot results (e.g., 2 tasks or 100 samples) honestly scoped instead of labeled "comprehensive evaluation"?
5. **Data Contamination & Leakage**: Verify strict train/val/test separation, zero test-set hyperparameter tuning, and temporal/benchmark decontamination for LLM/dataset evaluations.

---

## Part B: Stage 4 — "Think-First" CS Publication Figure Advisor

Never jump straight to `plt.bar()`. Follow the **7-Step Publication Figure Pipeline**:

### Step 1: Classify the Figure's Strategic Role (3 CS Figure Classes)
1. **Figure 1 — Motivated Example / Teaser (Page 1)**: Must communicate the core tension and payoff in **< 10 seconds** to a skimming reviewer. Side-by-side "Prior bottleneck vs. Our solution" or concrete quantitative teaser.
2. **Figure 2 — Solution / Architecture Overview (§Method / §Design)**: Visual blueprint of the entire method/system. Show exact data flow, tensor/message shapes or module boundaries, and visually highlight **what is new (accent color)** vs **standard/frozen components (muted gray)**. Best rendered as clean **TikZ / SVG / Draw.io / vector PDF** (not rasterized low-res bitmaps).
3. **Experimental Result Figures (§Evaluation)**: Quantitative proof plots generated exclusively by reproducible Python scripts (`figures/plot_*.py`) reading directly from `experiments/results/*.json|csv` (zero hand-typed numbers!).

### Step 2: Select Chart Type by Data Profile & Argument (Intercept Pitfalls!)
- **Group comparison ($n < 10$ per group)** → **STOP!** Do NOT draw mean bar charts hiding distribution (Pitfall P1). Use **boxplot/violin + individual stripplot points**.
- **Pareto trade-off (Accuracy vs Latency / Memory / Cost)** → **2D Scatter with Pareto frontier arrow** ("Better" direction explicitly annotated!).
- **Scaling / Training / Convergence curves** → **Line plot with shaded ±1 SD or 95% CI band** (never connect unordered categorical x-axis values with a line! Pitfall P6).
- **Ablation / Factor breakdown** → **Horizontal bar / lollipop / grouped bar** sorted meaningfully, with baseline dashed reference line.
- **Systems latency distributions** → **CDF / CCDF (tail P95/P99/P99.9 clearly marked)**, never a single mean bar!
- **Multi-dimensional comparison** → **Small multiples (faceted subplots)** instead of cluttered 12-line spaghetti plots or 3D pie charts (Pitfalls P3, P12).
- **Pitfalls to Actively Intercept**:
  - **No Dual Y-Axes** (Pitfall P2: implies artificial correlation → split into stacked subplots sharing X).
  - **No Deceptive Y-Axis Truncation** on bar charts (Pitfall P4: bar baselines start at 0; line plots may zoom with explicit scale notice).
  - **No Rainbow / `jet` Colormaps** (Pitfall P14: perceptually misleading → use `viridis`, `cividis`, or diverging `RdBu_r`).
  - **One Figure, One Core Conclusion** (Pitfall P12: if a figure argues 3 unrelated points, split it).

### Step 3: Five Hard Publication Rules (Enforced by `scripts/figure_style_kit.py`)
1. **Final Physical Dimensions (Zero Rescaling)**: Set `figsize` directly to exact venue column width so fonts never shrink or bloat inside LaTeX:
   - IEEE / ACM / CVPR / AAAI / KDD / USENIX 2-column: **Single column = 3.3–3.5 in**, **Double column = 6.9–7.1 in**.
   - NeurIPS / ICLR / ICML / JMLR 1-column: **Full width = 5.5–6.0 in**, **Half width = 2.65–2.9 in**.
   - *Nature* family: **Single column = 89 mm (3.50 in)**, **Double column = 183 mm (7.20 in)**.
   - Chinese T1 journals (`计算机学报`/`软件学报`双栏): **单栏 ≈ 7.8 cm (3.07 in)**, **通栏 ≈ 16.5 cm (6.50 in)**.
2. **Vector-First Export**: Always save data plots as **PDF** (for LaTeX) and **SVG** (editable vector) + **300–600 DPI PNG** (for visual QA & Word). **Never use JPEG** for charts or line art!
3. **Colorblind-Safe + Grayscale Survivable**: Default to **Okabe-Ito** palette paired with redundant encoding (distinct line styles `- / -- / : / -.`, distinct markers `o / s / ^ / D`, or hatch patterns) so every figure remains distinguishable when printed in black & white.
4. **Legible Typography at Final Size**: Axis labels & legends **7–9 pt** (absolute minimum **6 pt**); remove top/right spines; subtle dashed gridlines (`alpha=0.25`); unified aligned panel labels `(a)`, `(b)`, `(c)` using figure-level coordinates.
5. **CJK + English Mixed Font Hygiene (Tier ZH)**: Configure `Noto Sans CJK SC` / `SimSun` + `Times New Roman` with `axes.unicode_minus = False` so Chinese labels and minus signs NEVER render as missing-glyph squares (`□`).

### Step 4: Mandatory Visual Self-Inspection Loop (Never Ship Unseen Figures)
After running `figures/plot_*.py`:
1. Run deterministic layout audit via `figure_style_kit.py` (catches font fallback warnings, clipped text bounding boxes, overlapping tick labels, and generates a grayscale preview `*_gray.png`).
2. **Inspect the rendered PNG visually** (using multimodal `read_file` on the PNG!) to check:
   - Does the legend overlap data points or curves?
   - Are panel labels `(a)/(b)` perfectly aligned?
   - Is every number readable at 100% zoom, and does every plotted value match `experiments/results/`?
   - Does the grayscale version remain unambiguous?
3. Fix any defect in the Python script, re-render, and re-inspect until clean.

### Step 5: Self-Contained Caption Formula
Every figure/table caption must pass the **30-Second Skim Test**:
`[Bold Takeaway Title]. [What is plotted / exact metric & dataset & error-bar definition (mean ± SD over n=5 seeds)]. [Key quantitative comparison highlighting why our method wins].`
For Chinese Tier ZH journals, provide matched bilingual captions (中文图题 + English Fig. caption).

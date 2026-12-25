# Experiments, Statistical Rigor & Publication Figures

> Experimental design, benchmark dataset discovery & leakage auditing, crash-safe multi-seed experiment execution, statistical testing, and publication-grade CS figure workflows.

---

## Part A: Stage 3 — Datasets, Experiment Execution & Statistical Rigor

### 0. Full-Lifecycle Dataset Engineering (`scripts/datasets.py`)
Never train or benchmark on an unaudited dataset. Execute the 5-step dataset engineering pipeline first:

```bash
# 1. Discover 60+ canonical CS benchmarks + live HuggingFace search + generate mirror-ready downloader
python scripts/datasets.py --catalog --subfield AI
python scripts/datasets.py --search "prompt injection"
python scripts/datasets.py --download-script data/download.py --dataset-id TIGER-Lab/MMLU-Pro

# 2. Deep forensics on tabular/text splits OR unstructured media/code folders (train/<class>/*)
python scripts/datasets.py --audit ./data --label-col label --text-col text --id-col user_id --time-col date \
  --card-out experiments/dataset_card.md --croissant-out experiments/croissant.json

# 3. Non-destructive leakage removal & dedup (preserves canonical test split by default!)
python scripts/datasets.py --clean --train data/train.csv --test data/test.csv --text-col text --out-dir data/cleaned

# 4. Leakage-proof scientific splitting (dedup-first stratified / group / temporal + auto zero-leak verification)
python scripts/datasets.py --split data/raw.csv --strategy group --id-col patient_id --out-dir data/splits

# 5. For L7 Benchmark / Self-Annotated Datasets: exact Inter-Annotator Agreement (Cohen's k / Fleiss' k / Krippendorff's alpha)
python scripts/datasets.py --iaa data/annotations.csv --ordinal

# 6. Snapshot exact OS/CPU/GPU/CUDA/Python/Git environment for §Evaluation setup
python scripts/experiments.py --env-check --project .
```

- **Fast & Reliable Downloads (Global + Domestic Mirrors)**:
  - HuggingFace slow/blocked: use `--download-script` (auto-injects `HF_ENDPOINT=https://hf-mirror.com` + `huggingface-cli download --resume-download` + SHA-256 manifest!), or use **ModelScope** (`modelscope download --dataset ...`) / `aria2c -x 8 -c` for Zenodo archives.
  - Keep raw data immutable (`data/raw/`); write cleaned/split outputs to `data/cleaned/` or `data/splits/` with `cleaning_manifest.json`.
- **10 Fatal Dataset Traps Actively Blocked by `datasets.py`**:
  1. **Exact & Normalized Train/Test Leakage** (`[DATA-LEAKAGE-EXACT]` / `[DATA-LEAKAGE-NORMALIZED]`): Blocked on both tabular rows and text fields.
  2. **k-gram Substring Contamination** (`[NGRAM-CONTAMINATION]`): Detects test prompts embedded inside longer training documents (LLM decontamination!).
  3. **Unstructured Media / Code Folder Duplication** (`[MEDIA-LEAKAGE-EXACT]`): Binary SHA-256 hash scan across `train/<cls>/*` and `test/<cls>/*` catches renamed duplicate images/audio/code files + corrupted 0-byte or bad PNG/JPEG headers (`[INVALID-IMAGE-HEADER]`).
  4. **Group / Patient / Subject / Repo Leakage** (`[ID-LEAKAGE]`): Always split clinical data by `patient_id`, wearables/HCI by `subject` (LOSO), vulnerability datasets by `repo`, driving scenes by `sequence` via `--split --strategy group`.
  5. **Temporal Future-Leakage** (`[TEMPORAL-LEAKAGE]`): Enforce chronological splits (`--split --strategy temporal --time-col ...`) so `max(train.time) <= min(test.time)`.
  6. **Contradictory Label Noise** (`[LABEL-CONFLICT]`): Flags identical features assigned conflicting labels (notorious in web-scraped / CVE datasets).
  7. **Direct Feature-to-Target Leakage** (`[TARGET-LEAKAGE-SUSPECT]`): Flags numeric features with $|r| \ge 0.98$ or categorical 1-to-1 proxies of the target label before fake 99.9% SOTA happens.
  8. **Train-vs-Test Covariate & Label Shift** (`[LABEL-SHIFT]` / `[LENGTH-SHIFT]`): Flags major prior shifts ($\ge 25$ pp) or text length jumps ($\ge 2.5\times$) and extreme numeric outliers (`>5 SD`) or mojibake (`[ENCODING-MOJIBAKE]`).
  9. **Preprocessing & Class-Imbalance Traps**: Fit scalers/tokenizers/PCA strictly on `train` only; when `[CLASS-IMBALANCE]` ($\ge 5:1$) fires, report Macro-F1 / AUROC / AUPRC / FPR@99%TPR instead of raw Accuracy.
  10. **L7 Benchmark Release Hygiene (NeurIPS D&B / ACL / CHI)**: Report IAA via `--iaa` (target $\kappa / \alpha \ge 0.60$, ideally $\ge 0.75$), scrub `[PII-DETECTED]`, document license & canary strings (never leak evaluation answers in public HTML!), and export both **`dataset_card.md`** (Datasheet) and **`croissant.json`** (MLCommons Croissant 1.0 JSON-LD). Note: `audit.py --stage S3` automatically blocks if `dataset_card.md` has unresolved `BLOCKED` leakage!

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
- **Structured Machine-Readable Logs**: Save every official run output as JSON/CSV under `experiments/results/` with `run_id`, `seed`, `dataset`, `method`, `config_hash`, `git_commit`, and raw metrics so `scripts/_checks/claims.py` can cross-check every paper number deterministically.

### 3. Bottom-Up 4-Layer Experiment Integrity Audit (GATE 2)
Before writing a single claim in the paper, audit raw code and logs against the **4 Classic AI/Auto-Research Fraud Failure Modes**:
1. **Fake / Circular Ground Truth**: Does evaluation compare against genuine independent labels/oracles, or synthetically leaked model outputs?
2. **Metric Normalization Manipulation**: Are metrics standard community definitions (exact-match, F1, BLEU, mIoU, P99 latency, throughput), or self-normalized/clipped in a way that inflates apparent gains?
3. **Phantom / Stale Results**: Does every reported metric map to an actual, reproducible script and log file from the *final* code revision (not an abandoned branch)?
4. **Scope / Cherry-Picking Inflation**: Are pilot results (e.g., 2 tasks or 100 samples) honestly scoped instead of labeled "comprehensive evaluation"?
5. **Data Contamination & Leakage**: Verify strict train/val/test separation, zero test-set hyperparameter tuning, and temporal/benchmark decontamination for LLM/dataset evaluations.

### 4. Reproducible Experiment Runner & Debugging Playbook (OOM / NaN / I/O / Multi-Seed)
Use `scripts/experiments.py --run` (or `--parse-logs` for existing Slurm/PyTorch/C++ logs) to chain straight into `scripts/stats.py` and `audit.py --stage S3`:

```bash
# Preview commands first (--dry-run), then fast 1-seed pilot (--smoke), then crash-safe full matrix (--resume)
python scripts/experiments.py --run --project . --dataset mydata --seeds 42,43,44 \
  --grid "method=baseline,ours;lr=1e-4" --primary-metric acc \
  --cmd "python train.py --method {method} --dataset {dataset} --seed {seed} --lr {lr}" --resume

# Pipe generated stats_input.csv straight into publication LaTeX/Markdown tables with statistical significance
python scripts/stats.py --input experiments/results/stats_input.csv --metrics acc,latency_ms --lower-better latency_ms \
  --ours ours_lr1e-4 --delta --tex-out paper/tables/main.tex --md-out experiments/results/main_table.md

# Run GATE 2 Stage 3 Experiment Integrity Check
python scripts/audit.py --project . --stage S3
```

- **6 Real-World Experiment Debugging Recipes**:
  1. **CUDA OOM (`[OOM-FAILURE]`)**: Halve micro-batch + double `grad_accum_steps` (preserves effective batch size!), switch FP32 → `bf16` AMP, enable gradient checkpointing, drop dead tensor refs (`loss.item()` not `loss` inside logging lists!), check `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`.
  2. **NaN / Inf Loss Explosion (`[NAN-DIVERGENCE]`)**: Inspect raw data for `[NAN-INF-VALUES]` first; add linear LR warmup (5–10% steps) + gradient norm clipping (`max_norm=1.0`); cast LayerNorm/Softmax/CrossEntropy/log-exp denominators to FP32 (`+ 1e-8`); lower LR by 3× and re-test `--smoke`.
  3. **Slow GPU Utilization / DataLoader I/O Bottleneck**: Pre-tokenize/cache to Arrow/LMDB/WebDataset on local NVMe (never read 100k tiny files over NFS!), tune `num_workers=4..8`, `pin_memory=True`, `persistent_workers=True`, and profile 10 steps before launching a 48h run.
  4. **Suspicious Zero-Variance Multi-Seed Bug (`[ZERO-VARIANCE-SEEDS]`)**: If `std == 0.0` across 3+ seeds, check whether your script forgot to pass `--seed` into `random`, `numpy`, `torch.manual_seed`, DataLoader worker init, or evaluation sampling!
  5. **Long-Job Crash / SSH Disconnect Protection**: Always launch inside `tmux`/`screen` or Slurm, save checkpoints periodically, and use `--resume` so already-`OK` runs are never recomputed.
  6. **Compute & API Cost Control**: Run the **48-hour kill test / `--smoke`** on 10% data or 1 seed before scaling; log GPU-hours, peak VRAM, and API token spend explicitly for §Evaluation cost tables.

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

### Step 3: Five Hard Publication Rules (Enforced by `scripts/figures.py`)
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
1. Run deterministic layout audit via `figures.py` (catches font fallback warnings, clipped text bounding boxes, overlapping tick labels, and generates a grayscale preview `*_gray.png`).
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

---

## 4. Agentic Tree-Search & Two-Loop Experiment Ledger (`experiments/results.tsv`)

Combine tree-structured exploration with two-loop discipline so failed branches never pollute the codebase:
- **Inner Loop (Tree-Search Trials)**: Branch from a known `parent_run_id` → formulate 1 falsifiable hypothesis → apply 1 isolated code/config change → evaluate on the locked benchmark & budget → append 1 row to `experiments/results.tsv` (`run_id`, `parent_run_id`, `timestamp`, `hypothesis`, `change_summary`, `primary_metric`, `baseline_delta`, `seed_n`, `decision` = `KEEP | REVERT | PRUNE | ABLATION`, `notes`). Revert/prune dead branches immediately without wasting compute.
- **Outer Loop (Cross-Run Reflection & Pivot)**: Every 3–5 inner runs, compare sibling branches in the tree, diagnose *why* gains appeared or stalled, expand the highest-leverage branch with ablations, and run `scripts/stats.py --delta --md-out` (multi-seed CI + paired Wilcoxon/permutation + Holm–Bonferroni multiple-comparison adjustment) before writing tables.

---

## 5. Five-Role Academic Illustration Pipeline & Editable Architecture Diagrams

For **Class 1 Architecture / Pipeline Overview** figures and multi-panel plots, run a structured 5-role visual loop:
1. **Retriever**: Reference 1–2 top-venue figures from the same subfield to anchor visual density and conventions.
2. **Planner**: Draft a text-first spatial blueprint (boxes, left-to-right or top-to-bottom dataflow, explicit tensor/message shapes like `[B, H, L, d]`).
3. **Stylist**: Lock max 3–4 semantic colors (Okabe-Ito palette), consistent stroke widths, and legible typography (7–9 pt at final column width).
4. **Visualizer**: Prefer editable **Draw.io (`.drawio` XML)**, clean **SVG**, or **TikZ** for architecture diagrams (and `scripts/figures.py` for quantitative plots), exporting final vector **PDF** + 300–600 DPI PNG.
5. **Critic (Visual + Binary QA)**: Inspect the rendered PNG visually AND pass `scripts/_checks/submission.py`'s zero-dependency binary PNG `IHDR`/`pHYs` & PDF `/MediaBox` geometry linter before embedding into LaTeX.

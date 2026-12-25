<div align="center">

<h1>CS Research Skill</h1>

<p>
  <strong>Full-Lifecycle, Evidence-Locked Computer Science Research &amp; Paper Publishing Skill</strong><br />
  <sub>10 CS Subfields · 274 Curated Venues (Verified 2026-12) · Zero-Dependency Python Verification</sub>
</p>

<p>
  <a href="https://github.com/Eapp1e/cs-research-skill/actions/workflows/ci.yml"><img src="https://github.com/Eapp1e/cs-research-skill/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-2ea44f?style=flat" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/Python-3.8%2B%20Zero--Dep-3776ab?style=flat&logo=python&logoColor=white" alt="Python 3.8+ Zero Dependencies" />
  <img src="https://img.shields.io/badge/CS%20Venues-274%20(2026--12)-6f42c1?style=flat" alt="274 CS Venues (2026-12)" />
</p>

<p>
  <a href="./README.md">简体中文</a> · <strong>English</strong>
</p>

<p>
  <a href="#key-features">Key Features</a> ·
  <a href="#pipeline">Pipeline</a> ·
  <a href="#installation">Installation</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#structure">Structure</a>
</p>

</div>

---

**`cs-research-skill`** is an open Agent Skill orchestrator built for rigorous Computer Science research. It spans **all 10 CS subfields**, **274 curated conferences and journals (verified 2026-12: CCF 7th Ed., ICORE 2026, CAS 2025/2026 & CCF Chinese T1–T3)**, and **9 zero-dependency Python 3 engineering scripts** covering live literature surveys, venue cascades, full dataset forensics/splitting/IAA/Croissant, crash-safe multi-seed sweeps, statistical testing, vector figures, de-AI prose polishing, pre-submission integrity gates, and rebuttals.

> [!TIP]
> **Plan-First · Execution-First · Quantitative Evaluation**: Runs every research task through a disciplined **Detailed Plan → Direct Execution → Scorecard Evaluation** loop without lecturing or false-positive refusals, backed by deterministic Python verification scripts.

---

## Key Features

- **Broad & Deep Live Paper Survey**: Queries **OpenAlex, arXiv, and Crossref** with **2-hop citation snowballing**, automatically tags prestige against the 274-venue CS database, performs title-weighted MECE paradigm clustering, and outputs a full report, clean BibTeX, structured JSON corpus, and L1/L2-verified evidence ledger.
- **Full-Tier Venue Advisor, Complete Submission Lifecycles & Cascades**: Covers Tiers `0`, `ZH` (Chinese CCF T1–T3), `C`, `B`, `A`, and `S` (*Nature*/*Science* CS), generating **end-to-end submission timelines across 9 real-world CS archetypes** (exact countdowns, portal rules, arXiv anonymity policies, deliverables & zero-desk-reject checklists) plus rejection cascades.
- **Full-Lifecycle Dataset Engineering & Crash-Safe Experiment Runner**: 60+ curated CS benchmarks + live HuggingFace search + mirror download scripts; tabular & unstructured media/code forensics (n-gram contamination, label conflicts, target-leakage correlation, covariate shift, binary SHA-256 overlap); non-destructive cleaner, leakage-proof stratified/group/temporal splitter, Cohen/Fleiss/Krippendorff IAA, and MLCommons Croissant 1.0 JSON-LD export—piping seamlessly into crash-safe multi-seed sweeps and `stats.py`.
- **Deterministic Verification Over Prompt-Only Checks**: Pure Python 3 stdlib scripts enforce multi-seed statistical significance, vector figure layout QA, 6-layer EN/ZH de-AI & anti-defensive prose checks, 3-layer BibTeX auditing, code-formula-hyperparameter sync, and double-blind scrubbing.
- **Lightweight & Drop-In Ready**: The repository root is a standard `SKILL.md` package—zero install scripts, ready to drop into any Agent Skills-compatible client via a single `git clone`.

---

## Pipeline

```mermaid
flowchart LR
    S0["S0 Intake & Venues<br/>venues / workspace"] --> S1["S1 Research Contract<br/>GATE 1"]
    S1 --> S2["S2 Broad+Deep Survey<br/>survey (2-Hop)"]
    S2 --> S3["S3 Experiments & Stats<br/>stats · GATE 2"]
    S3 --> S4["S4 Vector Figures<br/>figures QA"]
    S4 --> S5["S5 Drafting & De-AI<br/>GATE 3"]
    S5 --> S6["S6 Multi-Gate Audit<br/>audit · GATE 4"]
    S6 --> S7["S7 Submit & Rebuttal<br/>rebuttal · GATE 5"]
    S7 --> S8["S8 Camera-Ready<br/>Artifact & Slides"]
```

| CLI Tool | Capabilities | Stage |
| :--- | :--- | :---: |
| [`scripts/survey.py`](./scripts/survey.py) | Parallel OpenAlex / arXiv / Crossref harvest + 2-hop snowballing + retraction gate + CCF & MECE | `S2` / Standalone |
| [`scripts/venues.py`](./scripts/venues.py) | 274-venue search, `--recommend` ladder, `--cascade` & `--timeline` full lifecycle/desk-reject planner (9 archetypes) | `S0` / `S7` |
| [`scripts/workspace.py`](./scripts/workspace.py) | Subfield workspace init (`submission_timeline.md`, tree-search `results.tsv`, plan/eval) + `--disseminate` pack | `S0` / `S8` |
| [`scripts/datasets.py`](./scripts/datasets.py) | 60+ benchmarks/downloaders, tabular+media leakage forensics, cleaner, stratified/group/temporal splitter, IAA & Croissant 1.0 | `S3` |
| [`scripts/experiments.py`](./scripts/experiments.py) | Hardware/GPU/Git env snapshot, crash-safe multi-seed/grid sweeps (OOM/NaN/zero-var checks) & log-to-CSV parser | `S3` |
| [`scripts/stats.py`](./scripts/stats.py) | Multi-seed CI, paired perm/Wilcoxon + Holm–Bonferroni, Cliff's d, delta row & LaTeX/MD export | `S3` |
| [`scripts/figures.py`](./scripts/figures.py) | Publication column-width presets, colorblind-safe palette, 8 CS plot recipes & layout QA (optional `matplotlib`) | `S4` |
| [`scripts/audit.py`](./scripts/audit.py) | Unified gate (`S1–S8/ALL`): style calibration, retraction/unit/table/figure/LaTeX `.log` & page-limit/blind checks | `S1`–`S8` |
| [`scripts/rebuttal.py`](./scripts/rebuttal.py) | $P(Z\|X,Y)$ mindset diagnosis, 15 CS concern archetypes, AC executive brief & vague-promise/budget audit | `S7` |

<details>
<summary><strong>Covered 10 CS Subfields & 6 Venue Prestige Tiers (click to expand)</strong></summary>

- **10 Subfields (CCF 7th Ed.)**: `SYS` (Arch/OS/Distributed/Storage) · `NET` (Networks) · `SEC` (Security & Privacy) · `SEPL` (SE & PL) · `DBDM` (DB/Data Mining/IR) · `THEORY` (Algorithms & Logic) · `GM` (Graphics/VIS/Multimedia) · `AI` (AI/ML/CV/NLP/Robotics) · `HCI` (HCI/UbiComp) · `CROSS` (AI4Science/Quantum/Interdisciplinary)
- **6 Prestige Tiers (274 Venues, verified 2026-12)**: `Tier 0` (arXiv / Workshops / Findings) → `Tier ZH` (Chinese CCF 2025 T1–T3) → `Tier C` (CCF-C / SCI Q3–Q4 / EI) → `Tier B` (CCF-B / CORE A / CAS Q1–Q2) → `Tier A` (CCF-A / CORE A*) → `Tier S` (*Nature*/*Science* CS & flagship CCF-A)

</details>

---

## Installation

The repository root is a standard Agent Skill. Clone it directly into your client's `skills` directory:

```bash
git clone https://github.com/Eapp1e/cs-research-skill.git <your-skills-dir>/cs-research-skill
```

---

## Quick Start

### Natural-Language Prompts

```text
# 1. Run a broad & deep literature survey with detailed report and publishable gaps
Use cs-research-skill to conduct a broad and deep literature survey on "prompt injection defense for LLM agents", including 2-hop citation snowballing, MECE taxonomy, BibTeX, and actionable paper angles.

# 2. Launch an end-to-end CS paper project
Use cs-research-skill to start a new SYS paper targeting CCF-A (OSDI/SOSP) with a CCF-B backup cascade.

# 3. Direct single-stage execution ([direct-mode] skips intake)
[direct-mode] Run full code-formula-log alignment, 3-layer BibTeX verification, de-AI checks, and double-blind scrubbing on ./paper and ./code.
```

### Standalone CLI

```bash
# Broad & deep live paper survey (2-hop snowballing + automatic CCF tier tagging)
python scripts/survey.py \
  --topic "prompt injection defense for LLM agents" \
  --queries "indirect prompt injection guardrail" \
  --subfield SEC --snowball --lang en --out-dir ./literature

# Generate complete real-world submission lifecycle, countdown & zero-desk-reject checklist
python scripts/venues.py --venue NeurIPS --timeline --deadline 2026-05-15 --lang en
python scripts/venues.py --venue TPAMI --timeline --lang en

# Personalized venue recommendation & rejection cascade
python scripts/venues.py --recommend --subfield SEC --strength medium
python scripts/venues.py --subfield AI --tier A --cascade

# Dataset lifecycle: benchmark discovery, deep leakage forensics (+Croissant 1.0), splitting & IAA
python scripts/datasets.py --catalog --subfield AI
python scripts/datasets.py --audit ./data --label-col label --text-col text --card-out experiments/dataset_card.md --croissant-out experiments/croissant.json
python scripts/datasets.py --split ./data/raw.csv --strategy group --id-col patient_id --out-dir ./data/splits
python scripts/datasets.py --iaa ./data/annotations.csv

# Crash-safe multi-seed sweeps piping straight into stats.py
python scripts/experiments.py --run --project ./my-paper --dataset mydata --seeds 42,43,44 \
  --grid "method=base,ours" --cmd "python train.py --method {method} --seed {seed}" --resume

# Initialize paper workspace (auto-generates submission_timeline.md) & run unified audit gate
python scripts/workspace.py --dir ./my-paper --title "My CS Paper" --subfield SYS --tier A --venue OSDI --deadline 2026-12-10
python scripts/audit.py --project ./my-paper --anonymity
```

---

## Structure

```text
cs-research-skill/
├── SKILL.md           # Agent Skill entry point & 8-stage routing core
├── data/              # 274-venue CS prestige database (cs_venues_db.json, verified 2026-12)
├── references/        # 5 on-demand playbooks (venues, survey/ideation, experiments, writing/de-AI, audit/rebuttal)
├── scripts/           # 9 zero-dep Python 3 CLI tools + _checks/ internal modules
└── tests/             # 54-test regression suite (incl. 6 cross-subfield E2E simulations)
```

<details>
<summary><strong>Local Development & Testing</strong></summary>

```bash
# Validate the 274-venue database (0 errors / 0 warnings, verified 2026-12)
python scripts/venues.py --validate-db

# Run all 54 unit & cross-subfield E2E tests (zero third-party dependencies)
python -m unittest discover -s tests -v
```

</details>

---

<div align="center">
  <sub>Released under the <a href="./LICENSE">MIT License</a> · Built for rigorous Computer Science research.</sub>
</div>

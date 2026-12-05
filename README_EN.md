<div align="center">

<h1>CS Research Skill</h1>

<p>
  <strong>Full-Lifecycle, Evidence-Locked Computer Science Research &amp; Paper Publishing Skill</strong><br />
  <sub>10 CS Subfields · 272 Curated Venues (Tier 0 → Tier S) · Zero-Dependency Python Verification</sub>
</p>

<p>
  <a href="https://github.com/Eapp1e/cs-research-skill/actions/workflows/ci.yml"><img src="https://github.com/Eapp1e/cs-research-skill/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-2ea44f?style=flat" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/Python-3.8%2B%20Zero--Dep-3776ab?style=flat&logo=python&logoColor=white" alt="Python 3.8+ Zero Dependencies" />
  <img src="https://img.shields.io/badge/CS%20Venues-272%20(Tier%200%20%E2%86%92%20S)-6f42c1?style=flat" alt="272 CS Venues" />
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

**`cs-research-skill`** is an open Agent Skill orchestrator built for rigorous Computer Science research. It spans **all 10 CS subfields**, **272 curated conferences and journals (arXiv → Chinese CCF T1–T3 → CCF-C/B/A → Nature/Science CS)**, and **7 zero-dependency Python 3 engineering scripts** covering live literature surveys, venue cascades, statistical testing, vector figures, de-AI prose polishing, pre-submission integrity gates, and rebuttals.

> [!IMPORTANT]
> **Zero-Fabrication & Evidence-Locked Rule**: AI acts strictly as a rigorous research co-pilot and adversarial auditor—never a fabricator. Every paper, number, equation, figure, and citation must trace back to live API records or verified local artifacts; anything missing stays explicitly marked `[TODO]`.

---

## Key Features

- **Broad & Deep Live Paper Survey**: Queries **OpenAlex, arXiv, and Crossref** with **2-hop citation snowballing**, automatically tags prestige against the 272-venue CS database, performs title-weighted MECE paradigm clustering, and outputs a full report, clean BibTeX, structured JSON corpus, and L1/L2-verified evidence ledger.
- **Full-Tier Venue Advisor & Cascades**: Covers Tier `0`, `ZH` (Chinese CCF T1–T3), `C`, `B`, `A`, and `S` (*Nature*/*Science* CS & flagship CCF-A), recommending reach/target/backup ladders and rejection cascades tailored to subfield, evidence strength, and turnaround budget.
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
| [`scripts/survey.py`](./scripts/survey.py) | OpenAlex / arXiv / Crossref harvest + 2-hop snowballing + CCF tagging + MECE clustering + 4 artifacts | `S2` / Standalone |
| [`scripts/venues.py`](./scripts/venues.py) | 272-venue search, personalized ladder (`--recommend`), rejection cascades (`--cascade`) & DB validation | `S0` / `S7` |
| [`scripts/workspace.py`](./scripts/workspace.py) | Subfield-adaptive persistent paper workspace & LaTeX section scaffolding across all 10 CS subfields | `S0` |
| [`scripts/stats.py`](./scripts/stats.py) | Multi-seed mean/std, bootstrap CI, paired Wilcoxon/permutation test, Cliff's d & LaTeX table export | `S3` |
| [`scripts/figures.py`](./scripts/figures.py) | Publication column-width presets, colorblind-safe palette, 8 CS plot recipes & layout QA (optional `matplotlib`) | `S4` |
| [`scripts/audit.py`](./scripts/audit.py) | Unified gate runner: prose/de-AI, 3-layer BibTeX, claim-log-hyperparam sync, formula-code & anonymity audit | `S1`–`S8` |
| [`scripts/rebuttal.py`](./scripts/rebuttal.py) | Conditional-persuasion $P(Z\|X,Y)$ reviewer mindset diagnosis, shared concerns & draft budget/tone audit | `S7` |

<details>
<summary><strong>Covered 10 CS Subfields & 6 Venue Prestige Tiers (click to expand)</strong></summary>

- **10 Subfields (CCF 7th Ed.)**: `SYS` (Arch/OS/Distributed/Storage) · `NET` (Networks) · `SEC` (Security & Privacy) · `SEPL` (SE & PL) · `DBDM` (DB/Data Mining/IR) · `THEORY` (Algorithms & Logic) · `GM` (Graphics/VIS/Multimedia) · `AI` (AI/ML/CV/NLP/Robotics) · `HCI` (HCI/UbiComp) · `CROSS` (AI4Science/Quantum/Interdisciplinary)
- **6 Prestige Tiers (272 Venues)**: `Tier 0` (arXiv / Workshops / Findings) → `Tier ZH` (Chinese CCF T1–T3) → `Tier C` (CCF-C / SCI Q3–Q4 / EI) → `Tier B` (CCF-B / CORE A / CAS Q1–Q2) → `Tier A` (CCF-A / CORE A*) → `Tier S` (*Nature*/*Science* CS & flagship CCF-A)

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

# Personalized venue recommendation & rejection cascade
python scripts/venues.py --recommend --subfield SEC --strength medium
python scripts/venues.py --subfield AI --tier A --cascade

# Initialize paper workspace & run unified pre-submission audit gate
python scripts/workspace.py --dir ./my-paper --title "My CS Paper" --subfield SYS --tier A
python scripts/audit.py --project ./my-paper --anonymity
```

---

## Structure

```text
cs-research-skill/
├── SKILL.md           # Agent Skill entry point & 8-stage routing core
├── data/              # 272-venue CS prestige database (cs_venues_db.json)
├── references/        # 5 on-demand playbooks (venues, survey/ideation, experiments, writing/de-AI, audit/rebuttal)
├── scripts/           # 7 zero-dep Python 3 CLI tools + _checks/ internal modules
└── tests/             # 23-test regression suite (incl. 6 cross-subfield E2E simulations)
```

<details>
<summary><strong>Local Development & Testing</strong></summary>

```bash
# Validate the 272-venue database (0 errors / 0 warnings)
python scripts/venues.py --validate-db

# Run all 23 unit & cross-subfield E2E tests (zero third-party dependencies)
python -m unittest discover -s tests -v
```

</details>

---

<div align="center">
  <sub>Released under the <a href="./LICENSE">MIT License</a> · Built for rigorous Computer Science research.</sub>
</div>

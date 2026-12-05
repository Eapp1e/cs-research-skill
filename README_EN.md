# CS Research Skill (`cs-research-skill`)

<p align="center">
  <strong>Full-Lifecycle, Evidence-Locked Computer Science Research &amp; Paper Publishing Agent Skill</strong>
</p>

<p align="center">
  <a href="https://github.com/Eapp1e/cs-research-skill/releases"><img src="https://img.shields.io/badge/release-v0.1.0-blue.svg" alt="Release v0.1.0"></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT License"></a>
  <a href="https://github.com/Eapp1e/cs-research-skill/actions"><img src="https://img.shields.io/badge/tests-23%20passed-brightgreen.svg" alt="23 Tests Passed"></a>
  <img src="https://img.shields.io/badge/python-3.8%2B%20(zero%20deps)-yellow.svg" alt="Python 3.8+ Zero Dependencies">
  <img src="https://img.shields.io/badge/CS%20Venues-272%20(Tier%200%20%E2%86%92%20Tier%20S)-purple.svg" alt="272 CS Venues">
</p>

<p align="center">
  <a href="./README.md">简体中文</a> · <strong>English</strong> · <a href="./CHANGELOG.md">Changelog</a>
</p>

---

An open **Agent Skill** compatible with **Google Antigravity**, **Claude Code**, **Codex**, and **Cursor** that orchestrates Computer Science research from initial direction to camera-ready publication across **all 10 CS subfields**, **all 6 venue prestige tiers (272 curated venues: Tier 0 arXiv/Workshops → Tier ZH → CCF-C/B/A → Nature/Science CS)**, and an **8-stage evidence-locked pipeline** powered by **14 zero-dependency Python 3 scripts**.

> **Core Philosophy:** AI acts as a rigorous research co-pilot and adversarial auditor—**never a ghostwriter or fabricator**. Every claim, table cell, equation, figure, and citation must trace to verified artifacts; missing data stays explicitly marked `[TODO]`.

---

## Key Capabilities

1. **Broad & Deep CS Paper Survey Engine ([`deep_paper_survey.py`](./skills/cs-research-skill/scripts/deep_paper_survey.py))**
   - Multi-source live harvesting via **OpenAlex** (seminal cited + recent SOTA + relevance), **arXiv** (scoped by 10 CS subfields' `cs.*` categories), and **Crossref** (published IEEE/ACM/Springer/Elsevier metadata).
   - **2-Hop Citation Snowballing (`--snowball`)**: backward co-cited foundations + forward recent follow-ups.
   - Automatic **272-venue prestige & CCF tagging**, title-weighted **MECE paradigm clustering**, and balanced Top-K Deep Dossiers.
   - Emits 4 synchronized artifacts: `deep_survey_report.md` (EN/ZH), `survey_corpus.json`, `survey_refs.bib`, and L1/L2-verified `evidence_ledger.json`.
2. **272-Venue CS Database & Cascade Advisor ([`venue_advisor.py`](./skills/cs-research-skill/scripts/venue_advisor.py))**
   - Covers Tier `0`, `ZH` (Chinese CCF T1–T3), `C`, `B`, `A` (CCF-A / CORE A*), and `S` (*Nature*/*Science* CS & flagship CCF-A) across all 10 CCF subfields (`SYS`, `NET`, `SEC`, `SEPL`, `DBDM`, `THEORY`, `GM`, `AI`, `HCI`, `CROSS`).
   - Supports personalized recommendation (`--recommend`), rejection cascades (`--cascade`), and conference-to-journal extension planning.
3. **8-Stage Evidence-Locked Publishing Pipeline (`S0 → S8`)**
   - **S0–S1**: Subfield-adaptive workspace init (`init_paper_workspace.py`), 5-dim idea scoring & Research Contract gate (`idea_and_contract_auditor.py`).
   - **S2**: Broad & deep survey (`deep_paper_survey.py`), evidence ledger coverage & recency audit (`lit_evidence_auditor.py`).
   - **S3–S4**: Multi-seed bootstrap/Wilcoxon/permutation stats & LaTeX tables (`exp_stats_and_table_builder.py`), publication-grade vector figures + automated visual QA (`figure_style_kit.py`).
   - **S5–S6**: Press-release anti-defensive drafting, 6-layer EN/ZH de-AI & reverse-outline audit (`draft_quality_checker.py`), formula-vs-code sync (`formula_code_auditor.py`), claim-vs-log/hyperparam sync (`claim_evidence_validator.py`), 3-layer BibTeX verification (`bib_citation_auditor.py`), and unified submission gate (`paper_gate_runner.py`).
   - **S7–S8**: Double-blind scrub & open-source artifact audit (`submission_and_artifact_auditor.py`), conditional-persuasion rebuttal analyzer (`rebuttal_analyzer.py`), and camera-ready release checklist.

---

## Quick Install

```bash
git clone https://github.com/Eapp1e/cs-research-skill.git
cd cs-research-skill
```

**macOS / Linux:**
```bash
chmod +x install.sh
./install.sh antigravity /path/to/workspace   # or: claude | codex | cursor
```

**Windows PowerShell:**
```powershell
.\install.ps1 -Target antigravity -Workspace "D:\YourWorkspace"  # or: claude | codex | cursor
```

---

## Quick Start CLI

```bash
# Run a live Broad & Deep CS Paper Survey with 2-hop snowballing (English report)
python skills/cs-research-skill/scripts/deep_paper_survey.py \
  --topic "prompt injection defense for LLM agents" \
  --queries "indirect prompt injection guardrail" \
  --subfield SEC --snowball --deep-top 10 --lang en --out-dir ./literature

# Query the 272-venue CS database & validate integrity
python skills/cs-research-skill/scripts/venue_advisor.py --validate-db
python skills/cs-research-skill/scripts/venue_advisor.py --recommend --subfield AI --strength strong --tier A

# Run the full 23-test regression suite (incl. 6 cross-subfield E2E simulations)
python -m unittest discover -s tests -v
```

---

## License

Released under the [MIT License](./LICENSE).

# Changelog

All notable changes to **`cs-research-skill`** will be documented in this file.

## [0.1.0] - 2026-12-05

Initial public open-source release of **CS Research Skill (`cs-research-skill`)**.

### Added
- **Broad & Deep CS Paper Survey Engine (`scripts/deep_paper_survey.py` + `references/09-broad-deep-paper-survey.md`)**:
  - Multi-source live academic harvesting via OpenAlex, arXiv (scoped by 10 CS subfields' `cs.*` categories), and Crossref.
  - 2-hop citation snowballing (`--snowball`) for backward co-cited classics and forward recent follow-ups.
  - Automatic 272-venue prestige & CCF tier tagging, NFKC/NFKD normalization, corporate author filtering, title-weighted MECE paradigm clustering, and balanced Top-K Deep Dossiers.
  - Generates 4 synchronized outputs: `deep_survey_report.md` (ZH/EN), `survey_corpus.json`, `survey_refs.bib`, and L1/L2-verified `evidence_ledger.json`.
- **272-Venue CS Prestige Database & Advisor (`resources/cs_venues_db.json` + `scripts/venue_advisor.py`)**:
  - Covers all 10 CCF CS subfields (`SYS`, `NET`, `SEC`, `SEPL`, `DBDM`, `THEORY`, `GM`, `AI`, `HCI`, `CROSS`) across 6 tiers (`Tier 0`, `Tier ZH` Chinese CCF T1–T3, `Tier C`, `Tier B`, `Tier A`, `Tier S`).
  - Supports personalized recommendations (`--recommend`), rejection cascades (`--cascade`), and zero-error database self-validation (`--validate-db`).
- **8-Stage Evidence-Locked Research & Publishing Pipeline (`S0`–`S8`)**:
  - 9 progressive-disclosure reference playbooks (`references/01`–`09`), 4 structured templates, and 14 zero-dependency Python 3 stdlib scripts (`init_paper_workspace.py`, `idea_and_contract_auditor.py`, `lit_evidence_auditor.py`, `exp_stats_and_table_builder.py`, `figure_style_kit.py`, `draft_quality_checker.py`, `bib_citation_auditor.py`, `claim_evidence_validator.py`, `formula_code_auditor.py`, `rebuttal_analyzer.py`, `submission_and_artifact_auditor.py`, `paper_gate_runner.py`).
- **Cross-Platform Agent Skill Packaging & CI**:
  - One-command installers (`install.ps1` / `install.sh`) for Google Antigravity, Claude Code, Codex, and Cursor.
  - 23-test unit/integration regression suite (`tests/test_cs_research_skill.py`) covering all 14 scripts, 6 cross-subfield E2E simulations, and GitHub Actions CI.

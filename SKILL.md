---
name: cs-research-skill
description: >-
  Full-lifecycle Computer Science research and paper publishing Agent Skill
  covering all 10 CS subfields (SYS, NET, SEC, SEPL, DBDM, THEORY, GM, AI, HCI,
  CROSS) and all venue prestige tiers (Tier 0 arXiv/Workshops, Tier ZH Chinese
  CCF T1-T3, Tier C CCF-C/EI/SCI Q3-Q4, Tier B CCF-B/CORE A, Tier A CCF-A/CORE
  A*, Tier S Nature/Science CS & flagship CCF-A). Use for broad+deep literature
  surveys, topic ideation, venue selection/cascades, experiments/stats,
  publication figures, anti-defensive & de-AI paper drafting, code/formula/
  citation auditing, simulated peer review, rebuttals, and camera-ready release.
  Triggers on: 发论文, 计算机论文, 科研全流程, 广度调研, 深度调研, 调研论文,
  文献调研, 文献综述, 综述报告, 研究现状, 选刊选会, CCF, 顶会, 写论文, 论文润色,
  去AI味, 模拟审稿, rebuttal, 回复审稿意见, cs paper, write paper, paper survey,
  deep literature review, research landscape, target venue, paper audit,
  citation audit, peer review.
---

# CS Research Skill

An evidence-locked, human-in-the-loop Computer Science research and publication orchestrator spanning **10 CS subfields**, **272 curated venues (Tier 0 → Tier S)**, and an **8-stage publishing pipeline**.

> **Core Rule:** AI acts as your rigorous co-pilot and adversarial auditor—never a fabricator. Every number, equation, figure, and citation must trace to verified evidence; anything missing stays explicitly marked `[TODO]`.

---

## 1. Routing Core (Execute First)

1. **Escape Hatch (`[direct-mode]`)**: Strip `[direct-mode]` and jump directly to the requested stage.
2. **Broad & Deep Paper Survey Mode (Standalone or S2)**: Given any CS topic/direction (*"调研某方向论文并给详细报告"*, *"广度深度文献调研"*, *"paper survey"*), load [references/survey-and-ideation.md](./references/survey-and-ideation.md) and run `scripts/survey.py --snowball`, then deliver mechanistic deep dossiers, MECE taxonomy, contradictions, and publishable gaps.
3. **Single-Stage Request**: Load **only** the matching reference file and script below.
4. **Full End-to-End Paper**: Confirm 4 anchors once (**CS Subfield & Archetype `L1–L8`**, **Target Tier & Language**, **Existing Assets**, **Hard Constraints**), then initialize a persistent project via `scripts/workspace.py`.

---

## 2. Eight-Stage Evidence-Locked Pipeline

Pause at every **`[GATE]`** for human approval before advancing.

| Stage | Goal | Key Deliverables | Reference (Load On Demand) | CLI Script |
| :--- | :--- | :--- | :--- | :--- |
| **S0. Intake & Venues** | Lock CS subfield, archetype & venue cascade | `paper_state.json`, Target + Backup Plan | [venues-and-subfields.md](./references/venues-and-subfields.md) | `workspace.py`, `venues.py` |
| **S1. Ideation** | 5-dim scoring, research tension & kill test | `idea_card.md`, `research_contract.md` **`[GATE 1]`** | [survey-and-ideation.md](./references/survey-and-ideation.md) | `audit.py --stage S1` |
| **S2. Literature Survey** | OpenAlex/arXiv/Crossref + 2-hop snowball, MECE & gaps | `deep_survey_report.md`, `survey_refs.bib`, `evidence_ledger.json` | [survey-and-ideation.md](./references/survey-and-ideation.md) | `survey.py`, `audit.py --stage S2` |
| **S3. Experiments** | Protocol, multi-seed CI/significance & 4-layer integrity | `experiments/protocol.md`, `paper/tables/*.tex` **`[GATE 2]`** | [experiments-and-figures.md](./references/experiments-and-figures.md) | `stats.py` |
| **S4. Story & Figures** | Lock Claim-Evidence Map & vector figures + layout QA | `paper_story.md`, `claim_evidence_map.md`, `figures/*.pdf` | [experiments-and-figures.md](./references/experiments-and-figures.md) | `figures.py` |
| **S5. Drafting & De-AI** | Anti-defensive press-release prose + 6-layer EN/ZH de-AI | `paper/main.tex`, `paper/sections/*.tex` **`[GATE 3]`** | [writing-and-deai.md](./references/writing-and-deai.md) | `scripts/_checks/draft.py` |
| **S6. Audit & Review** | 7-mode gate, code-formula-log sync, 3-layer BibTeX, 5-seat panel | `reviews/audit_bundle.md`, `reviews/panel_review.md` **`[GATE 4]`** | [audit-and-rebuttal.md](./references/audit-and-rebuttal.md) | `audit.py --stage S6` |
| **S7. Submit & Rebuttal** | Double-blind scrub, $P(Z\|X,Y)$ rebuttal or rejection cascade | `submission/`, `rebuttal/rebuttal_matrix.md` **`[GATE 5]`** | [audit-and-rebuttal.md](./references/audit-and-rebuttal.md) | `rebuttal.py`, `audit.py --stage S7B`, `venues.py --cascade` |
| **S8. Camera-Ready** | De-anonymize, artifact/secret check, slides & poster | `camera_ready/`, `artifact_checklist.md` | [audit-and-rebuttal.md](./references/audit-and-rebuttal.md) | `audit.py --stage S8` |

---

## 3. CS Subfields & Venue Tiers

- **10 Subfields (CCF 7th Ed.)**: `SYS` (Arch/OS/Distributed/Storage) · `NET` (Networks) · `SEC` (Security/Privacy) · `SEPL` (SE/PL) · `DBDM` (DB/DM/IR) · `THEORY` (Algorithms/Logic) · `GM` (Graphics/VIS/Multimedia) · `AI` (AI/ML/CV/NLP/Robotics) · `HCI` (HCI/UbiComp) · `CROSS` (AI4Science/Quantum/Interdisciplinary).
- **6 Tiers (`data/cs_venues_db.json`, 272 venues)**: `Tier 0` (arXiv/Workshops/Findings) → `Tier ZH` (中文 CCF T1–T3) → `Tier C` (CCF-C/SCI Q3–Q4/EI) → `Tier B` (CCF-B/CORE A/CAS Q1–Q2) → `Tier A` (CCF-A/CORE A*) → `Tier S` (*Nature*/*Science* CS & flagship CCF-A).
- Query anytime: `python scripts/venues.py --recommend --subfield AI --strength medium` (always verify current-year official CFP & CCF PDF before submission).

---

## 4. Non-Negotiable Integrity Invariants

1. **Zero Fabrication**: Never invent metrics, baselines, ablations, p-values, proofs, or citations; keep gaps as `[TODO]`.
2. **Claim-Evidence Lock**: Every headline claim maps 1-to-1 in `claim_evidence_map.md` to verified logs, code, proofs, or papers.
3. **3-Layer Citation Verification**: Every `\cite{}` passes (L1) Existence, (L2) Published Metadata Upgrade (no stale arXiv when accepted), and (L3) Claim Faithfulness.
4. **Code–Formula–Number Sync**: Equations match code (`sum` vs `mean`, `detach`), hyperparameters match configs, tables match raw logs.
5. **Anti-Defensive + 6-Layer De-AI**: Lead with verified strengths; strip LLM clichés while preserving technical qualifiers and numbers.
6. **Fresh-Context 5-Seat Review**: Stop iterating only when `overall_score >= tier_threshold` AND `blocking_defects == 0`.
7. **Double-Blind & Ethics**: Scrub author/repo/PDF metadata for blind venues; follow venue AI-disclosure rules honestly.

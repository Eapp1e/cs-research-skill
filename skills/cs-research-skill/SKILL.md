---
name: cs-research-skill
description: >-
  End-to-end Computer Science academic research and paper publishing orchestrator
  covering all 10 CS subfields (Systems/Arch, Networks, Security/Privacy, SE/PL,
  Databases/Data Mining, Theory, Graphics/Multimedia, AI/ML/CV/NLP/Robotics, HCI,
  Interdisciplinary) and all venue prestige tiers from entry-level to ultra-top
  (Tier 0 arXiv/Workshops, Tier ZH Chinese CCF T1-T3, Tier C CCF-C/EI/SCI Q3-Q4,
  Tier B CCF-B/CORE A/CAS Q1-Q2, Tier A CCF-A/CORE A*, Tier S Nature/Science CS &
  flagship CCF-A). Use when the user wants to select a CS topic/idea, survey
  literature, choose target CS conferences or journals, design experiments and
  ablations, plan or plot publication figures, draft or polish LaTeX/Markdown/Chinese
  CS papers, de-AI and remove defensive writing, audit code/formulas/numbers/citations,
  run simulated peer review, write rebuttals, handle rejection cascades, or prepare
  camera-ready and code releases. Triggers on: 发论文, 计算机论文, 科研全流程,
  广度调研, 深度调研, 调研论文, 文献调研, 文献综述, 综述报告, 研究现状, 选刊选会,
  CCF, 顶会, 写论文, 论文润色, 去AI味, 模拟审稿, rebuttal, 回复审稿意见,
  cs paper, write paper, paper survey, deep literature review, research landscape,
  target venue, paper audit, citation audit, peer review.
---

# CS Research Skill — 计算机领域全梯度一站式科研与发论文 Skill

An evidence-locked, human-in-the-loop Computer Science research and publication orchestrator. It unifies the full lifecycle—from vague direction to accepted camera-ready manuscript, rebuttal, and open-source artifact—across **all 10 mainstream CS subfields** and **all 6 venue prestige tiers (Tier 0 → Tier ZH → Tier C → Tier B → Tier A → Tier S)**.

> **Core Philosophy:** AI is your rigorous co-pilot, research engineer, and adversarial auditor—**never the silent pilot**. You own the scientific claims, experimental integrity, and final submission. Every number, formula, figure, and citation must trace to verified evidence; anything missing stays explicitly marked `[TODO]`.

---

## 0. Routing Core (Execute Before Any Substantive Work)

1. **Escape Hatch (`[direct-mode]`)**: If the user starts their message with `[direct-mode]`, strip the prefix and jump straight to the requested stage without intake detours.
2. **Broad & Deep Paper Survey Mode (Standalone or S2)**: If the user supplies a CS direction/topic and asks to survey/research related papers and output a detailed report (*"调研某方向论文并给详细报告"*, *"广度深度文献调研"*, *"paper survey"*), route directly to [09-broad-deep-paper-survey.md](./references/09-broad-deep-paper-survey.md) and run [`scripts/deep_paper_survey.py`](./scripts/deep_paper_survey.py) (`--snowball`), then perform deep mechanistic synthesis, MECE taxonomy, contradiction mining, and publishable gap recommendations!
3. **Explicit Single-Stage Intent**: If the user requests one concrete task (e.g., *"推荐目标会议/期刊"*, *"核查 BibTeX 引用"*, *"审稿并写 Rebuttal"*, *"给实验结果画图"*, *"按 CCF-A 改写 Introduction"*), route directly to that stage and load **only** its corresponding reference file(s) and script(s).
4. **Cross-Phase Materials or Full End-to-End Request**: If the user wants a full paper from scratch or provides multi-stage materials (code + rough notes + partial draft) without specifying a single step:
   - First confirm **4 anchor parameters** concisely (in plain text, once):
     1. **CS Subfield** (one of the 10 CS domains in §2) & **Paper Archetype** (`L1–L8`).
     2. **Target Venue Tier & Language** (`Tier S / A / B / C / ZH / 0`; English or Chinese; conference or journal).
     3. **Starting Stage & Existing Assets** (idea only / code & logs / partial draft / reviewer comments).
     4. **Hard Constraints** (deadline, page limit, compute budget, anonymity/double-blind rule).
   - Initialize the persistent project workspace via [`scripts/init_paper_workspace.py`](./scripts/init_paper_workspace.py) so every stage survives across sessions.

---

## 1. Eight-Stage End-to-End Publishing Pipeline

Pause at every **Human Gate (`[GATE]`)** to present artifacts and obtain user confirmation before advancing.

| Stage | Goal | Key Deliverables | Reference to Load | Deterministic Script |
| :--- | :--- | :--- | :--- | :--- |
| **S0. Intake & Venue Strategy** | Lock CS subfield, paper archetype, target venue tier & backup cascade | `paper_state.json`, Target + Cascade Venue Plan | [01-cs-venues-matrix.md](./references/01-cs-venues-matrix.md), [08-workspace-schemas.md](./references/08-workspace-schemas.md) | `init_paper_workspace.py`, `venue_advisor.py` |
| **S1. Ideation & Positioning** | Evaluate idea (5-dim), sharpen research tension, build falsification plan | `idea_card.md`, `research_contract.md` **`[GATE 1]`** | [03-ideation-and-lit-review.md](./references/03-ideation-and-lit-review.md), [02-cs-subfield-blueprints.md](./references/02-cs-subfield-blueprints.md) | `idea_and_contract_auditor.py` |
| **S2. Broad & Deep Literature Survey** | Multi-source harvest (OpenAlex/arXiv/Crossref + 2-hop snowball), deep dossiers, MECE taxonomy & gaps | `literature/deep_survey_report.md`, `literature/evidence_ledger.json`, `literature/positioning.md` | [09-broad-deep-paper-survey.md](./references/09-broad-deep-paper-survey.md), [03-ideation-and-lit-review.md](./references/03-ideation-and-lit-review.md) | `deep_paper_survey.py`, `lit_evidence_auditor.py`, `bib_citation_auditor.py` |
| **S3. Experiment Design & Integrity** | Protocol, baselines, ablations, multi-seed stats, 4-layer code/eval audit | `experiments/protocol.md`, `paper/tables/*.tex` **`[GATE 2]`** | [04-experiment-and-figures.md](./references/04-experiment-and-figures.md) | `exp_stats_and_table_builder.py`, `claim_evidence_validator.py` |
| **S4. Story, Figures & Tables** | Lock Claim-Evidence Map, plan 3 figure classes, render vector figures + visual QA | `paper_story.md`, `claim_evidence_map.md`, `figures/*.pdf` | [04-experiment-and-figures.md](./references/04-experiment-and-figures.md), [02-cs-subfield-blueprints.md](./references/02-cs-subfield-blueprints.md) | `figure_style_kit.py` |
| **S5. Evidence-Locked Drafting & Polishing** | Section-by-section LaTeX/MD drafting, reverse outlining, anti-defensive + 6-layer de-AI | `paper/main.tex`, `paper/sections/*.tex`, `paper/refs.bib` **`[GATE 3]`** | [05-writing-craft-and-deai.md](./references/05-writing-craft-and-deai.md), [02-cs-subfield-blueprints.md](./references/02-cs-subfield-blueprints.md) | `draft_quality_checker.py`, `formula_code_auditor.py` |
| **S6. Multi-Gate Audit & Simulated Review** | 7-Mode AI Failure Gate, 7-Check Paper-vs-Code, 3-Layer Citation Audit, 5-Seat Panel Review | `reviews/audit_bundle.md`, `reviews/panel_review.md` **`[GATE 4]`** | [06-review-integrity-and-audit.md](./references/06-review-integrity-and-audit.md) | `paper_gate_runner.py`, `submission_and_artifact_auditor.py` |
| **S7. Submission, Rebuttal & Cascade** | Double-blind scrub, compile PDF, cover letter, conditional-persuasion rebuttal $P(Z\|X,Y)$ or rejection cascade | `submission/`, `rebuttal/rebuttal_matrix.md` **`[GATE 5]`** | [07-submission-rebuttal-and-postpub.md](./references/07-submission-rebuttal-and-postpub.md) | `rebuttal_analyzer.py`, `submission_and_artifact_auditor.py`, `venue_advisor.py --cascade` |
| **S8. Camera-Ready & Post-Publication** | De-anonymize, Artifact Evaluation / code release, slides, poster, bilingual promotion | `camera_ready/`, `artifact_checklist.md`, `slides/` | [07-submission-rebuttal-and-postpub.md](./references/07-submission-rebuttal-and-postpub.md) | `paper_gate_runner.py --stage S8`, `submission_and_artifact_auditor.py --mode artifact` |

---

## 2. CS Subfield & Venue Tier Quick Router

### 10 Mainstream CS Subfields (CCF 7th Ed. Taxonomy)
1. **SYS** — Computer Architecture, Parallel/Distributed Computing & Storage Systems (OSDI/SOSP/ISCA/ASPLOS/EuroSys/TC/TPDS/TOS)
2. **NET** — Computer Networks (SIGCOMM/NSDI/INFOCOM/MobiCom/TON/TMC/JSAC)
3. **SEC** — Network & Information Security / Privacy (IEEE S&P/CCS/USENIX Security/NDSS/TIFS/TDSC)
4. **SEPL** — Software Engineering, System Software & Programming Languages (ICSE/FSE/ASE/ISSTA/PLDI/POPL/OOPSLA/TSE/TOSEM/TOPLAS)
5. **DBDM** — Databases, Data Mining & Information Retrieval (SIGMOD/VLDB/ICDE/KDD/SIGIR/WWW/TKDE/TODS/VLDBJ)
6. **THEORY** — Theoretical Computer Science & Algorithms (STOC/FOCS/SODA/LICS/CAV/JACM/SICOMP)
7. **GM** — Computer Graphics, Visualization & Multimedia (SIGGRAPH/IEEE VIS/ACM MM/TVCG/TOG/TIP/TMM)
8. **AI** — Artificial Intelligence, ML, CV, NLP & Robotics (NeurIPS/ICML/ICLR/CVPR/ICCV/ECCV/ACL/EMNLP/AAAI/CoRL/TPAMI/JMLR/IJCV)
9. **HCI** — Human-Computer Interaction & Ubiquitous Computing (CHI/UIST/CSCW/UbiComp/TOCHI/IJHCS)
10. **CROSS** — Interdisciplinary, Frontier & General CS (Nature MI/Nature Comp Sci/Science Robotics/ACM CSUR/Quantum/AI4Science/Bioinformatics)

### 6 Venue Prestige Tiers (Low → High)
- **Tier 0 (Fast Entry / Early Validation)**: arXiv (`cs.*`), Top-Conf Workshops, Findings/Short/Demo/Repro Tracks, EI Conferences.
- **Tier ZH (Chinese Domestic CS Journals)**: CCF Chinese CS Journal Tiers **T3 → T2 → T1**（《计算机学报》《软件学报》《计算机研究与发展》《中国科学：信息科学》等，GB/T 7714 规范）。
- **Tier C (Practical International SCI/EI)**: CCF-C / CORE B–C / CAS Q3–Q4 / JCR Q2–Q4 (e.g., ICASSP, ICIP, IJCNN, PAKDD, DASFAA, SANER, ICC, TrustCom, IEEE Access, Applied Intelligence).
- **Tier B (Strong International Mainstream)**: CCF-B / CORE A / CAS Q1–Q2 / JCR Q1–Q2 (e.g., EMNLP, IJCAI, ECCV, ICDM, CIKM, CoNEXT, ASE, ISSTA, ACSAC, ICRA, Pattern Recognition, KBS, IEEE IoT-J, TCSVT, TMM).
- **Tier A (Top International CS Flagships)**: CCF-A / CORE A* / CAS Q1 Top + rising ultra-selective venues (e.g., NeurIPS, ICML, ICLR, CVPR, ACL, OSDI, SOSP, SIGCOMM, IEEE S&P, ICSE, SIGMOD, SIGGRAPH, CHI, STOC, COLM, MLSys, TPAMI, TKDE, TSE, TIFS).
- **Tier S (Ultra-Flagship / Cross-Disciplinary Impact)**: *Nature* / *Science* CS sub-journals (*Nature Machine Intelligence*, *Nature Computational Science*, *Nature Communications*, *Science Robotics*), Best-Paper-caliber CCF-A & JACM / ACM CSUR / IEEE ComST.

> Run `python scripts/venue_advisor.py --recommend --subfield AI --strength medium` (or `--cascade` / `--ccf A`) to query the 272 curated CS venues in [`resources/cs_venues_db.json`](./resources/cs_venues_db.json). **Always verify the latest official CCF 7th Edition (2026) PDF, current-year CFP page limits, and institutional recognition lists before submission.**

---

## 3. Seven Non-Negotiable Integrity Invariants

1. **Zero Fabrication (`[TODO]` Law)**: Never invent numbers, baselines, ablation values, p-values, runtime profiles, theorems, or citations. Unsupplied data MUST remain `[TODO: ...]` or `\TODO{...}`.
2. **Claim-Evidence Lock**: Every claim in Title, Abstract, Introduction, and Conclusion must map 1-to-1 in `claim_evidence_map.md` to verified code, logs, proofs, or cited papers. Never use a verb stronger than the evidence (`prove` requires a proof; empirical gains use `show`, `observe`, `reduce`, `improve`).
3. **3-Layer Citation Verification**: Every `\cite{}` must pass: (L1) **Existence** (DBLP/arXiv/Crossref/CNKI), (L2) **Metadata Currency** (upgrade arXiv preprints to published conference/journal records when accepted; verify exact authors/year/venue), and (L3) **Claim Faithfulness** (confirm the cited paper actually supports the claim made in that sentence).
4. **Code–Formula–Number Synchronization**: Before submission, verify every equation matches implementation (summation bounds, normalization, loss reduction, detach/no_grad), every hyperparameter matches configs, and every table cell matches raw logs with uniform rounding.
5. **Press-Release Storytelling + 6-Layer Academic Voice**: Organize around the strongest verified advantage (no lab-diary narration, no self-sabotaging defensive hedging), while stripping LLM prose tells (`delve`, `underscore`, `tapestry`, `paves the way`, participial `, making ...` tails, em-dashes, empty `extensive experiments`, CN `"值得注意的是/首先/其次/综上所述"` clichés)—**never deleting technical qualifiers, scope boundaries, or numbers**.
6. **Fresh-Context Adversarial Review & Strict Stop Rule**: Pre-submission review must simulate 5 role-separated seats (including a Devil's Advocate) and inspect raw artifacts without executor self-acquittal. Iteration stops ONLY when `overall_score >= target_tier_threshold AND verdict in {"ready", "minor_polish"} AND blocking_defects == 0`.
7. **Double-Blind & Ethics Discipline**: Scrub author names, affiliations, repo URLs, local file paths, funding/acknowledgments, and PDF metadata for double-blind venues. Follow target venue AI-assistance disclosure policies honestly; this skill improves rigor and clarity, never conceals authorship or fabricates science.

---

## 4. Progressive Disclosure Map (Load On Demand Only)

Do **NOT** read all references at once. Load only the file matching the active stage:

- **Venue selection, ranking lookup, tier calibration, rejection cascade** → [references/01-cs-venues-matrix.md](./references/01-cs-venues-matrix.md) + `scripts/venue_advisor.py`
- **Subfield-specific requirements & 8 paper archetypes (`L1–L8`)** → [references/02-cs-subfield-blueprints.md](./references/02-cs-subfield-blueprints.md)
- **Broad & deep paper survey on any CS topic/direction (detailed report + BibTeX + gaps)** → [references/09-broad-deep-paper-survey.md](./references/09-broad-deep-paper-survey.md) + `scripts/deep_paper_survey.py`
- **Topic ideation, 5-dim evaluation, literature survey, Research Contract** → [references/03-ideation-and-lit-review.md](./references/03-ideation-and-lit-review.md) + `scripts/idea_and_contract_auditor.py` + `scripts/lit_evidence_auditor.py`
- **Experiment design, multi-seed stats/tables, 4-layer integrity audit, CS figure plotting** → [references/04-experiment-and-figures.md](./references/04-experiment-and-figures.md) + `scripts/exp_stats_and_table_builder.py` + `scripts/figure_style_kit.py`
- **Drafting sections, Peng Sida paragraph flow, Oral/Best Paper craft, Anti-Defensive + De-AI** → [references/05-writing-craft-and-deai.md](./references/05-writing-craft-and-deai.md) + `scripts/draft_quality_checker.py` + `scripts/formula_code_auditor.py`
- **7-Mode failure gate, 5-seat panel review, Code/Formula/Number & Citation audit** → [references/06-review-integrity-and-audit.md](./references/06-review-integrity-and-audit.md) + `scripts/paper_gate_runner.py` + `scripts/bib_citation_auditor.py` + `scripts/claim_evidence_validator.py`
- **Submission preflight, double-blind scrub, Rebuttal $P(Z\|X,Y)$, Camera-Ready & Artifact release** → [references/07-submission-rebuttal-and-postpub.md](./references/07-submission-rebuttal-and-postpub.md) + `scripts/rebuttal_analyzer.py` + `scripts/submission_and_artifact_auditor.py`
- **Persistent workspace layout & JSON/Markdown handoff schemas** → [references/08-workspace-schemas.md](./references/08-workspace-schemas.md) + `scripts/init_paper_workspace.py`

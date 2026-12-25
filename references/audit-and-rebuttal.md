# Multi-Gate Audit, Peer Review, Rebuttal & Camera-Ready

> Unified quality gates, per-stage evaluation rubrics, integrity audits, and multi-seat simulated peer review for Computer Science papers.

---

## 0. Per-Stage Execution Evaluation Rubric (`evaluation_log.md`)

After completing **any** stage (`S0`–`S8`), record a structured evaluation row in `evaluation_log.md` (or output an inline Evaluation Scorecard for standalone tasks) against these quantitative criteria:

| Stage | Primary Verification Command | Quantitative Pass Threshold | Core Quality Dimensions Checked |
| :--- | :--- | :--- | :--- |
| **S0 Setup** | `python scripts/venues.py --validate-db` | 0 DB errors; stretch/target/backup venues locked; `work_plan.md` populated | Venue-fit, deadline/page feasibility |
| **S1 Idea** | `python scripts/audit.py --project . --stage S1` | `PASS`; min 5-dim score ≥ 3, mean ≥ 3.8; falsification kill test specified | Significance, novelty delta, soundness |
| **S2 Survey** | `python scripts/audit.py --project . --stage S2` | 0 BibTeX errors; 0 `[DEEP-READ]`/`[SYNTHESIZE]`; MECE ≥ 3 paradigms | Breadth (PRISMA/Tier S-A), mechanistic depth |
| **S3 Exp** | `python scripts/stats.py` | ≥ 3 seeds; CI + paired significance test; 0 unverified table cells | Statistical rigor, fair budgets, ablations |
| **S4 Figures** | `python scripts/figures.py` | `qa_passed=True`; 0 legend overlap / text clip; 100% claim-map coverage | Visual clarity, claim-to-figure grounding |
| **S5 Draft** | `python scripts/_checks/draft.py paper` | 0 blocking prose/ref/acronym/term-drift errors; 0 AI clichés | Anti-defensive voice, flow, precision |
| **S6 Audit** | `python scripts/audit.py --project . --stage S6` | Readiness ≥ 90/100; 0 P0 defects; 5-seat panel verdict `ready`/`minor_polish` | Code-formula-log sync, 3-layer BibTeX |
| **S7 Submit** | `python scripts/audit.py --project . --stage S7B` | 0 anonymity leaks; 100% reviewer concerns mapped; within char budget | Double-blind hygiene, rebuttal persuasiveness |
| **S8 Release** | `python scripts/audit.py --project . --stage S8` | 0 secret leaks; repro README/seed/license/CITATION verified | Artifact reproducibility & completeness |

If any stage fails its quantitative pass threshold (`blocking_issues > 0`), log the concrete failure root causes in `evaluation_log.md` and run a targeted fix-and-re-evaluate iteration before advancing.

---

## 1. Gate A — Deterministic Automated Script Suite (Run First!)

Before spending LLM judgment, run the unified gate runner (or invoke the 3 specialized validators individually) and record outputs into `reviews/audit_bundle.md`:

```bash
# One-command unified readiness gate (auto-syncs evaluation_log.md & work_plan.md)
python scripts/audit.py --project . --anonymity

# Full cross-stage dashboard (S1/S2/S5/S6/S7B/S8) or fast S5 prose+formula check:
python scripts/audit.py --project . --stage ALL
python scripts/audit.py --project . --stage S5

# Or run specialized tools individually:
python scripts/_checks/draft.py paper/ --lang auto --anonymity
python scripts/_checks/draft.py paper/ --reverse-outline
python scripts/_checks/bib.py paper/ --bib paper/refs.bib --extract-contexts --online
python scripts/_checks/claims.py --map claim_evidence_map.md --paper paper/ --results experiments/results/ --code code/
```

Any **ERROR-level** finding (leftover `[TODO]`/`\TODO{}`, undefined `\cite{}`, retracted citation `[RETRACTED-PAPER]`, cited duplicate paper `[CITED-DUP-PAPER]`, unbalanced LaTeX environment `[UNBALANCED-ENV]`, table column mismatch `[TABLE-COL-MISMATCH]`, LaTeX compile-log `[PAGE-LIMIT-EXCEEDED]`/`[LATEX-UNDEF-CMD]`, untraced number/hyperparam mismatch, double-blind identity leak) is a **hard submission blocker**. Warnings also catch `table_lint` defects (`[TABLE-VERTICAL-RULES]`, `[TABLE-NO-BOOKTABS]`, `[TABLE-CAPTION-BELOW]`), `[UNIT-DRIFT]`, `[CITATION-DUMP]`, `[CONCLUSION-BODY-DRIFT]`, `[LATEX-OVERFULL-HBOX]`, and zero-dependency binary PNG/PDF `[FIG-LOW-RES]`/`[FIG-EXTREME-ASPECT]` geometry issues.

> **Fresh-Context / Blind Adversarial Review Rule**: When executing the 5-Seat Panel Review (§4), inspect raw manuscript files, tables, figures, and `experiments/results/` cold—do **NOT** rely on drafting rationale or self-justifications from earlier turns. Grade strictly against the target venue tier bar.

> **Plan-Gated Revision & Redline Tracking (Journal R&R / Rebuttal Revisions)**: Map every `R*.W*` concern to exact edited `.tex` files, highlight revised passages cleanly (`\textcolor{blue}{...}` or `latexdiff old.tex new.tex > diff.tex`), and include an **Area Chair Executive Brief** (generated automatically by `scripts/rebuttal.py --reviews ... --out rebuttal/rebuttal_matrix.md`) targeting both reviewers and the meta-reviewer.

> **Stage 8 Dissemination Engine (`slides/deck.tex` + `poster_layout.md` + `talk_script.md`)**: Run `python scripts/workspace.py --dir . --disseminate --minutes 12` to scaffold an Assertion-Evidence LaTeX Beamer deck (white academic theme, full-sentence takeaway titles, auto-linked paper figures), a 3-column A0 poster spec, and a 130-wpm timed oral talk script.

---

## 2. Gate B — The 7-Mode AI Research Failure Gate

Based on Lu et al. (2026, *Nature* 651) and `academic-research-skills` integrity standards. Audit every paper explicitly against all 7 modes:

| Mode | Failure Pattern | Concrete Verification Question | Pass / Block |
| :--- | :--- | :--- | :--- |
| **F1. Implementation Bug** | Silent bug in training/eval loop invalidating headline gain | Did we inspect core loss, metric calculation, train/test split, and data loader directly? | Blocking |
| **F2. Hallucinated / Stale Results** | Numbers in text/tables don't match final log files | Do 100% of main-table cells and text claims match `experiments/results/`? | Blocking |
| **F3. Shortcut Reliance** | Gain comes from dataset artifact, prompt hack, or unfair compute | Are compute, data, and tuning budgets matched against baselines? | Blocking |
| **F4. Bug-as-Insight Reframing** | Rationalizing anomalous/broken behavior as a "discovery" | Have surprising observations been verified with negative controls & code checks? | Blocking |
| **F5. Methodology Fabrication** | Paper describes idealized math/steps absent from actual code | Do equations, algorithm boxes, and hyperparameters match actual code 1-to-1? | Blocking |
| **F6. Frame-Lock** | Clinging to original hypothesis after evidence contradicts it | Does the paper story honestly reflect what the experiments actually proved? | Blocking |
| **F7. Citation Hallucination (L1–L3)** | Fake citation, outdated arXiv record, or wrong-context claim | Did every `\cite{}` pass Existence + Metadata + Claim Faithfulness? | Blocking |

---

## 3. Gate C — The 7-Check Paper-vs-Code Audit (`labrat` Standard)

Execute independently across the full manuscript and codebase:
1. **Numbers Audit**: Trace every number (dataset counts, metrics, speedups, percentages, table cells, rounding consistency across Abstract / Text / Tables / Figures) to its raw file. Watch for `%` vs percentage-point (`pp`) confusion!
2. **Terminology & Notation Audit**: Extract all defined terms and math symbols from §Method; verify zero synonym drift, zero undefined symbols, and zero symbol overloading ($N$ meaning two things).
3. **Code vs. Paper Audit**: Compare algorithm steps, architecture layers, loss terms, hyperparameters, API model versions/dates, and edge-case handling against actual source files.
4. **Formulas vs. Code Audit**: Map every equation line-by-line to code—check summation bounds, normalization denominators ($1/N$ vs $1/(N-1)$), `mean` vs `sum` reductions, gradient stops (`detach`/`no_grad`), and numerical stability epsilons.
5. **3-Layer Citation Verification**:
   - **L1 Existence**: Verify DOI / arXiv ID / DBLP record actually resolves.
   - **L2 Metadata Currency**: Catch arXiv preprints that were later accepted to CVPR/ICML/NeurIPS/ICSE/etc.; check exact author order, title drift (v1 vs v3), and year consistency.
   - **L3 Claim Faithfulness**: Inspect the cited paper's actual abstract/text to verify it *actually supports* the citing sentence (e.g., do not cite a paper to claim limitation $X$ when it argued the opposite!).
6. **Anonymity / Double-Blind Audit** (for double-blind venues): Scan `.tex`, `.bib`, figure metadata, GitHub URLs, local usernames/paths (`/Users/alice/...`), funding grants, acknowledgments, and self-citation phrasing (*"In our previous work [5]"* → *"Prior work [5]"*).
7. **Reproducibility & Ethics Check**: Verify hardware/OS specs, random seeds, dataset licenses, IRB/responsible disclosure (if SEC/HCI), and venue-mandated checklists (NeurIPS/AAAI/ACL/ACM Artifact).

---

## 4. Gate D — 5-Seat Role-Separated CS Peer Review Panel

Run in a **fresh, skeptical mindset** (never grade your own prose leniently; when subagents are available, dispatch reviewers with raw paper + code paths rather than self-serving summaries!). Calibrate strictness strictly to the **Target Venue Tier (`Tier S / A / B / C / ZH / 0`)** and **CS Subfield Blueprint (`venues-and-subfields.md`)**.

### The 5 Review Seats
1. **Seat 1 — Venue-Fit & Scope Editor (AC / AE)**: Does the paper match the target venue's scope, formatting, page limit, ethical policy, and significance bar? Would it survive desk-reject?
2. **Seat 2 — Subfield Domain Expert**: Are the latest 2024–2026 baselines and related works included? Is the novelty genuinely differentiated from the closest concurrent works?
3. **Seat 3 — Methodology & Rigor Reviewer**: Are experiments fair, statistically grounded, ablations decisive, compute/cost boundaries honest, and claims proportional to evidence?
4. **Seat 4 — Subfield Specialist** (auto-selected by CS subfield):
   - `SYS/NET` → Systems Engineer (tail latency, scalability, overhead, failure recovery, design alternatives)
   - `SEC` → Adversarial Security Breaker (threat model loopholes, adaptive bypass, ethics/disclosure)
   - `SEPL` → Empirical SE / PL Formalist (RQs, Threats to Validity, soundness/proofs, artifact reusability)
   - `THEORY` → Theoretical Computer Scientist (tightness of bounds, hidden factors, edge cases in proofs)
   - `AI/GM/DBDM` → Experimental & Reproducibility Auditor (leakage, decontamination, visual fidelity, cost parity)
   - `HCI/CROSS` → User-Study & Broader-Impact Critic (IRB, statistical power, thematic rigor, real-world validity)
5. **Seat 5 — Devil's Advocate (Fixed Adversarial Seat)**: Assume the paper should be **rejected**. Construct the single sharpest, hardest-to-refute rejection argument, identify logical leaps, hidden assumptions, and missing negative controls.

### Editorial Synthesizer (Area Chair Meta-Review)
Aggregate all 5 reviews into `reviews/panel_review.md`:
- **Per-Seat Scores** (1–10 scale mapped to venue standard: e.g., ICLR/NeurIPS 1–10, CCF-A Accept threshold ≥ 6.5–7; Tier B ≥ 6.0; Tier C/ZH-T2 ≥ 5.5) + Confidence (1–5).
- **Consolidated Decision**: `Strong Accept` / `Weak Accept (ready)` / `Borderline (minor_polish)` / `Weak Reject (major_revision)` / `Reject / Desk-Reject Risk (not_ready)`.
- **Prioritized Revision Roadmap**:
  - **P0 — Blocking Defects** (integrity, fatal baseline/proof gap, desk-reject violation)
  - **P1 — Major Substantive Improvements** (missing ablation, unclear mechanism, weak positioning)
  - **P2 — Polish & Presentation** (figure clarity, prose tightness, typos)

---

## 5. Multi-Round Improvement Loop & Strict Stop Condition

Run **Review → Structured Fix → Re-Review** up to `MAX_ROUNDS = 3` (pausing at **Human Gate 4** before any major experimental pivot or claim reduction):

- **Hard `AND` Stop Condition** (adopted from ARIS to prevent premature self-acquittal):
  Stop ONLY when **ALL THREE** hold simultaneously:
  1. `meta_score >= target_tier_threshold` (Tier S: ≥ 7.5; Tier A: ≥ 6.5; Tier B: ≥ 6.0; Tier C/ZH: ≥ 5.5; Tier 0: ≥ 5.0)
  2. `verdict in {"ready", "minor_polish"}`
  3. `P0_blocking_defects == 0` AND all automated scripts pass with 0 errors.
- If `MAX_ROUNDS` is reached with unresolved `P0` defects (e.g., missing experiments that cannot finish before the deadline), do **NOT** fake readiness—explicitly recommend either **(a) running the missing experiment**, **(b) narrowing the claims honestly**, or **(c) cascading to a better-matched venue tier** (`venues-and-subfields.md`).

---

## Part B · Submission, Conditional-Persuasion Rebuttal, Cascade & Post-Publication

Distilled from `HKUSTDial/Supervisor-Skills` (`rebuttal-guidance` $P(Z|X,Y)$), `fcakyon/labrat`, `bahayonghang/academic-writing-skills`, and `microsoft/ResearchStudio (Reel)`.

---

## Part A: Stage 7A — Submission Packaging & Compilation Checklist

### 1. Double-Blind Anonymization Scrub (Mandatory for Double-Blind Venues)
Run `python scripts/_checks/draft.py paper/ --anonymity` AND manually verify:
- [ ] Author names, emails, affiliations, ORCIDs removed or replaced with venue anonymous template flags (e.g., `\documentclass[anonymous,review]{acmart}`, `\usepackage{neurips_2026}` without `[final]`).
- [ ] Code/data URLs replaced with anonymous links (e.g., Anonymous GitHub / anonymized zip in supplementary) — NO personal usernames, lab names, or repo paths in `.tex` comments or scripts!
- [ ] Acknowledgments & funding grant numbers commented out (`\iffalse ... \fi`).
- [ ] Self-citations written in neutral third person (*"Prior work [12] showed..."*, never *"In our earlier paper [12]..."*).
- [ ] Compiled PDF metadata (`Author`, `Title`, `Creator`) scrubbed (`\hypersetup{pdfauthor={}, pdftitle={}}`).

### 2. Format & Compilation Gate
- **LaTeX (EN Conferences / IEEE / ACM / Springer / Elsevier)**: Zero undefined references (`??`), zero overfull `\hbox` > 5pt colliding with margins, exact page limit compliance (main body vs references/appendix rules per current CFP!), embedded Type-1/TrueType fonts (`pdffonts main.pdf` shows all fonts embedded), no Type-3 bitmap fonts.
- **Chinese Journals (`Tier ZH`, LaTeX / Word)**: GB/T 7714-2015 reference list checked, bilingual Title / Abstract / Keywords / Figure & Table captions synchronized, author bios + funding statements formatted per journal template (if single-blind), clean PDF/DOCX visual spot-check on every page.
- **Cover Letter (Mandatory for Journals & Nature/Science CS)**: 1 page max. Include: (1) Manuscript title, target journal & track; (2) 3–4 sentence pitch of core contribution & why it fits *this journal's readership*; (3) Confirmation of originality, no concurrent submission, and ethical/AI-disclosure compliance; (4) If extending a conference paper: explicit citation + itemized list of ≥30% new technical contributions; (5) Suggested unbiased reviewers (if requested).

---

## Part B: Stage 7B — Conditional-Persuasion Rebuttal Engine $P(Z=1 \mid X, Y)$

When peer reviews arrive (OpenReview / HotCRP / ScholarOne / Editorial Manager / 中文期刊审稿意见), **never paste blind LLM apologies or combative arguments**. Execute the 6-step Conditional Persuasion workflow (`scripts/workspace.py`):

### Step 1: Full-Panel Inventory (Read ALL Reviews First!)
Extract every numbered Weakness (`R1.W1`, `R2.W1`...) and Question (`R1.Q1`...) across **all reviewers** into one master table. Identify **shared cross-reviewer concerns** (addressing a shared concern once in a crisp **Global / Common Response** saves character budget and signals strong consensus to the AC!).

### Step 2: Classify Every Concern
Tag each item with its exact type:
`misunderstanding | evidence_gap | novelty_positioning | baseline_fairness | scope_claim | theory_proof | efficiency_cost | writing_clarity | ethics_repro`

### Step 3: Diagnose Reviewer Mindset ($X$)
Score each reviewer's review text on 5 observable signals (openness, specificity, severity, constructiveness, skepticism) and classify their mindset cluster $X$:

| Mindset Cluster ($X$) | Observable Review Signals | Optimal Strategy Vector ($Y$) | Fatal Mistake to Avoid |
| :--- | :--- | :--- | :--- |
| **X1. Constructive & Open** | Specific actionable requests, acknowledges strengths, conditional willingness to raise score | Deliver exact requested experiment/clarification + concrete revised text snippet + warm concise thanks | Over-explaining or ignoring minor suggestions |
| **X2. Skimming / Misunderstanding** | Missed results already in Table/Appendix, misquoted problem setup | **Zero blame!** Never say *"You misunderstood / failed to read §3."* Say *"We appreciate the reviewer highlighting this; we will make this clearer in §3.2 (currently noted in Table 4)..."* + quote the exact numbers directly in the rebuttal | Defensive/condescending tone |
| **X3. Rigorous Skeptic / Empiricist** | Demands stronger baselines, ablations, multi-seed stats, or failure analysis | Lead with **hard new numbers** (compact markdown table), exact statistical tests, and controlled ablations; keep prose ultra-terse and data-dense | Hand-waving promises ("we will add this in camera-ready") without delivering data |
| **X4. Harsh / Novelty-Dismissive** | Dismisses novelty as "incremental A+B" or compares to tangentially related paper | Write primarily for the **Area Chair & other reviewers**! Provide a crisp 3-row technical differentiation table vs. the cited prior work, highlight non-trivial empirical/theoretical failure of naive A+B, stay impeccably calm and factual | Emotional argument or ad-hominem pushback |
| **X5. Formal / Theory Purist** | Focuses on assumptions, edge cases, tightness, notation precision | Supply exact mathematical derivation / tightened bound / explicit assumption scope; acknowledge genuine boundary limits cleanly and bound the claim | Informal hand-waving over formal gaps |

### Step 4: Per-Concern Response Architecture (`Acknowledge → Direct Answer → Hard Evidence → Concrete Revision`)
For every concern, build:
1. **Direct Verdict in Sentence 1** (do not bury the answer in paragraph 3!).
2. **Hard Evidence**: Exact numbers from existing tables or **actually executed** rebuttal experiments (NEVER invent numbers; mark pending runs `[TO RUN: ...]`).
3. **Exact Manuscript Commitment**: Quote the exact section/table/paragraph to be added or revised (and for Journal R&R: produce a **Point-by-Point Response Letter** + color-highlighted `diff.pdf` using `latexdiff`).

### Step 5: Rebuttal Integrity Gate
- [ ] Every single W/Q across all reviewers has an explicit response.
- [ ] Zero defensive phrases (*"you misunderstood"*, *"as we already clearly stated"*).
- [ ] Zero fabricated or extrapolated rebuttal results; zero over-promises beyond what can actually run before the deadline.
- [ ] Respect strict character/word/page limits (e.g., NeurIPS/CVPR 1-page PDF, OpenReview character limits).

---

## Part C: Stage 7C — Rejection Triage & Submission Cascade Playbook

Rejection is normal in CS (even eventual Best Papers get rejected!). Run a structured 48-hour post-mortem:

1. **Classify Rejection Root Cause**:
   - **Type 1 — Noise / Unlucky Fit** (scores split e.g. 7/6/3, misunderstandings only, core science intact) → Polish clarity & Story, address valid points, re-submit to **same-tier next deadline** (e.g., NeurIPS → ICLR/ICML; CVPR → ICCV/ECCV; OSDI → SOSP/EuroSys).
   - **Type 2 — Evidence / Baseline Gap** (reviewers agree idea is good, but demand stronger baselines/scale/ablations) → Execute targeted 3–6 week experiment sprint → re-submit to **same-tier or Tier A/B journal**.
   - **Type 3 — Scope / Contribution Ceiling** (clean engineering/application, reviewers say insufficient novelty for Tier A) → Do NOT burn another year chasing Tier A with cosmetic edits! Run `python scripts/venues.py --cascade` to pivot cleanly to a high-value **Tier B (CCF-B / CAS Q1)**, **Tier C**, or **Tier ZH T1** venue where the contribution shines.
   - **Type 4 — Fundamental Flaw** (core assumption broken or superseded by concurrent work) → Pivot problem framing or archive as an honest technical report / Workshop negative-result paper.

2. **Conference → Journal Extension Checklist** (for turning an accepted conference paper into a top journal article):
   - Add ≥30% new substantive technical content (new theorem/generalization, new modules, large-scale real-world study, new datasets/workloads).
   - Cite the conference version explicitly in §1 and summarize all deltas in a dedicated paragraph + Cover Letter.
   - Re-check venue copyright / self-plagiarism overlap policies.

---

## Part D: Stage 8 — Camera-Ready, Artifact Evaluation & Post-Publication Impact

Once accepted, complete the final mile:
1. **Camera-Ready Polish**: Restore author list, affiliations, ORCID, funding acknowledgments, and public GitHub/HuggingFace/Zenodo URLs; integrate all promised rebuttal revisions; verify copyright/open-access form, PDF/A / IEEE PDF eXpress / ACM TAPS compliance, and exact camera-ready page budget.
2. **Reproducible Code & Artifact Release** (`labrat` + ACM Artifact standards):
   - Clean `README.md` with exact environment setup (`requirements.txt`/`environment.yml`/Dockerfile), hardware specs, 1-command smoke test (<5 min), and 1-command table/figure reproduction scripts.
   - Strip all API keys, internal hostnames, private paths, and raw licensed data; include `LICENSE` (MIT/Apache-2.0) and `CITATION.cff` / BibTeX block.
   - Archive immutable release on **Zenodo** for a permanent DOI if targeting *Nature*/ACM Artifact Badges.
3. **Post-Publication Deliverables** (inspired by `microsoft/ResearchStudio-Reel`):
   - **Conference Talk Slides** (Beamer / PPTX): 12–15 min oral or 5-min spotlight structure (Hook → Tension → 1-Slide Key Idea → Visual Walkthrough → 2 Key Result Slides → Takeaway + QR Code).
   - **Conference Poster** (A0 landscape/portrait): 3-column visual scan hierarchy, ≤300 words total body text, giant Figure 1 & Main Result Table, scannable QR code to paper & code.
   - **Bilingual Community Release**: Structured Twitter/X thread, Zhihu / WeChat / PaperWeekly technical blog post faithfully grounded in verified paper claims (no hype inflation).

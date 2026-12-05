# 07 · Stage 7–8: Submission, Conditional-Persuasion Rebuttal, Cascade & Post-Publication

Distilled from `HKUSTDial/Supervisor-Skills` (`rebuttal-guidance` $P(Z|X,Y)$), `fcakyon/labrat`, `bahayonghang/academic-writing-skills`, and `microsoft/ResearchStudio (Reel)`.

---

## Part A: Stage 7A — Submission Packaging & Compilation Checklist

### 1. Double-Blind Anonymization Scrub (Mandatory for Double-Blind Venues)
Run `python scripts/draft_quality_checker.py paper/ --anonymity` AND manually verify:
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

When peer reviews arrive (OpenReview / HotCRP / ScholarOne / Editorial Manager / 中文期刊审稿意见), **never paste blind LLM apologies or combative arguments**. Execute the 6-step Conditional Persuasion workflow (`resources/templates/rebuttal_matrix.md`):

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
   - **Type 3 — Scope / Contribution Ceiling** (clean engineering/application, reviewers say insufficient novelty for Tier A) → Do NOT burn another year chasing Tier A with cosmetic edits! Run `python scripts/venue_advisor.py --cascade` to pivot cleanly to a high-value **Tier B (CCF-B / CAS Q1)**, **Tier C**, or **Tier ZH T1** venue where the contribution shines.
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

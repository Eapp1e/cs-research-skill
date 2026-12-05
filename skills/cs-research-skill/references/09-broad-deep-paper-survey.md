# 09 · Broad & Deep CS Paper Survey Workflow (广度 + 深度论文调研与详细报告)

Use this playbook whenever the user supplies a **CS research direction, subfield, or topic** and asks for a **broad + deep literature survey and detailed research report** (standalone OR as Stage S1/S2 before drafting a paper).

> **Core Invariant (Zero-Hallucination Provenance)**: Every paper title, author list, year, venue, citation count, DOI/arXiv ID, and quantitative number in the report MUST come from real API retrieval (`scripts/deep_paper_survey.py`) or verified web/full-text inspection. Explicitly label each claim's reading depth: **`[VERIFIED-ABSTRACT]`** (verified from verbatim abstract) vs **`[VERIFIED-FULLTEXT]`** (verified from inspected arXiv LaTeX/PDF/web paper). Never upgrade an abstract skim into fabricated experimental details!

---

## Phase 0 — Intent Preservation & Multi-Angle Query Expansion

1. **Preserve the user's exact topic/direction verbatim** (if given in Chinese, formulate an accurate English core query for international CS APIs while keeping the original Chinese phrasing for Chinese CNKI/CCF-ZH coverage).
2. **Identify the primary CS Subfield** (`SYS | NET | SEC | SEPL | DBDM | THEORY | GM | AI | HCI | CROSS`) so `deep_paper_survey.py` scopes arXiv categories accurately.
3. **Design 2–3 complementary expansion sub-queries** (`--queries "q1; q2; q3"`):
   - **Core topic query** (canonical technical term, e.g., `"KV cache compression large language model"`)
   - **Alternative terminology / mechanism synonym** (e.g., `"token eviction memory efficient attention inference"`)
   - **Survey / benchmark / evaluation query** (e.g., `"KV cache benchmark survey long context"`)
   - *(Optional for Tier ZH)*: Search domestic Chinese CCF T1/T2 journals (`计算机学报`/`软件学报`/`计算机研究与发展`) via web search to complement English APIs.

---

## Phase 1 — Broad Harvest & 2-Hop Snowballing (广度调研)

Run the zero-dependency multi-source engine to harvest 60–150 real papers across **OpenAlex (Seminal Cited + Recent SOTA + Relevance)**, **arXiv (`cs.*` recent + relevance)**, and **Crossref (IEEE/ACM/Springer/Elsevier)**, with **272-venue CCF/Tier prestige auto-tagging** and **2-hop citation snowballing**:

```bash
python scripts/deep_paper_survey.py \
  --topic "<English core topic>" \
  --queries "<synonym query>; <benchmark/survey query>" \
  --subfield <AI|SYS|NET|SEC|SEPL|DBDM|THEORY|GM|HCI|CROSS> \
  --snowball \
  --deep-top 12 \
  --lang <zh|en> \
  --out-dir ./literature
```

This deterministically generates 4 grounded files:
- `literature/deep_survey_report.md` — PRISMA funnel, year/tier landscape, ranked broad catalog (top 35+), Top-K deep dossiers with verbatim abstracts, and MECE matrix scaffold.
- `literature/survey_corpus.json` — Complete machine-readable deduplicated corpus with citation counts, velocity, benchmarks, and venue tiers.
- `literature/survey_refs.bib` — Clean, deduplicated BibTeX bibliography.
- `literature/evidence_ledger.json` — L1/L2-verified entries directly compatible with `lit_evidence_auditor.py`.

---

## Phase 2 — Deep Mechanistic Dissection (深度调研 — Top 10–15 Pivotal Papers)

**NEVER stop at the raw auto-generated scaffold containing `[DEEP-READ]` placeholders!** Read `literature/deep_survey_report.md` and `literature/survey_corpus.json`, select the **10–15 most decisive papers** (balanced across **Seminal Pillars**, **2024–2026 Frontier SOTA**, **Existing Surveys/Benchmarks**, and **Snowball Foundations**), and enrich EVERY `[DEEP-READ]` slot with genuine technical depth:

- If a pivotal paper's abstract lacks implementation/quantitative details needed to compare against competitors, use `search_web` or fetch its arXiv/open-access text to upgrade its provenance to `[VERIFIED-FULLTEXT]`.
- For each of the Top 10–15 papers, synthesize 5 sharp, non-generic insights:
  1. **Research Tension & Core Insight**: What concrete failure/bottleneck of prior work motivated it, and what key observation unlocks the solution?
  2. **Technical Mechanism**: Exact algorithm, mathematical formulation, architecture, or system design (strip away hype words like *"novel"*).
  3. **Evaluation Regime & Verified Headline Evidence**: Datasets/benchmarks, baselines, exact resource/metric units (e.g., accuracy, P99 latency, VRAM, TPR@1e-3 FPR), and conditions.
  4. **Hidden Assumptions & Failure Boundaries**: Under what workload, scale, adversary, or distribution does this method break?
  5. **Evolutionary Lineage**: Which earlier paper's limitation did it solve, and which newer paper exposed its remaining flaw?

---

## Phase 3 — MECE Taxonomy, Contradictions & Actionable Research Gaps

Replace every remaining `[DEEP-READ]` / `[SYNTHESIZE]` placeholder in `literature/deep_survey_report.md` with four high-signal analytical sections:

1. **MECE Technical Taxonomy (3–5 Paradigms)**: Group papers cleanly by *core technical mechanism* (NOT by year!). Show the evolutionary tree (e.g., `Generation 1: Static Heuristic → Generation 2: Dynamic Budget Allocation → Generation 3: Hardware-Aware Co-Design`).
2. **Multi-Dimensional Positioning Matrix**: Fill the structured comparison table (Work × Venue/Year × Mechanism × Core Assumption × Headline Evidence × Unresolved Gap) and sync key competitors into `literature/positioning.md`.
3. **Cross-Paper Contradictions & Open Debates**: Explicitly highlight where papers **disagree** (e.g., conflicting claims on scaling laws, accuracy-vs-latency trade-offs, benchmark validity, or adaptive attack robustness) — contradictions are the highest-yield source of CCF-A papers!
4. **3–5 Concrete, Publishable CS Research Gaps & Idea Blueprints**:
   For each recommended research gap, provide:
   - **Gap Statement & Root Cause** (grounded in ≥2 verified cited papers from the survey!)
   - **Proposed Mechanism Sketch & 48-Hour Falsification Kill Test** (`H1` vs `H0`)
   - **Preliminary 5-Dim Score** (`Significance / Novelty / Soundness / Feasibility / Defensibility`)
   - **Recommended Paper Archetype (`L1–L8`) & Calibrated Venue Ladder (`Tier S / A / B / C / ZH / 0`)** — query `scripts/venue_advisor.py --recommend --subfield <SF>` to attach real target venues!

---

## Phase 4 — Final Verification & Seamless Handoff to Full Paper Pipeline

Before delivering the final report to the user:
1. Verify **ZERO `[DEEP-READ]` / `[SYNTHESIZE]` / `[TODO]` placeholders** remain in `literature/deep_survey_report.md`.
2. Verify BibTeX hygiene via `python scripts/bib_citation_auditor.py` (or check `survey_refs.bib` integrity) and update `literature/evidence_ledger.json` with refined `l3_verified_claims` & MECE `taxonomy_cluster` labels.
3. Present the executive findings clearly and link to the saved report (`literature/deep_survey_report.md`), BibTeX (`literature/survey_refs.bib`), and ledger (`literature/evidence_ledger.json`).
4. **Bridge to Stage 1**: Ask the user which of the recommended Research Gaps / Idea Blueprints they want to lock into a formal **`research_contract.md` (`GATE 1`)** to begin end-to-end paper execution!

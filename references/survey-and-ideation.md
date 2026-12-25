# Broad & Deep Literature Survey, Ideation & Workspace Schemas

Use this playbook whenever the user supplies a **CS research direction, subfield, or topic** and asks for a **broad + deep literature survey and detailed research report** (standalone OR as Stage S1/S2 before drafting a paper).

> **Core Invariant (Zero-Hallucination Provenance)**: Every paper title, author list, year, venue, citation count, DOI/arXiv ID, and quantitative number in the report MUST come from real API retrieval (`scripts/survey.py`) or verified web/full-text inspection. Explicitly label each claim's reading depth: **`[VERIFIED-ABSTRACT]`** (verified from verbatim abstract) vs **`[VERIFIED-FULLTEXT]`** (verified from inspected arXiv LaTeX/PDF/web paper). Never upgrade an abstract skim into fabricated experimental details!

---

## Phase 0 — Survey Plan, Intent Preservation & Query Expansion

Before running any API calls, output a concise **Survey Execution Plan** (and log it in `work_plan.md` if inside a paper workspace):
- **Target Scope & Subfield**: Exact user topic + primary CS subfield (`SYS | NET | SEC | SEPL | DBDM | THEORY | GM | AI | HCI | CROSS`).
- **Query Strategy**: 1 core English query + 2–3 complementary expansion queries (`--queries "q1; q2; q3"`): canonical term, mechanism synonym, and survey/benchmark query (+ Chinese CCF T1/T2 search when targeting `Tier ZH`).
- **Quantitative Acceptance Targets**: Broad pool ≥ 30–60 deduplicated real papers, ≥ 20% Tier S/A/B coverage (where mature), 2-hop snowballing enabled, Top 10–15 deep mechanistic dossiers, 0 BibTeX syntax errors, 0 remaining `[DEEP-READ]`/`[SYNTHESIZE]` tags.
- **Risks & Fallbacks**: If narrow/emerging topic yields < 20 papers, broaden synonyms or lower `--since`; if abstracts lack numbers, upgrade top papers via web/arXiv full-text inspection (`[VERIFIED-FULLTEXT]`).

---

## Phase 1 — Broad Harvest & 2-Hop Snowballing (广度调研)

Run the zero-dependency multi-source engine to harvest 60–150 real papers across **OpenAlex (Seminal Cited + Recent SOTA + Relevance)**, **arXiv (`cs.*` recent + relevance)**, and **Crossref (IEEE/ACM/Springer/Elsevier)**, with **274-venue CCF/Tier prestige auto-tagging** and **2-hop citation snowballing**:

```bash
python scripts/survey.py \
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
- `literature/evidence_ledger.json` — L1/L2-verified entries directly compatible with `_checks/lit.py`.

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
   - **Recommended Paper Archetype (`L1–L8`) & Calibrated Venue Ladder (`Tier S / A / B / C / ZH / 0`)** — query `scripts/venues.py --recommend --subfield <SF>` to attach real target venues!

---

## Phase 4 — Post-Survey Evaluation Scorecard & Seamless Handoff

Before presenting the final report, run a mandatory **Post-Survey Quality Evaluation** (append to `evaluation_log.md` if inside a workspace, or include at the end of the reply):
1. **Completeness Check**: Verify **ZERO `[DEEP-READ]` / `[SYNTHESIZE]` / `[TODO]` placeholders** remain in `literature/deep_survey_report.md`.
2. **Deterministic Hygiene Check**: Audit `literature/survey_refs.bib` via `python scripts/_checks/bib.py` (0 errors) and update `literature/evidence_ledger.json` with refined `l3_verified_claims` & MECE `taxonomy_cluster` labels.
3. **Survey Evaluation Scorecard**: Report PRISMA funnel numbers, Tier `S/A/B` share, 2-hop snowball yield, `[VERIFIED-FULLTEXT]` vs `[VERIFIED-ABSTRACT]` ratio, 5-dim self-rating (`Coverage / Depth / MECE Clarity / Gap Actionability / Citation Integrity`), and any coverage blind spots (e.g., non-indexed industry tech reports or Chinese journals).
4. **Deliver & Bridge**: Present executive findings with links to `literature/deep_survey_report.md`, `literature/survey_refs.bib`, and `literature/evidence_ledger.json`, and list the top recommended Research Gaps ready to launch directly into `research_contract.md` if the user wants to write a paper.

---

## Part B · Stage 1–2 Ideation, Positioning & Systematic Literature Survey

Distilled from `HKUSTDial/Supervisor-Skills`, `microsoft/ResearchStudio (IdeaSpark)`, `Orchestra-Research/AI-Research-SKILLs`, `Imbad0202/academic-research-skills`, and `OpenNSWM-Lab/FAROS`.

---

## 1. Stage 1 — Ideation & Reviewer-Defensible Idea Card

### Rule 0: Preserve User Intent Verbatim
Record the user's original research prompt/direction verbatim in `idea_card.md` under `## Original User Query`. If the user specifies a paper, method, constraint, or preferred solution direction, explicitly resolve and read it; if you recommend departing from it, state **what changed and why** with concrete evidence. Never silently drift into a generic problem.

### Step 1.1: Structured Ideation Lenses (When Direction Is Broad)
Apply at most 2 lenses relevant to the subfield:
1. **Failure-Mode Diagnosis (Best for L1/L2/L4)**: Take the dominant SOTA baseline → find a specific regime where it breaks (long-horizon, OOD, tail latency, adversarial input, memory wall, low-resource) → isolate the *structural cause* (not a cosmetic tweak).
2. **Constraint Flip / Assumption Removal (Best for L1/L6)**: List the 3 strongest hidden assumptions of existing SOTA (e.g., i.i.d. data, synchronous communication, full fine-tuning, trusted server) → relax one assumption that matters in practice.
3. **Cross-Subfield Transfer (Combinatorial / Analogical)**: Import a mature principle from another CS subfield (e.g., PL type systems → LLM agent safety; DB query optimization → MoE routing; OS paging → KV-cache management).
4. **Measurement-First Discovery (Best for L3/L4/L7)**: Run a quick 1-day diagnostic probe on real traces/models → extract 2–3 surprising empirical observations ($O_1, O_2, O_3$) → let observations dictate the design.

### Step 1.2: 5-Dimensional "Higher / Faster / Stronger" Idea Evaluator
Score every candidate idea strictly from **1 to 5** on five dimensions and match against the target venue tier (`Tier S / A / B / C / ZH / 0`):

| Dimension | Core Question | Tier A/S Minimum | Tier B Minimum | Tier C / ZH-T2 |
| :--- | :--- | :--- | :--- | :--- |
| **1. Problem Significance & Tension** | Is there a concrete, painful, unresolved tension (not a manufactured strawman)? | ≥ 4 | ≥ 3 | ≥ 3 |
| **2. Core Mechanism Novelty (Delta)** | Strip away the method name & "novel": what exact operation, representation, assumption, or guarantee changed? | ≥ 4 | ≥ 3 | ≥ 2.5 |
| **3. Theoretical / Causal Soundness** | Is there a clear causal reason *why* this solves the bottleneck (not blind A+B patching)? | ≥ 4 | ≥ 3.5 | ≥ 3 |
| **4. Verifiability & Resource Feasibility** | Can the user actually run the decisive experiments & baselines within their compute/time budget? | ≥ 4 | ≥ 4 | ≥ 4 |
| **5. Defensibility vs Closest Prior Art** | If a reviewer names the closest 2024–2026 paper, can we state one sharp, checkable difference? | ≥ 4 | ≥ 3.5 | ≥ 3 |

- **Verdict Gate**:
  - **PASS**: Meets target tier thresholds → draft `research_contract.md` and proceed to **Human Gate 1**.
  - **PIVOT / REFINE**: Good problem but weak delta or infeasible compute → propose 2–3 concrete scope pivots or target-tier recalibrations (e.g., narrow to a strong specialized Tier B/ZH-T1 venue or L7 Benchmark/L4 Audit archetype).
  - **KILL / REFRAME**: Exact mechanism already published or unfalsifiable → stop immediately with citations to blocking prior art before wasting weeks of compute!

### Step 1.3: Mandatory Falsification Plan (Before Writing a Single Line of Main Code)
Every `idea_card.md` MUST contain a **Negative Control & Falsification Block**:
- **Primary Hypothesis ($H_1$)**: *"If mechanism $M$ resolves bottleneck $C$, then metric $Y$ improves by $\ge \delta$ on regime $R$ under equal resource budget $B$."*
- **Null / Alternative Explanation ($H_0$)**: What simpler explanation could produce the same gain (e.g., extra parameters, longer training, lucky hyperparameter tuning, data leakage)?
- **Cheapest Decisive Pilot (48-hour Kill Test)**: The smallest experiment that can *disprove* $H_1$ fast.

---

## 2. Stage 2 — Systematic CS Literature Survey & Evidence Ledger

> **Automated Broad + Deep Survey Engine**: For a full broad-and-deep survey report on any CS topic or direction (multi-source OpenAlex/arXiv/Crossref harvest, 2-hop citation snowballing, 274-venue CCF/Tier auto-tagging, Top-K deep dossiers, BibTeX & `evidence_ledger.json` generation), load [survey-and-ideation.md](./survey-and-ideation.md) and run `python scripts/survey.py --topic "<topic>" --subfield <SF> --snowball --out-dir ./literature`.

### Step 2.1: Multi-Source CS Search Matrix
Never rely on a single database or LLM memory. Query at least **3 complementary sources** for English CS papers (plus CNKI/Wanfang/CCF-ZH for Tier ZH):

| Source | Best For | Key API / Query Strategy |
| :--- | :--- | :--- |
| **DBLP** (`dblp.org`) | Canonical CS bibliographic metadata (exact venue, authors, pages, year) | Authoritative truth source for BibTeX hygiene; upgrades arXiv preprints to published venues |
| **arXiv** (`arxiv.org`, `cs.*`) | Bleeding-edge 2025–2026 preprints, LaTeX source inspection | Search by category (`cs.LG`, `cs.CV`, `cs.CL`, `cs.OS`, `cs.CR`, `cs.SE`, `cs.DB`, `cs.DC`, `cs.NI`, `cs.DS`, `cs.HC`) |
| **Semantic Scholar / OpenAlex** | Citation graphs, backward/forward snowballing, influential citations | Trace seminal papers forward (who cited them in 2024–2026?) and recent SOTA backward |
| **Venue Digital Libraries** | ACL Anthology, IEEE Xplore, ACM DL, USENIX, OpenReview, CVF, PMLR | Direct check of latest 2 years of target venue proceedings (mandatory for Reviewer Fit!) |
| **CNKI / Wanfang / CCF 中文期刊官网** | Tier ZH (`计算机学报`/`软件学报`/`计算机研究与发展`等) | Check domestic terminology conventions & recent 3-year papers in the exact target Chinese journal |

### Step 2.2: Search Protocol & Snowballing Discipline
1. **Define explicit search window & keywords**: Record query strings, date cutoff, inclusion/exclusion rules (essential for L8 Surveys and high-rigor Related Work).
2. **2-Hop Snowballing**: Start from 5–8 seed papers (including ≥2 from the last 18 months at your exact target venue) → inspect their Related Work (backward) and papers citing them (forward).
3. **Read Before Citing (Zero-Hallucination Rule)**: Never add a citation to `literature/evidence_ledger.json` unless you have verified:
   - Exact title, authors, venue, year, DOI / arXiv ID / DBLP key.
   - The **exact claim** the paper actually establishes, plus its **verbatim scope / limitation** (prevents L3 wrong-context citations!).

### Step 2.3: MECE Taxonomy & Positioning Matrix
Do NOT summarize papers chronologically ("In 2022 A did X. In 2023 B did Y."). Organize literature into a **MECE (Mutually Exclusive, Collectively Exhaustive)** taxonomy of 3–4 thematic axes, and build a **Positioning Table** (`literature/positioning.md`):

| Method / Work | Venue & Year | Core Mechanism | Assumption / Constraint | Resource / Scalability | Key Gap Addressed by Us |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Prior A | NeurIPS 2024 | ... | ... | ... | ... |
| Prior B | OSDI 2025 | ... | ... | ... | ... |
| **Ours** | **Target** | **...** | **...** | **...** | **Resolves G1 + G2** |

---

## 3. Human Gate 1 — Locking the Research Contract (`research_contract.md`)

Before launching expensive experiments or drafting prose, present to the user and get explicit sign-off on:
1. **Research Contract** (using `scripts/workspace.py`): Problem statement, core research tension, exact contribution claims ($C_1 \dots C_k$), target primary + stretch + backup venues, falsification pilot, compute budget, and acceptance criteria.
2. **Top-5 Closest Competitor Papers**: Confirmed real, with explicit differentiation lines.
3. **Paper Archetype (`L1–L8`) & Subfield Blueprint**: Locked so experiment metrics and section structure match venue expectations.

---

## Part C · Persistent Workspace Layout & Handoff Schemas

Adopted from `OpenNSWM-Lab/FAROS`, `WUBING2023/PaperSpine`, `WenyuChiou/ai-research-skills`, and `jin-s13/ai-research-writing-skill`. Storing all artifacts on disk ensures zero context loss across multi-week research sessions and lets deterministic Python validators audit every stage.

---

## 1. Standard Paper Project Directory Tree

Initialize cleanly with:
```bash
python scripts/workspace.py --dir ./my-cs-paper --title "Paper Title" --subfield AI --tier A --archetype L1 --lang en
```

Produces:
```text
<paper-project>/
├── paper_state.json                 # Single source of truth for stage, venue, gates & revision history
├── work_plan.md                     # Stage-by-stage execution roadmap, acceptance criteria & risk register
├── evaluation_log.md                # Auto-synced milestone evaluation ledger & 5-dim scorecards
├── research_contract.md             # Problem, claims, falsification pilot & target venues (GATE 1)
├── idea_card.md                     # Verbatim user query + 5-dim score + novelty delta + kill test
├── paper_story.md                   # 1-sentence claim, tension, handle, headline numbers
├── claim_evidence_map.md            # 1-to-1 Claim <-> Evidence traceability matrix
├── literature/
│   ├── search_protocol.md           # Databases queried, query strings, cutoff date, inclusion rules
│   ├── evidence_ledger.json         # Verified papers with L1/L2/L3 audit status & exact claim anchors
│   └── positioning.md               # MECE taxonomy & structured competitor comparison table
├── experiments/
│   ├── protocol.md                  # Baselines, datasets, ablations, resource units, statistical tests
│   ├── audit_report.md              # 4-layer experiment integrity audit report (GATE 2)
│   └── results/                     # Immutable raw JSON/CSV experiment logs (never hand-edited)
├── figures/
│   ├── figure_plan.md               # Strategic role, chart type, physical dimensions & caption drafts
│   ├── plot_*.py                    # Reproducible plotting scripts reading experiments/results/
│   └── out/                         # Vector PDF/SVG + 300-600 DPI PNG + grayscale QA previews
├── paper/
│   ├── main.tex                     # Master LaTeX entry (or manuscript.md for Word/Typst workflows)
│   ├── sections/                    # Modular section files (01_intro.tex .. 06_conclusion.tex)
│   ├── tables/                      # Generated LaTeX booktabs tables
│   └── refs.bib                     # DBLP/Crossref-verified BibTeX bibliography
├── reviews/
│   ├── audit_bundle.md              # Output of deterministic checker scripts + 7-mode & 7-check audits
│   ├── panel_review.md              # 5-seat adversarial peer review + AC Meta-Review + P0/P1/P2 roadmap
│   └── citation_audit.json          # Per-key L1/L2/L3 citation verification ledger
├── submission/
│   ├── cover_letter.md              # Journal/Nature cover letter (if applicable)
│   ├── anonymity_check.md           # Double-blind verification receipt
│   └── build_notes.md               # Exact LaTeX compile command, font check & page count
└── rebuttal/
    ├── reviews_raw.md               # Verbatim external reviewer comments
    └── rebuttal_matrix.md           # Mindset X -> Strategy Y -> Per-concern responses & diff log
```

---

## 2. Core JSON Schemas

### `paper_state.json`
```json
{
  "schema_version": "1.0",
  "project_title": "Working Paper Title",
  "created_at": "2026-12-05",
  "cs_subfield": "AI",
  "paper_archetype": "L1",
  "language": "en",
  "venue_plan": {
    "primary": {"name": "ICLR", "tier": "A", "type": "conference", "double_blind": true},
    "stretch": {"name": "NeurIPS", "tier": "S", "type": "conference", "double_blind": true},
    "backup": {"name": "EMNLP", "tier": "B", "type": "conference", "double_blind": true}
  },
  "current_stage": "S0",
  "gates_approved": {
    "gate_1_research_contract": false,
    "gate_2_experiment_integrity": false,
    "gate_3_draft_complete": false,
    "gate_4_pre_submission_audit": false,
    "gate_5_submission_or_rebuttal": false
  },
  "review_rounds_completed": 0,
  "history": []
}
```

### `literature/evidence_ledger.json`
```json
{
  "schema_version": "1.0",
  "search_cutoff": "2026-12-05",
  "entries": [
    {
      "bib_key": "vaswani2017attention",
      "title": "Attention Is All You Need",
      "authors": ["Ashish Vaswani", "..."],
      "year": 2017,
      "venue": "NeurIPS",
      "doi_or_arxiv": "1706.03762",
      "l1_exists": true,
      "l2_metadata_verified": true,
      "l3_verified_claims": [
        "Introduces scaled dot-product self-attention replacing recurrence in seq2seq translation."
      ],
      "scope_caveats": "Evaluated on WMT 2014 EN-DE and EN-FR translation benchmarks.",
      "taxonomy_cluster": "Core Architecture"
    }
  ]
}
```

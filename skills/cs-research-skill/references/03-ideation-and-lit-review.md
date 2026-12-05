# 03 · Stage 1–2: Ideation, Positioning & Systematic Literature Survey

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

> **Automated Broad + Deep Survey Engine**: For a full broad-and-deep survey report on any CS topic or direction (multi-source OpenAlex/arXiv/Crossref harvest, 2-hop citation snowballing, 272-venue CCF/Tier auto-tagging, Top-K deep dossiers, BibTeX & `evidence_ledger.json` generation), load [09-broad-deep-paper-survey.md](./09-broad-deep-paper-survey.md) and run `python scripts/deep_paper_survey.py --topic "<topic>" --subfield <SF> --snowball --out-dir ./literature`.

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
1. **Research Contract** (using `resources/templates/research_contract.md`): Problem statement, core research tension, exact contribution claims ($C_1 \dots C_k$), target primary + stretch + backup venues, falsification pilot, compute budget, and acceptance criteria.
2. **Top-5 Closest Competitor Papers**: Confirmed real, with explicit differentiation lines.
3. **Paper Archetype (`L1–L8`) & Subfield Blueprint**: Locked so experiment metrics and section structure match venue expectations.

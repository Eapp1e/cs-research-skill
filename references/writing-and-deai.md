# Storytelling, Anti-Defensive Drafting & 6-Layer De-AI Craft

Distilled from `Master-cai/Research-Paper-Writing-Skills` (Prof. Peng Sida), `gulucaptain/Best-Paper-Writing-Skill` (60 CVPR/ICCV/NeurIPS Award Papers), `Adkid-Zephyr/oral-paper-skill` (883 Oral Papers), `Adkid-Zephyr/anti-defensive-writing-Skill`, `AIScientists-Dev/academic-humanizer`, `Norman-bury/research-writing-skill`, and `jin-s13/ai-research-writing-skill`.

---

## 1. Story & Claim-Evidence Engineering (Before Writing Sentence 1)

Never draft prose straight from raw notes. First lock two compact files:
1. **`paper_story.md`**:
   - **One-Sentence Claim**: `We show that [method/system/finding] [achieves X] [under condition Y], because [mechanism/cause Z].`
   - **Research Tension**: What specific, concrete bottleneck or unmet requirement makes this worth solving? (Never invent a fake weakness in prior work.)
   - **Contribution Delta (Buzzword-Free)**: Delete the method acronym and the word *"novel"*—what exact operation, representation, assumption, guarantee, or enabled capability changed?
   - **Short Memorable Handle**: A 2–4 word conceptual handle reviewers will remember in the AC meeting (e.g., *paged attention*, *speculative decoding*, *differential privacy accounting*).
   - **Headline Numbers (1–3 max)**: Exact, verified numbers carrying the story.
2. **`claim_evidence_map.md`**:
   Every claim in Abstract / Intro / Conclusion mapped 1-to-1:
   `Claim ID | Exact Claim Text | Section | Evidence Source (Log/Table/Fig/Proof/Cite) | Status (VERIFIED / TODO)`

> **Zero-Fabrication Rule**: If any table cell, baseline number, runtime, or citation is not yet verified in workspace files, insert `[TODO: verify ...]` (Markdown) or `\TODO{verify ...}` (LaTeX). Never guess or extrapolate.

---

## 2. Section-by-Section Drafting Discipline

### Abstract (150–250 words EN / 300–500字 CN)
5 crisp moves (zero undefined acronyms, zero citations unless required by venue, zero implementation trivia):
1. **Context & Concrete Tension** (1–2 sentences): Why the problem matters + the exact bottleneck in dominant approaches and its *cause*.
2. **Core Idea / Thesis** (1 sentence): The key observation or design principle from which the method follows.
3. **Concrete Mechanism** (1–2 sentences): How the method works at a conceptual level (not hyperparameter dumps).
4. **Verified Headline Evidence** (1–2 sentences): 1–3 strongest quantitative results with conditions/comparators attached.
5. **Bounded Takeaway / Availability** (1 sentence): What this unlocks (plus artifact/code note if applicable).

### Introduction (6-Paragraph Flowchart — Supervisor-Skills + Award Paper Profile)
- **P1 — Territory & Importance**: Anchor the problem crisply; skip generic *"In recent years, X has achieved remarkable success..."* openers!
- **P2 — Dominant Prior Work & Concrete Gap**: Credit specific prior approaches accurately, then pinpoint the exact failure mode/bottleneck and *why* it occurs (often illustrated via **Figure 1**).
- **P3 — Key Insight**: State the single unifying observation or design shift that resolves the cause of the gap.
- **P4 — Our Approach (Need → Mechanism → Property)**: Briefly explain the core components and why each is necessary; name the closest prior work and state **one checkable difference**.
- **P5 — Headline Evaluation Summary**: Key experimental or theoretical evidence backing the claim (conditions next to conclusions!).
- **P6 — Numbered Contributions (3–4 bullets)**: Each bullet is concrete, testable, and cross-referenced (`§3`, `§4.2`, `Table 2`). Do NOT list "we wrote a paper" or "we conducted extensive experiments" as a contribution!

### Method / Design
- Open with **Problem Formulation** (exact notation table; define every symbol before use) and an **Overview Diagram (Figure 2)**.
- Present every module as **Need (which bottleneck it solves) → Mechanism (exact math/algorithm) → Property (complexity, guarantee, or design trade-off)**.
- For Systems/SE/Security papers, explicitly explain **design alternatives considered and why rejected**.
- Ensure 1-to-1 consistency between equations, pseudocode (`algorithm2e`), and actual code.

### Experiments / Evaluation
- Organize by **Research Questions (RQ1–RQn)** or **Claims (C1–Ck)**, NOT chronological lab history.
- Start each subsection with its **hypothesis/question**, present exact numbers & deltas, explain *why* the result happened (connecting back to the mechanism), and end with a crisp **takeaway sentence**.
- **Keep Conditions Beside Conclusions**: Never drop the model family, dataset scale, hardware class, resource unit, or guarantee regime that makes the number meaningful.

### Related Work
- Group by **conceptual methodology / taxonomy** (3–4 themes), never a chronological paper-by-paper summary.
- End every thematic paragraph with a **1–2 sentence positioning contrast** explaining exactly how our work differs from that cluster.

### Limitations & Conclusion
- **Limitations**: Honest, concrete, bounded (belongs in its dedicated section—NOT sprinkled defensively throughout Abstract and Intro!). State scope boundaries cleanly without melodramatic self-deprecation.
- **Conclusion**: 3–5 concise sentences reinforcing the memory anchors (problem resolved, core mechanism, headline proof, broader implication). **No new numbers, no sudden self-negation in the last sentence.**

---

## 3. Peng Sida Paragraph Discipline & Reverse Outlining

Run this audit on **every drafted section**:
1. **One Message Per Paragraph**: Can each paragraph be summarized in one crisp bullet? If it argues two things, split it.
2. **Topic Sentence First**: Sentence 1 states the paragraph's takeaway; remaining sentences supply mechanism, contrast, or evidence.
3. **Self-Contained Nouns**: Avoid ambiguous pronouns (*"this", "it", "they"*) across sentence boundaries—name the specific noun (*"this caching policy"*, *"the surrogate loss"*).
4. **Explicit Sentence-to-Sentence Flow**: Every sentence connects to the previous via clear **cause, contrast, refinement, consequence, or example**.
5. **Reverse Outlining**: Extract ONLY the first sentence of every paragraph in the section. Read those sentences sequentially. Do they form a complete, airtight argument? If any topic sentence breaks the chain or repeats another, restructure before polishing prose.

---

## 4. Anti-Defensive Writing (The Press-Release Principle / 发布会原则)

LLMs default to **defensive writing**—apologizing, hedging, narrating failed lab detours, and handing knives to reviewers. Enforce these rules:

| Defensive Anti-Pattern (FORBIDDEN) | Press-Release Academic Replacement (USE THIS) |
| :--- | :--- |
| *"Although our method improves accuracy on two in-domain datasets, we must admit we have not tested cross-domain transfer, so results should be interpreted with caution."* | *"Our method improves in-domain accuracy across both benchmarks (+3.4% and +2.9%); cross-domain generalization remains outside this study's scope (Section 6)."* |
| *"We first tried A, which failed, then tried B, and finally settled on C."* (Work-log narration) | *"Directly optimizing A causes gradient collapse under [condition]; formulating the objective via C eliminates this instability."* |
| *"Unfortunately, our latency still lags behind Baseline X by 12%..."* (Competing on the wrong battlefield) | Reframe the primary comparison around the verified Pareto frontier / accuracy-at-equal-cost regime where your advantage holds, while reporting latency transparently in the table. |
| Self-weakening CN/EN cues: `遗憾的是`, `效果有限`, `仍明显落后`, `存在严重不足`, `unfortunately`, `admittedly limited`, `falls significantly short` | Replace with objective, neutral scope/trade-off statements grounded in numbers. |

**Decision Ladder for Unfavorable / Mixed Results** (never fabricate or hide required metrics!):
1. Remove results irrelevant to the core thesis (or move secondary diagnostics to Appendix).
2. Tighten the claim scope so claims match verified evidence 100%.
3. Evaluate on the dimension that truly reflects the problem's real constraint (e.g., tail latency P99 vs mean, accuracy per GPU-hour vs unconstrained accuracy).
4. Explain legitimate trade-offs mechanistically (why gain in X trades off Y).
5. Only discuss limitations prominently in the dedicated **Limitations / Threats to Validity** section.

---

## 5. 6-Layer Academic Humanizer (EN + CN De-AI Without Losing Rigor)

> **Preservation Mandate (Non-Negotiable)**: De-AI polishing **NEVER** deletes technical qualifiers, dataset specs, sample sizes, statistical tests, boundary conditions, citations, or exact numbers. Never sacrifice scholarly precision to sound "casual" or "short".

### English Academic Tells to Strip (Checked by `scripts/_checks/draft.py`)
1. **Cliché Openers**: *"In recent years..."*, *"With the rapid development of..."*, *"In the era of big data / large language models..."* → Start immediately with the concrete technical problem.
2. **AI Lexicon Overuse**: `delve`, `underscore`, `tapestry`, `testament`, `pivotal`, `paramount`, `realm`, `landscape` (abstract), `foster`, `showcase`, `seamless`, `intricate`, `holistic`, `synergy`, `game-changer`, `revolutionize`, `paves the way`, `sheds light on`, `bridges the gap`, `cutting-edge`.
3. **Over-Claiming Verbs**: Empirical results **show / indicate / reduce / improve / achieve**—they do NOT **prove / guarantee / confirm universally** (reserve *prove* for mathematical theorems!). Never write *"significantly improves"* without an explicit statistical test and $p$-value / CI.
4. **Empty Intensifiers & Novelty Padding**: Replace *"extensive/comprehensive/thorough experiments on a wide range of datasets"* with *"evaluations on four benchmarks (A, B, C, D)"*. Use *"novel"* at most **once** in the entire paper; cut *"to the best of our knowledge"* and *"for the first time"* unless strictly factual and necessary.
5. **Syntactic AI Signatures**:
   - **Superficial participial tails**: `..., thereby enabling ...`, `..., highlighting its effectiveness`, `..., making it suitable for ...` (award papers keep these < 8% of sentences; raw LLM prose hits 50–70%!). Recast with direct causal clauses (`because`, `which`, `by`).
   - **Em-dash (`—`) spam**: Remove or replace with commas, colons, parentheses, or split into two cleaner sentences (mean sentence length target: **18–24 words**).
   - **Rule-of-three padding** & **synonym cycling** (calling the same module "the encoder", "the feature extractor", and "the representation engine" in 3 consecutive sentences—pick ONE consistent term!).
   - **Copula avoidance**: *"serves as"* → *"is"*; *"exhibits the capability to"* → *"can"*.

### Chinese Academic Tells to Strip (Tier ZH Papers)
1. **空壳开篇与套话**：「近年来，随着人工智能技术的飞速发展……」「综上所述，本文提出了一种全新的、开创性的……」「值得注意的是」「需要指出的是」「显而易见的是」「必须强调的是」。
2. **机械连接词堆砌**：连续段落机械使用「首先……其次……再次……此外……另外……最后……总之……」，改为依靠**内在因果与递进语义**自然衔接，正文优先连续学术段落，避免项目符号列表堆砌。
3. **翻译腔与冗余虚词**：过度使用「进行了……的分析」「实现了……的提升」「具有重要的理论意义和广阔的应用前景」→ 改为直接动词表达（如「分析了……」「将吞吐量提升 18.4%」）。
4. **保留原则**：去 AI 化绝不删减实验对象、数据口径、样本量、前置假设、公式符号与结论边界；确保中文术语全篇统一（首次出现可附英文全称与缩写，后文保持一致）。

---

## 6. The Rhetoric Layer & Author Style Calibration

Eliminate "technically complete yet rhetorically flat" drafts using structured section rhetoric + positive style fingerprinting:

1. **Author / Target-Venue Style Calibration (`--calibrate-style`)**:
   - Before drafting or polishing, run `python scripts/_checks/draft.py <ref_paper_or_dir> --calibrate-style --style-out style_profile.json` on 1–3 of the user's prior papers or target-venue Best Papers.
   - Match the extracted `sentence_length` (mean & IQR), `active_first_person_we_pct`, `passive_voice_pct`, `top_technical_verbs`, and `section_word_budgets` instead of defaulting to generic LLM rhythm.
2. **Section-Level Rhetoric Blueprints**:
   - **Abstract (Selected by Contribution Count)**: *Single core mechanism* → `Context (1s) → Bottleneck (1s) → Key Mechanism (1–2s) → Quantified Headline Evidence (1–2s)`; *Multi-part system/framework* → `Problem (1s) → Root Cause (1s) → Unified Design + 2–3 Modules (2s) → End-to-End & Ablation Gain (1–2s)`.
   - **Introduction Challenge Chain**: Never state vague limitations (*"existing methods are inefficient"*). Always formulate **`Technical Challenge = Observable Limitation + Underlying Root Cause`**, then connect each challenge 1-to-1 to a design module and a numbered contribution.
   - **Method Module Triad**: Present every core algorithmic or system component in 3 explicit beats: **(1) Concrete Design** (math/algorithm/architecture) → **(2) Why This Design (Motivation over Naive Alternative)** → **(3) Concrete Technical Advantage** (complexity, invariance, or bottleneck removed).
   - **Related Work Synthesis-Before-Contrast**: Group by MECE technical paradigm. Open every paragraph with a **thematic synthesis sentence** (never a `[CITATION-DUMP]` where ≥3 sentences start directly with `Author et al.` / `\cite{}`), then contrast our mechanism sharply in the closing sentence.
3. **LaTeX Table Discipline (`table_lint`)**: Always use `booktabs` (`\toprule / \midrule / \bottomrule`), **zero vertical rules `|`**, place table `\caption` **ABOVE** `\begin{tabular}` (figure captions **BELOW**), and verify column counts via `scripts/_checks/draft.py`.

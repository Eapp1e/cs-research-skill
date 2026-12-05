# 02 · CS Subfield Paradigms & 8 Paper Archetypes

Different CS subfields and paper archetypes have **incompatible review criteria**. Never force a Systems paper into an ML template, or a Theory paper into an empirical ablation mold. Identify **(A) CS Subfield** and **(B) Paper Archetype (`L1–L8`)** before drafting.

---

## Part A: The 8 CS Paper Archetypes (`L1–L8`)

Distilled from top-venue award papers and Oral corpora (Best-Paper-Writing-Skill + Oral-Paper-Skill + Supervisor-Skills):

| ID | Archetype | Core Thesis Formula | Mandatory Proof / Evidence | Fatal Mistake to Avoid |
| :--- | :--- | :--- | :--- | :--- |
| **L1** | **Method / Algorithm Improvement** | Existing $A$ suffers bottleneck $G$ because of cause $C$; our mechanism $M$ resolves $C$, yielding gain $\Delta$ under fair budget $B$. | Strong SOTA baselines + component ablations + cost/compute parity + sensitivity/failure analysis. | "A+B patching" without causal explanation of *why* it works; unfair compute budget. |
| **L2** | **New System / Capability** | System $X$ is better for workload $Y$ in environment $Z$ (Irene Zhang formula) via architecture $A$. | Prototype implementation (LOC, real deployment/trace), E2E throughput/latency/P99, microbenchmarks, scalability, design-alternative discussion. | Toy simulation only; omitting system overhead or tail latency; not discussing design alternatives. |
| **L3** | **Empirical Finding / Scaling Law** | Systematic study across axis $D$ reveals non-obvious phenomenon/law $P$ that revises prior belief $B$. | Large controlled experimental matrix, statistical confidence intervals, negative controls, ruling out confounders, actionable takeaway. | Cherry-picked cases; claiming causality from purely correlational plots. |
| **L4** | **Measurement / Security Audit** | Large-scale measurement or threat analysis exposes real-world vulnerability/bottleneck $V$ with severity $S$; mitigation $M$ bounds risk. | Reproducible measurement pipeline, ethical/IRB & responsible disclosure, ground-truth validation, longitudinal or broad coverage. | Unverified scraping artifacts; unethical active probing; no remediation guidance. |
| **L5** | **Mechanism / Interpretability** | Phenomenon $P$ arises from internal mechanism $M$, demonstrated by causal intervention $I$. | Causal interventions (patching/ablation/counterfactuals), not just post-hoc correlation; transfer tests across models/tasks. | Confusing attention/saliency correlation with causal mechanism. |
| **L6** | **Theory / Formal Analysis** | For problem $\Pi$ under model $\mathcal{M}$, we prove upper bound $U$ (algorithm) and/or matching lower bound $L$ closing gap $G$. | Formal definitions, proof roadmap/intuition before lemmas, tight parameter dependence, clear comparison table of prior bounds. | Burying assumptions in Appendix; unreadable proof dump with no intuition. |
| **L7** | **Benchmark / Dataset / Resource** | Existing benchmarks miss capability/regime $R$; our resource $D$ enables evaluation/research $E$ with verified quality $Q$. | Construction protocol, decontamination/bias audit, inter-annotator agreement, Datasheet/Croissant metadata, baseline leaderboard, license & maintenance plan. | Dumping raw data without showing what new scientific finding or failure mode it reveals. |
| **L8** | **Survey / SoK (Systematization of Knowledge)** | Fragmented literature on $T$ lacks unifying lens; our taxonomy $\mathcal{T}$ organizes $N$ works, exposes blind spots, and defines open challenges. | Transparent search protocol (PRISMA / venue scope / cutoff date), MECE taxonomy, structured comparison tables, concrete open research agenda (not mere paper summaries). | Laundry-list bibliography ("A did X. B did Y.") with zero synthesis or critique. |

---

## Part B: Subfield-Specific Blueprints & Reviewer Checklists (All 10 CS Subfields)

### 1. Systems & Architecture (`SYS`: OSDI / SOSP / ASPLOS / ISCA / EuroSys / TPDS)
- **Standard 12-Page Budget**: Abstract (~0.25p, 5 sentences, zero undefined terms) · §1 Intro (1.5–2p: Problem → Gaps G1–Gn → Thesis → Numbered Contributions with § refs) · §2 Background & Motivation (1–1.5p: Define-before-use + Production Observations O1–O3) · §3 Design (3–4p: Architecture diagram first → Module details + *alternatives considered for every design choice* → Trade-offs) · §4 Implementation (0.5–1p: Language, LOC, kernel/hardware integration) · §5 Evaluation (3–4p: Setup → E2E → Microbenchmarks/Ablations → Scalability → Overhead) · §6 Related Work (1p: grouped by methodology) · §7 Conclusion (0.5p).
- **Irene Zhang Three-Statement Rule**: State every evaluation takeaway 3 times—(1) hypothesis opening the subsection, (2) figure caption takeaway, (3) closing quantitative verdict.
- **Reviewer Killers**: Missing tail latency (P95/P99/P99.9), ignoring memory/CPU/network overhead, weak baselines (unoptimized single-thread code), no failure/recovery analysis, lack of Artifact Evaluation readiness.

### 2. Computer Networks (`NET`: SIGCOMM / NSDI / INFOCOM / MobiCom / TON)
- **Must-Haves**: Real-world packet/flow traces or testbed deployment (P4/DPDK/eBPF/ns-3 + physical testbed), fairness (Jain's index), convergence time, bufferbloat/loss/jitter under diverse RTT & bottleneck links, deployability (incremental deployment without flag-day upgrades).
- **Reviewer Killers**: Simulation-only evaluation without real-trace validation; ignoring TCP friendliness or cross-traffic coexistence; unrealistic centralized oracle assumptions.

### 3. Security & Privacy (`SEC`: IEEE S&P / CCS / USENIX Security / NDSS / TIFS / TDSC)
- **Mandatory Sections**:
  1. **Threat Model**: Explicitly specify Adversary Goals, Knowledge (white/gray/black-box), Capabilities (budget, access, queries), and Trust Assumptions (TCB).
  2. **Security Analysis**: Formal proof (UC / game-based / differential privacy $(\varepsilon,\delta)$ accounting) OR rigorous attack-surface analysis covering adaptive adversaries.
  3. **Ethics & Responsible Disclosure**: Institutional IRB / coordinated vulnerability disclosure timeline (90-day standard) / benign testing isolation.
  4. **Performance & Usability Overhead**: Latency, throughput, false positive/negative rates (ROC/AUC at low FPR like $10^{-3}$), deployment friction.
- **Reviewer Killers**: Non-adaptive attacker evaluation ("security by obscurity"), vague threat model, unethical live exploitation, missing adaptive bypass testing (Carlini-style sanity checks for ML security).

### 4. Software Engineering & Programming Languages (`SEPL`: ICSE / FSE / ASE / PLDI / POPL / OOPSLA / TSE)
- **SE Mandatory Structure**: Explicit Research Questions (**RQ1–RQn**) driving §Evaluation; benchmark selection criteria; **Threats to Validity** subsection explicitly covering all 4 pillars:
  - *Internal validity* (implementation bugs, data leakage, random seeds, prompt sensitivity)
  - *External validity* (project languages, repository sizes, domain transfer)
  - *Construct validity* (metric appropriateness, pass@k vs functional equivalence)
  - *Conclusion validity* (statistical tests: Wilcoxon/Mann-Whitney U + Cliff's delta / Vargha-Delaney $\hat{A}_{12}$ effect size).
- **PL Mandatory Structure**: Formal syntax & operational semantics (inference rules), type system / soundness (progress & preservation) or mechanized proofs (Coq/Lean/Isabelle), compiler pass complexity, benchmark suite (SPEC/DaCapo/real-world crates).
- **Artifact Badges**: Target ACM *Artifacts Available*, *Functional*, and *Reusable* badges from day one.

### 5. Databases, Data Mining & IR (`DBDM`: SIGMOD / VLDB / KDD / SIGIR / WWW / TKDE)
- **DB Systems (SIGMOD/VLDB/ICDE)**: Formal data/query semantics, cost model & complexity analysis, standard benchmarks (TPC-H, TPC-DS, TPC-C, JOB, YCSB, Ann-Benchmarks) + real datasets, memory footprint, index build time vs query latency Pareto curves.
- **Data Mining / IR (KDD/SIGIR/WWW)**: Clear problem formulation, scalability to industrial graph/corpus scale, statistically significant NDCG/MRR/Recall@K/AUC improvements, **online A/B test or production deployment insights** (huge plus for KDD Applied Data Science / WWW Industry tracks), cold-start & long-tail analysis.

### 6. Theory & Algorithms (`THEORY`: STOC / FOCS / SODA / LICS / JACM)
- **Mandatory Structure**:
  1. Clean informal statement of main theorems in §1 (plus a comparison table of all prior upper/lower bounds with parameters $n, m, d, \varepsilon, \delta$).
  2. **Technical Overview / Proof Roadmap** (§2, 1.5–3 pages): Explain the core bottleneck, why naive attempts fail, and the exact proof intuition before a single dense lemma.
  3. Self-contained Preliminaries (exact notation table), Modular Lemmas → Main Theorem, Deferred technical proofs clearly cross-referenced in Appendix.
- **Reviewer Killers**: Unstated hidden polylog/constant dependencies, edge cases skipped with "it is easy to see", mismatch between informal theorem in Intro and formal theorem in §4.

### 7. Graphics, Visualization & Multimedia (`GM`: SIGGRAPH / IEEE VIS / ACM MM / TOG / TVCG / TIP)
- **Graphics / Vision-Graphics**: High-res visual teaser on Page 1, visual side-by-side zoom-in insets (error maps/PSNR/SSIM/LPIPS), real-time frame rate / memory breakdown, geometry/lighting/physical plausibility checks, supplementary video!
- **Visualization (VIS/TVCG)**: Munzner's Nested Model (domain problem → abstraction → visual encoding → algorithm), case studies with domain experts, controlled user study.
- **Multimedia (ACM MM / TMM / TCSVT)**: Cross-modal alignment, temporal consistency, compression/bitrate-distortion curves (BD-Rate, BD-PSNR), subjective MOS user ratings.

### 8. AI, ML, CV, NLP & Robotics (`AI`: NeurIPS / ICML / ICLR / CVPR / ACL / EMNLP / AAAI / CoRL / TPAMI)
- **Standard 8–9 Page Conference Budget**: Abstract (150–250 words) · §1 Intro (1–1.5p + Page-1 Teaser/Motivation Figure) · §2 Related Work (0.75–1p, or placed before Conclusion) · §3 Preliminaries & Method (2–2.5p + Overview Figure + Algorithm box) · §4 Experiments (3–3.5p: Setup → Main Table → Ablations → Efficiency/Compute → Qualitative/Error Analysis) · §5 Limitations & Conclusion (0.5p).
- **Mandatory 2026 Hygiene**: Multi-seed variance / confidence intervals, exact compute accounting (GPU-hours, FLOPs, tokens, active params—never conflate them!), data contamination check for LLM evals, explicit **Limitations** section (mandatory at ACL/EMNLP/NeurIPS), Reproducibility Checklist & Broader Impact/Ethics statement.
- **Robotics (CoRL/RSS/ICRA/IROS)**: Sim-to-real transfer, real-robot rollout success rates over ≥10–20 trials per task, hardware specs, safety/failure recovery, supplementary uncut robot videos!

### 9) Human-Computer Interaction (`HCI`: CHI / UIST / CSCW / IMWUT / TOCHI)
- **Mandatory Structure**: Research Questions, Formative / Need-finding Study (if design paper), System Design informed by design goals (DG1–DGk), **User Study** (IRB approval, recruitment, demographics, power/sample-size justification, counterbalanced within/between-subjects design, mixed-effects/ANOVA/non-parametric stats + qualitative thematic/grounded-theory coding with participant quotes `P1–Pn`), Design Implications, Limitations & Ethical Reflection.
- **Reviewer Killers**: Convenience sample of 5 lab mates without disclosure, p-hacking, reporting qualitative quotes without rigorous coding methodology, ignoring accessibility/privacy.

### 10) Interdisciplinary & Chinese CS Journals (`CROSS` / `Tier ZH`)
- **Nature/Science CS Sub-journals (NMI / NCS / NC)**: Start with *broad scientific problem* (accessible to non-CS scientists!), **Results before Methods** (typical Nature order: Abstract → Introduction → Results → Discussion → Methods), ultra-polished multi-panel vector figures, external/independent validation cohort, full Data & Code Availability statements (Zenodo DOI).
- **Chinese T1–T3 Journals (`Tier ZH`)**: Structured Chinese Abstract (目的/问题—方法—结果—结论, 300–500字) + matched English Abstract, comprehensive domestic + international literature review, explicit algorithmic complexity & theorem proofs (heavily valued by《计算机学报》《软件学报》), GB/T 7714 references, bilingual figure/table titles, clear engineering/national-need significance without empty slogans.

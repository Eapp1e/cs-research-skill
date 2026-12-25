# Computer Science Venues & Subfield Blueprints

> **Verification Rule (Last Verified: 2026-12-25)**: Aligned with **CCF 7th Edition** (released 2026-03-31: ICLR → CCF-A, TMM & Bioinformatics & HPDC → CCF-A, IJCAI → CCF-B, USENIX ATC transitioned to **ACM SIGOPS ATC** in 2026), **ICORE 2026**, **CCF 《计算领域高质量科技期刊分级目录（2025）》** (T1–T3), and **CAS 2025/2026 Partition & Early Warning List** (`ewl.fenqubiao.com`). Always double-check current-year CFP page limits, SCIE active status, and institutional catalogs before submitting.

Use `python scripts/venues.py` (backed by [`../data/cs_venues_db.json`](../data/cs_venues_db.json)) to filter 274 curated CS venues by subfield, tier (`S,A`), CCF rank, turnaround months, deadline month, double-blind policy, or generate personalized Stretch/Primary/Backup ladders via `--recommend`, `--cascade`, and `--timeline`.

---

## 1. The 6-Tier CS Prestige & Difficulty Spectrum

| Tier | Typical Classification | Acceptance / Selectivity | Turnaround | Expected Contribution Bar | Best Fit Researcher Profile |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Tier S** | *Nature/Science* CS sub-journals (*Nature Machine Intelligence*, *Nature Computational Science*, *Nature Communications*, *Science Robotics*), JACM, ACM CSUR, IEEE ComST, Best-Paper-level CCF-A | 5%–18% | 6–14 mo (journals) / 3–4 mo (conf) | Paradigm shift, broad cross-field significance, airtight multi-domain validation, open artifact/data | Major lab milestone, PhD capstone, transformative systems/models/surveys |
| **Tier A** | CCF-A / CORE A* / CAS Q1 Top + ultra-hot selective venues (COLM, MLSys, CoRL, TMLR-featured) | 12%–26% | 3–4 mo (conf) / 5–10 mo (IEEE/ACM Trans) | Clear novel mechanism or deep empirical/theoretical insight, strong SOTA baselines, thorough ablations, high polish | PhD core publications, faculty tenure/grant milestones, research labs |
| **Tier B** | CCF-B / CORE A / CAS Q1–Q2 / JCR Q1–Q2 | 18%–35% | 3–4 mo (conf) / 3–8 mo (journals) | Solid technical innovation, meaningful domain improvement or well-scoped systematic study, rigorous evaluation | MS/PhD solid publications, fast-turnaround top-tier alternatives, strong specialized venues |
| **Tier C** | CCF-C / CORE B–C / CAS Q3–Q4 / JCR Q2–Q4 / SCI-E & EI | 30%–55% | 2–3 mo (conf) / 2–6 mo (journals) | Clean incremental method, solid engineering application, domain transfer, or benchmark validation | Undergrad/MS graduation papers, early-stage research validation, applied industry R&D |
| **Tier ZH** | CCF 中文科技期刊分级 **T1 / T2 / T3** (CSCD / 中文核心) | T1: 10%–20%; T2: 20%–35%; T3: 35%–55% | 3–9 mo | T1: 严谨中文学术规范、深厚理论/系统工作（常与 CCF-A/B 对标）；T2/T3: 清晰技术方案与充分中文实验验证 | 国内硕博毕业、基金结题、中文学术界影响力、本土工程与安全/系统研究 |
| **Tier 0** | arXiv (`cs.*`), Top-Conf Workshops, Findings/Short/Demo/Reproducibility Tracks, EI Entry Conf | Workshop/Short: 30%–65%; arXiv: moderation | Days–8 wk | Early breakthrough ideas, negative results, tooling/demos, work-in-progress needing rapid timestamp & community feedback | Claiming priority (arXiv), testing risky ideas, undergrad first paper, pre-CCF-A feedback loop |

---

## 2. All 10 Mainstream CS Subfields: Tiered Venue Map

### 1) Computer Architecture, Parallel/Distributed & Storage Systems (`SYS`)
- **Tier S / A (CCF-A / CORE A*)**:
  - *Conferences*: **SOSP**, **OSDI**, **ISCA**, **MICRO**, **HPCA**, **ASPLOS**, **SC**, **PPoPP**, **FAST**, **DAC**, **EuroSys**, **ACM SIGOPS ATC** (transitioned from USENIX ATC in 2026, CCF-A), **HPDC** (CCF-A 7th Ed.), **MLSys** (emerging top AI-Systems).
  - *Journals*: **ACM TOCS**, **ACM TOS**, **IEEE TC**, **IEEE TPDS**, **IEEE TCAD**, **ACM TACO**.
- **Tier B (CCF-B / CORE A / CAS Q1–Q2)**:
  - *Conferences*: **SoCC**, **SPAA**, **PODC**, **FPGA**, **CGO**, **DATE**, **Hot Chips**, **CLUSTER**, **ICCD**, **ICCAD**, **ICDCS**, **IPDPS**, **ICS**, **PACT**, **VEE**, **MSST**, **SYSTOR**, **RTSS**, **SIGMETRICS**.
  - *Journals*: **JPDC**, **IEEE Trans. Cloud Computing (TCC)**, **FGCS**, **IEEE TVLSI**, **ACM TECS**, **ParCo**.
- **Tier C (CCF-C / CORE B–C / SCI Q3–Q4)**:
  - *Conferences*: **ICPP**, **Euro-Par**, **CCGrid**, **CF**, **ISLPED**, **NAS**, **NPC**, **ICA3PP**, **HPCC**, **ICPADS**.
  - *Journals*: **Journal of Supercomputing**, **Cluster Computing**, **Concurrency and Computation (CCPE)**, **JSA**, **Design Automation for Embedded Systems**.

### 2) Computer Networks (`NET`)
- **Tier S / A (CCF-A / CORE A*)**:
  - *Conferences*: **SIGCOMM**, **MobiCom**, **INFOCOM**, **NSDI**.
  - *Journals*: **IEEE JSAC**, **IEEE TMC**, **IEEE/ACM TON**.
- **Tier B (CCF-B / CORE A / CAS Q1–Q2)**:
  - *Conferences*: **SenSys**, **CoNEXT**, **SECON**, **IPSN**, **MobiSys**, **ICNP**, **MobiHoc**, **NOSSDAV**, **IWQoS**, **IMC**.
  - *Journals*: **IEEE TWC**, **IEEE TCOM**, **IEEE IoT-J** (CAS Q1 Top), **ACM TOIT**, **ACM TOMM**, **Computer Networks**, **IEEE TNSM**, **IEEE TVT**.
- **Tier C (CCF-C / CORE B–C / SCI Q3–Q4)**:
  - *Conferences*: **ICC**, **GLOBECOM**, **WCNC**, **PIMRC**, **MSWiM**, **LCN**, **PAM**, **HotNets**, **ANCS**, **WASA**.
  - *Journals*: **Computer Communications**, **Ad Hoc Networks**, **Wireless Networks**, **IEEE Systems Journal**, **IEEE Access**, **Sensors**.

### 3) Network & Information Security / Privacy (`SEC`)
- **Tier S / A (CCF-A / CORE A*)**:
  - *Conferences*: **IEEE S&P (Oakland)**, **ACM CCS**, **USENIX Security**, **NDSS**, **CRYPTO**, **EUROCRYPT**.
  - *Journals*: **IEEE TDSC**, **IEEE TIFS**, **Journal of Cryptology**.
- **Tier B (CCF-B / CORE A / CAS Q1–Q2)**:
  - *Conferences*: **ACSAC**, **ASIACRYPT**, **ESORICS**, **FSE (Crypto)**, **CSFW/CSF**, **SRDS**, **CHES**, **DSN**, **RAID**, **PKC**, **TCC**, **PETS (PoPETs)**, **WiSec**.
  - *Journals*: **ACM TOPS**, **Computers & Security**, **Designs, Codes and Cryptography**, **JCS**.
- **Tier C (CCF-C / CORE B–C / SCI Q3–Q4)**:
  - *Conferences*: **ASIACCS**, **ACNS**, **DIMVA**, **SEC (IFIP)**, **TrustCom**, **ICICS**, **SecureComm**, **CNS**, **SACMAT**, **FC**.
  - *Journals*: **IET Information Security**, **Cybersecurity** (SpringerOpen, CCF-2025 T1), **Journal of Information Security and Applications (JISA)**. *(Note: avoid SCIE-delisted former Hindawi titles such as Security and Communication Networks.)*

### 4) Software Engineering, System Software & Programming Languages (`SEPL`)
- **Tier S / A (CCF-A / CORE A*)**:
  - *Conferences*: **ICSE**, **FSE (ACM SIGSOFT)**, **ASE**, **ISSTA**, **PLDI**, **POPL**, **OOPSLA**, **SOSP**, **OSDI**.
  - *Journals*: **ACM TOPLAS**, **ACM TOSEM**, **IEEE TSE**, **IEEE TSC**.
- **Tier B (CCF-B / CORE A / CAS Q1–Q2)**:
  - *Conferences*: **ECOOP**, **ETAPS (ESOP/FASE/TACAS)**, **ICFP**, **ICPC**, **ICSME**, **MSR**, **SANER**, **ISSRE**, **FM**, **RE**, **ESEM**, **MODELS**, **ICST**, **SAS**, **Middleware**, **CGO**.
  - *Journals*: **Empirical Software Engineering (EMSE)**, **JSS**, **IST**, **SPE**, **ASEJ**, **JFP**, **SCP**, **STVR**, **IEEE Software**.
- **Tier C (CCF-C / CORE B–C / SCI Q3–Q4)**:
  - *Conferences*: **APSEC**, **COMPSAC**, **SEKE**, **QRS**, **ICSSP**, **PROFES**, **PEPM**, **GPCE**, **SCAM**, **EASE**.
  - *Journals*: **Journal of Software: Evolution and Process (JSEP)**, **SQJ**, **IET Software**, **Computer Languages / J. Computer Languages**.

### 5) Databases, Data Mining & Information Retrieval (`DBDM`)
- **Tier S / A (CCF-A / CORE A*)**:
  - *Conferences*: **SIGMOD**, **VLDB (PVLDB)**, **ICDE**, **KDD**, **SIGIR**, **WWW (TheWebConf)**.
  - *Journals*: **ACM TODS**, **ACM TOIS**, **IEEE TKDE**, **VLDB Journal**.
- **Tier B (CCF-B / CORE A / CAS Q1–Q2)**:
  - *Conferences*: **CIKM**, **WSDM**, **ICDM**, **SDM**, **ECML-PKDD**, **PODS**, **EDBT**, **CIDR**, **RecSys**, **ECIR**, **ISWC**, **DASFAA**.
  - *Journals*: **ACM TKDD**, **ACM TWEB**, **Information Processing & Management (IPM)**, **Information Systems**, **DKE**, **DMKD**, **KAIS**, **GeoInformatica**, **JWS**.
- **Tier C (CCF-C / CORE B–C / SCI Q3–Q4)**:
  - *Conferences*: **PAKDD**, **DEXA**, **APWeb-WAIM**, **ADMA**, **WISE**, **ICTIR**, **AIRS**, **MDM**, **SSDBM**, **BigData (IEEE)**.
  - *Journals*: **World Wide Web Journal**, **Information Retrieval Journal**, **DAPD**, **JCST**, **Big Data Research**, **Data Science and Engineering**.

### 6) Theoretical Computer Science (`THEORY`)
- **Tier S / A (CCF-A / CORE A*)**:
  - *Conferences*: **STOC**, **FOCS**, **SODA**, **LICS**, **CAV**.
  - *Journals*: **JACM**, **SIAM J. Computing (SICOMP)**, **IEEE TIT**, **Information and Computation**.
- **Tier B (CCF-B / CORE A / CAS Q1–Q2)**:
  - *Conferences*: **ICALP**, **CCC**, **SoCG**, **ESA**, **STACS**, **CONCUR**, **HSCC**, **ITCS**, **APPROX/RANDOM**, **PODC**.
  - *Journals*: **ACM TALG**, **ACM TOCL**, **Algorithmica**, **Computational Complexity**, **Discrete & Computational Geometry**, **JCSS**, **TCS**, **TOCT**, **JSL**.
- **Tier C (CCF-C / CORE B–C / SCI Q3–Q4)**:
  - *Conferences*: **ISAAC**, **MFCS**, **COCOON**, **FSTTCS**, **CSR**, **WG**, **SWAT**, **WADS**, **TAMC**, **WALCOM**.
  - *Journals*: **Information Processing Letters (IPL)**, **RAIRO-ITA**, **Theory of Computing Systems**, **Journal of Combinatorial Optimization**.

### 7) Computer Graphics, Visualization & Multimedia (`GM`)
- **Tier S / A (CCF-A / CORE A*)**:
  - *Conferences*: **ACM SIGGRAPH**, **SIGGRAPH Asia**, **IEEE VIS**, **IEEE VR**, **ACM MM**.
  - *Journals*: **ACM TOG**, **IEEE TIP**, **IEEE TVCG**, **IEEE TMM** (upgraded to CCF-A in 2026 7th Ed., CAS Q1 Top).
- **Tier B (CCF-B / CORE A / CAS Q1–Q2)**:
  - *Conferences*: **Eurographics**, **SGP**, **PG**, **I3D**, **SCA**, **HPG**, **ICMR**, **ICME**, **ISMAR**, **EuroVis**, **PacificVis**, **DCC**.
  - *Journals*: **IEEE TCSVT** (CAS Q1 Top), **ACM TOMM**, **CGF**, **CAD**, **CAGD**, **TVC**, **SIIMS**, **Signal Processing: Image Communication**.
- **Tier C (CCF-C / CORE B–C / SCI Q3–Q4)**:
  - *Conferences*: **ICIP**, **MMM**, **CGI**, **GMP**, **SMI**, **CASA**, **VRST**, **PCM**, **VCIP**.
  - *Journals*: **The Visual Computer**, **Computers & Graphics**, **Multimedia Systems** (active Springer SCIE + CCF-C), **Journal of Visual Communication and Image Representation (JVCI)**. *(Warning: Multimedia Tools and Applications / MTAP was delisted from SCIE in Oct 2024 after CAS Paper-Mill warning—avoid.)*

### 8) Artificial Intelligence, ML, CV, NLP & Robotics (`AI`)
- **Tier S (Ultra-Flagship)**:
  - **Nature Machine Intelligence**, **Nature Communications**, **Science Robotics**, **IEEE TPAMI**, **JMLR**, **IJCV**, **AIJ**.
- **Tier A (CCF-A / CORE A* / Emerging Flagships)**:
  - *Conferences*: **NeurIPS**, **ICML**, **ICLR** (CCF-A in 7th Ed. 2026), **CVPR**, **ICCV**, **ACL**, **AAAI**; plus ultra-prestigious rising venues **COLM** (Language Modeling), **CoRL** (Robot Learning), **RSS** (Robotics).
  - *Journals*: **IEEE TPAMI**, **IJCV**, **JMLR**, **AIJ**, **IEEE TNNLS** (CAS Q1 Top), **IEEE TCYB** (CAS Q1 Top), **IEEE TFS**, **TACL**, **Computational Linguistics**, **TMLR**.
- **Tier B (CCF-B / CORE A / CAS Q1–Q2)**:
  - *Conferences*: **EMNLP** (CORE A*, CCF-B), **ECCV** (CORE A*, CCF-B), **IJCAI** (CCF-B in 7th Ed. 2026), **NAACL**, **COLING**, **AISTATS**, **UAI**, **COLT**, **ICRA**, **IROS**, **AAMAS**, **ECAI**, **ACCV**, **BMVC**, **KR**, **ICAPS**, **MICCAI**.
  - *Journals*: **IEEE TNNLS**, **Machine Learning**, **Neural Networks**, **Pattern Recognition** (CAS Q1 Top), **Knowledge-Based Systems (KBS)** (CAS Q1 Top), **Information Fusion** (CAS Q1 Top), **Information Sciences**, **Expert Systems with Applications (ESWA)**, **ACM TIST**, **IEEE T-RO**, **IEEE RA-L**, **IEEE TMI**, **Medical Image Analysis**, **Neurocomputing**, **CVIU**, **PRL**, **IEEE TASLP**.
- **Tier C (CCF-C / CORE B–C / SCI Q3–Q4)**:
  - *Conferences*: **ICASSP**, **IJCNN**, **ICONIP**, **ICANN**, **WACV**, **FG**, **ICPR**, **AACL-IJCNLP**, **CoNLL**, **LREC-COLING**, **GECCO**, **PRICAI**, **ICTAI**, **FCAI**.
  - *Journals*: **Applied Intelligence**, **Neural Computing and Applications (NCAA)**, **Applied Soft Computing**, **Engineering Applications of AI (EAAI)**, **Cognitive Computation**, **IEEE TETCI**, **IEEE Access**, **Electronics / Applied Sciences**.

### 9) Human-Computer Interaction & Ubiquitous Computing (`HCI`)
- **Tier S / A (CCF-A / CORE A*)**:
  - *Conferences*: **ACM CHI**, **UIST**, **CSCW**, **UbiComp (IMWUT)**.
  - *Journals*: **ACM TOCHI**, **IJHCS**.
- **Tier B (CCF-B / CORE A / CAS Q1–Q2)**:
  - *Conferences*: **IUI**, **MobileHCI**, **DIS**, **ISS**, **ICMI**, **PerCom**, **Ubicomp-adjacent**, **GROUP**, **ECSCW**, **ASSETS**, **IDC**.
  - *Journals*: **PACMHCI**, **IMWUT**, **IEEE THMS**, **IEEE TAFFC** (Affective Computing), **IJHCI**, **UMUAI**, **PUC**, **PMC**, **Behaviour & Information Technology**.
- **Tier C (CCF-C / CORE B–C / SCI Q3–Q4)**:
  - *Conferences*: **INTERACT**, **NordiCHI**, **CHI PLAY**, **GI**, **VRST**, **AVI**, **UIC**, **ICCE**.
  - *Journals*: **Interacting with Computers**, **Universal Access in the Information Society**, **CCF Transactions on Pervasive Computing and Interaction**.

### 10) Interdisciplinary, Frontier & General CS (`CROSS`)
- **Tier S / A (CCF-A / Ultra-High IF)**:
  - *Conferences*: **WWW**, **RTSS**, **WINE**, **ISMB**, **RECOMB**, **QIP**.
  - *Journals*: **Nature**, **Science**, **Nature Machine Intelligence**, **Nature Computational Science**, **Nature Communications**, **Science Advances**, **PNAS**, **ACM Computing Surveys (CSUR)**, **IEEE Communications Surveys & Tutorials (ComST)**, **Proceedings of the IEEE**, **JACM**, **CACM**, **Science China Information Sciences (SCIS)**, **IEEE TMI**, **Bioinformatics**, **Briefings in Bioinformatics**.
- **Tier B / C**:
  - *Conferences*: **AMIA**, **BIBM**, **CogSci**, **AAMAS**, **ICWSM**, **WebSci**, **MICCAI**.
  - *Journals*: **JCST**, **Frontiers of Computer Science (FCS)**, **IEEE JBHI**, **IEEE/ACM TCBB**, **JAMIA**, **npj Digital Medicine**, **Quantum**, **IEEE TQE**, **Computers in Biology and Medicine**.

---

## 3. Tier ZH — Chinese Domestic CS Journals (CCF 《计算领域高质量科技期刊分级目录（2025）》)

For Chinese-language manuscripts (硕博毕业、国内基金项目、中文核心成果；以下严格对齐 CCF 2025 版分级目录):

- **T1 (最顶级中文/国内期刊 — 2025 目录共 19 本)**:
  - **《计算机学报》** (CJC) · **《软件学报》** (JOS) · **《计算机研究与发展》** (JCRD) · **《中国科学：信息科学》** (SSI-ZH) · **《自动化学报》** (AAS-ZH) · **《电子学报》** (AES-ZH) · **《计算机辅助设计与图形学学报》** (JCAD) · **《通信学报》** (JOC-ZH) · **《中文信息学报》** (JCIP-ZH) · **《电子与信息学报》** (JEIT-ZH，2025 新晋 T1)，以及英文刊 *JCST*、*FCS*、*SCIS*、*Big Data Mining and Analytics*、*Cybersecurity* 等。
- **T2 (非常优秀中文核心 — 2025 目录共 22 本)**:
  - **《模式识别与人工智能》**、**《信息安全学报》**、**《中国图象图形学报》**、**《网络与信息安全学报》**、**《密码学报》**、**《计算机科学与探索》**、**《计算机科学》**、**《小型微型计算机系统》**、**《计算机工程与应用》**、**《计算机应用》**、**《计算机工程》**、**《计算机系统应用》**（2025 晋升 T2）等。
- **T3 (优秀中文核心与工程应用 — 2025 目录共 27 本)**:
  - **《计算机应用研究》**、**《计算机仿真》**、**《智能系统学报》**、**《数据采集与处理》**、**《集成电路与嵌入式系统》**等。

> **2026 国际期刊预警与剔除避坑提示**：投稿 Tier C / OA 期刊前务必核查中科院官方预警查询平台（`https://ewl.fenqubiao.com`）与 Clarivate Web of Science Master Journal List（如 2025–2026 周期预警的 *Computers & Electrical Engineering*、*Scalable Computing*、*Wireless Personal Communications*，以及已被 SCIE 剔除的 *MTAP*、*Security and Communication Networks*；*IEEE Access* 已移出预警但大类为中科院 4 区，需核对本单位认定）。

> **Chinese Journal Formatting Essentials**: Always check GB/T 7714-2015 reference style (顺序编码制 `[1]` with `[J]`/`[C]`/`[EB/OL]` document type codes), bilingual Title + Abstract + Keywords (300–500 中文字符 + 对应英文摘要), bilingual figure/table captions (双语图表题), SimSun + Times New Roman typography, and author biographies + funding numbers (`基金项目：国家自然科学基金...`).

---

## 4. Submission Strategy: Tier Matching, Ladder Climbing & Rejection Cascade

### A. Honest Tier-Fit Rubric (Match Contribution to Venue)
| Your Current Evidence Strength | Primary Target | Stretch Target | Safety / Fast Backup |
| :--- | :--- | :--- | :--- |
| New principle + SOTA across ≥3 benchmarks + deep ablations + theory/system prototype | **Tier A** (CCF-A) | **Tier S** (*Nature* sub / Best Paper) | **Tier B** (CCF-B / CAS Q1) |
| Clean method/system + strong empirical gain on 2+ datasets/workloads + solid ablations | **Tier B** (CCF-B / CAS Q1–Q2) | **Tier A** (if story + extra experiments strengthened) | **Tier C** (CCF-C / JCR Q2) or **Tier ZH T1** |
| Solid domain application, clean replication/extension, or compact engineering improvement | **Tier C** (CCF-C / SCI Q3–Q4) or **Tier ZH T2** | **Tier B** (specialized journal) | **Tier 0** (Top-Conf Workshop / Findings / EI) or **Tier ZH T3** |
| Early promising prototype / negative result / dataset release / tight deadline | **Tier 0** (arXiv + Workshop / Demo / Short) | Upgrade to **Tier B/A** full paper later | Institutional tech report + open repo |

### B. Standard Submission Cascade Rules (Never Waste a Good Paper)
1. **Conference-to-Conference Cascade** (3–4 month cycles):
   - Example (AI/ML): `NeurIPS (May)` → `ICLR (Sep)` → `ICML (Jan)` → `AAAI / EMNLP / AISTATS / TMLR` → `CAS Q1 Journal (PR/KBS/TNNLS)`.
   - Example (CV): `CVPR (Nov)` → `ICCV/ECCV (Mar)` → `ACM MM / AAAI` → `WACV / ICIP / TCSVT / TIP`.
   - Example (Systems): `OSDI / SOSP` → `ASPLOS / EuroSys` → `SoCC / Middleware / ICDCS` → `IEEE TPDS / ACM TOCS / TOS`.
   - Example (Security): `IEEE S&P / CCS / USENIX Sec / NDSS` → `ACSAC / ESORICS / RAID / ASIACCS` → `IEEE TIFS / TDSC / Computers & Security`.
   - Example (SE): `ICSE / FSE` → `ASE / ISSTA` → `SANER / ICSME / MSR` → `IEEE TSE / ACM TOSEM / EMSE / JSS`.
2. **Conference-to-Journal Extension Rule (Self-Plagiarism Guardrail)**:
   - Extending a published conference paper to a journal (e.g., ICSE → TSE, SIGMOD → TODS, CVPR → TPAMI, INFOCOM → TON) **requires ≥30% genuinely new technical content** (new algorithms/theory, new large-scale datasets/workloads, deeper analysis/proofs), **explicit citation and summary of differences** in the Introduction and Cover Letter, and rewritten prose (do not copy-paste verbatim without permission/policy compliance).
3. **arXiv Timing Guardrail**:
   - Check venue anonymity rules BEFORE uploading to arXiv! (e.g., ACL/ARR enforces an anonymity period around submission; some IEEE/ACM venues allow arXiv anytime; double-blind journals vary).

---

## Part B · CS Subfield Paradigms & 8 Paper Archetypes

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

---

## Part C · Real-World Submission Lifecycles, Portals & Zero-Desk-Reject Playbook

Use `python scripts/venues.py --venue <NAME> --timeline [--deadline YYYY-MM-DD] [--lang zh|en]` to generate an exact venue-calibrated end-to-end roadmap (`S0 → S8`) for any of the 274 curated venues (or custom outlets). Always **live-verify the current year's official CFP page** first when web access is available so exact calendar dates, page limits, and policy changes are 100% current.

### 1. The 9 Real-World CS Submission Archetypes & Portals
| Archetype | Representative Venues | Primary Portal | Distinct Real-World Mechanics |
| :--- | :--- | :--- | :--- |
| **ML / AI OpenReview** | NeurIPS, ICLR, ICML, COLM, CoRL, MLSys | OpenReview | 1–2 wk non-institutional profile vetting; mandatory co-author reviewer pool; hard Abstract DDL (`T-7d`) freezing authors; separate Supp DDL; Checklist / Impact Statement. |
| **CV / AAAI / MM** | CVPR, ICCV, ECCV, AAAI, IJCAI, ACM MM | OpenReview / CMT3 | Hard Paper Registration & author lock (`T-7d`); AAAI Phase-1 (~30–40% fast cut); CVPR/ICCV strict 1-page PDF rebuttal; Supp video/code cap; zero media hype during review. |
| **ACL Rolling Review (ARR)** | ACL, EMNLP, NAACL, EACL, Findings | OpenReview (ARR) | Strict **Anonymity Period** check (`T-35d`); mandatory **Limitations** section (missing = desk-reject); Responsible NLP Checklist; manual **Venue Commitment DDL** after Meta-Review (+1p camera-ready + `aclpubcheck`). |
| **SYS / SEC / NET / SE / DB** | OSDI, SOSP, IEEE S&P, CCS, USENIX Sec, ICSE, SIGMOD, VLDB, CHI | HotCRP / PCS | Multi-cycle/monthly deadlines (VLDB 1st of month, SIGMOD 4/yr, SEC/ICSE 2/yr); strict 2–5 yr PC COI; R1 early reject; **48–72h short rebuttal**; **Major Revision & Shepherding**; **Artifact Evaluation (AE)** & ACM TAPS / IEEE PDF eXpress. |
| **Theory (TCS)** | STOC, FOCS, SODA, LICS, CAV | HotCRP / EasyChair | Often **US Eastern Time (ET)** rather than AoE; usually **NO rebuttal** (10p extended abstract + 100% self-contained full proof appendix); alphabetical author order in camera-ready. |
| **IEEE / ACM / Archival Journals** | TPAMI, TSE, TIFS, TKDE, TPDS, TON, TOG, TMLR | IEEE Author Portal / ScholarOne / OpenReview | Rolling submission; mandatory **Cover Letter** (≥30% delta if conference extension); ORCID + Bios/Photos; multi-round **Major/Minor R&R** (`Response Letter` + `latexdiff` + clean PDF); IEEE overlength fees; Early Access → 48–72h Galley Proofs. |
| **Nature / Science CS** | NMI, NCS, NatComm, SciRob, Nature, Science | Snapp / Science MC | **60–75% full-time Editorial Triage** (Cover Letter is decisive); Results-before-Methods; **Source Data** per figure; **Reporting Summary**; **Acceptance in Principle (AIP)** + Zenodo DOI + **Press Embargo**. |
| **Chinese Core Journals (`Tier ZH`)** | 《计算机学报》《软件学报》《计算机研究与发展》等 | 期刊官方采编系统（防钓鱼域名！） | GB/T 7714-2015 + 双语图表题 + 中图分类号 + 查重预检（<10%–12%）+ 单位保密审查证明 → 初审/审稿费 → 2–4 月外审 → 退修（《修改说明》+标红稿）→ 正式录用函 → 版权/版面费/清样 → CNKI 网络首发（DOI）→ 见刊。 |
| **arXiv & Workshops (`Tier 0`)** | arXiv `cs.*`, Top-Conf Workshops | arXiv / OpenReview | arXiv: Endorsement (`T-14d`), strip private `%` comments, include `.bbl`, 14:00 ET cutoff; Workshops: verify **Non-Archival** status to preserve future main-conference submission rights. |

### 2. Timezone & Top 12 Real-World Desk-Reject Killers
- **Timezone Cheat-Sheet**: `AoE 23:59 (UTC-12)` = **Beijing Time (`UTC+8`) next day `19:59`** (always upload ≥6 hours early!). Note that STOC/FOCS often use US Eastern Time (`ET`), CVPR/ICCV sometimes use `PST/UTC`, and arXiv daily cutoff is `14:00 ET` (Mon–Fri).
- **Top 12 Real-World Desk-Reject Killers (Check Every Single One!)**:
  1. Missing the **Abstract / Paper Registration DDL** (`T-7d`) or attempting unauthorized author changes after lock.
  2. Unverified **OpenReview profile** (takes 1–2 weeks for non-institutional email) or missing mandatory co-author reviewer registration.
  3. Exceeding main-body page limits (`[PAGE-LIMIT-EXCEEDED]`) or tampering with official `.sty` margins, line spacing, or font sizes (`\vspace{-10pt}` abuse).
  4. Omitting mandatory venue sections/checklists (**ACL Limitations**, **NeurIPS/AAAI Checklist**, **SEC Threat Model/Ethics**).
  5. Double-blind identity leaks: author names, institutional URLs, self-identifying phrasing (*"our previous work"*), embedded PDF `/Author` metadata, or `.git` commit authors in supplementary ZIPs.
  6. Violating **ACL/ARR Anonymity Period** or CVPR/AAAI social-media publicity bans during review.
  7. Incomplete or inaccurate **COI (Conflict of Interest)** declarations on HotCRP / OpenReview.
  8. Forgetting the manual **ARR Venue Commitment DDL** after receiving Meta-Review.
  9. Dual submission (submitting identical/overlapping manuscripts concurrently) or extending a conference paper to a journal with `<30%` new technical content / undisclosed overlap.
  10. High plagiarism / self-plagiarism similarity (CrossCheck / CNKI >15%) or citing **retracted papers** (`[RETRACTED-PAPER]`).
  11. Uploading corrupted/unembedded fonts or broken links (forgetting `Approve & Submit` on ScholarOne, missing `.bbl` on arXiv, failing ACM TAPS / IEEE PDF eXpress / `aclpubcheck`).
  12. Chinese journals: falling for search-ad phishing submission sites, missing `审稿费` notice, missing `保密审查证明`, or attempting to add/reorder authors after acceptance.

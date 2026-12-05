# 01 · Computer Science Venues Atlas (Low → High Prestige)

> **Verification Rule**: CCF published its **7th Edition Recommended International Conference and Journal Catalog** on **2026-03-31** (notable updates include ICLR → CCF-A, IJCAI → CCF-B, EuroSys & NDSS in CCF-A, 14 new journals, 23 new conferences). Because CCF, CORE/ICORE, CAS (中科院分区), and JCR quartiles update periodically and institutions maintain local lists, **always double-check the latest official CFP page limits, templates, and your institution's current认定目录 before submitting**.

Use `python scripts/venue_advisor.py` (backed by [`../resources/cs_venues_db.json`](../resources/cs_venues_db.json)) to filter 272 curated CS venues by subfield, tier (`S,A`), CCF rank, turnaround months, deadline month, double-blind policy, or generate personalized Stretch/Primary/Backup ladders via `--recommend` and `--cascade`.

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
  - *Conferences*: **SOSP**, **OSDI**, **ISCA**, **MICRO**, **HPCA**, **ASPLOS**, **SC**, **PPoPP**, **FAST**, **DAC**, **EuroSys**, **USENIX ATC** (note: check latest track status), **MLSys** (emerging top AI-Systems).
  - *Journals*: **ACM TOCS**, **ACM TOS**, **IEEE TC**, **IEEE TPDS**, **IEEE TCAD**, **ACM TACO**.
- **Tier B (CCF-B / CORE A / CAS Q1–Q2)**:
  - *Conferences*: **SoCC**, **SPAA**, **PODC**, **FPGA**, **CGO**, **DATE**, **Hot Chips**, **CLUSTER**, **ICCD**, **ICCAD**, **ICDCS**, **IPDPS**, **HPDC**, **ICS**, **PACT**, **VEE**, **MSST**, **SYSTOR**, **RTSS**, **SIGMETRICS**.
  - *Journals*: **JPDC**, **IEEE Trans. Cloud Computing (TCC)**, **FGCS**, **ACM TACO**, **Microprocessors and Microsystems**, **IEEE TVLSI**, **ACM TECS**, **ParCo**.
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
  - *Journals*: **IET Information Security**, **Cybersecurity**, **Journal of Information Security and Applications (JISA)**, **Security and Communication Networks**.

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
  - *Journals*: **ACM TOG**, **IEEE TIP**, **IEEE TVCG**.
- **Tier B (CCF-B / CORE A / CAS Q1–Q2)**:
  - *Conferences*: **Eurographics**, **SGP**, **PG**, **I3D**, **SCA**, **HPG**, **ICMR**, **ICME**, **ISMAR**, **EuroVis**, **PacificVis**, **DCC**.
  - *Journals*: **IEEE TMM** (CAS Q1 Top), **IEEE TCSVT** (CAS Q1 Top), **ACM TOMM**, **CGF**, **CAD**, **CAGD**, **TVC**, **SIIMS**, **Signal Processing: Image Communication**.
- **Tier C (CCF-C / CORE B–C / SCI Q3–Q4)**:
  - *Conferences*: **ICIP**, **MMM**, **CGI**, **GMP**, **SMI**, **CASA**, **VRST**, **PCM**, **VCIP**.
  - *Journals*: **The Visual Computer**, **Computers & Graphics**, **Multimedia Tools and Applications (MTAP)**, **Multimedia Systems**, **Journal of Visual Communication and Image Representation (JVCI)**.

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

## 3. Tier ZH — Chinese Domestic CS Journals (CCF 中文科技期刊目录)

For Chinese-language manuscripts (硕博毕业、国内基金项目、中文核心成果):

- **T1 (CCF 中文 A 类 / 计算领域高质量期刊 T1 — Top Domestic)**:
  - **《计算机学报》** (Chinese Journal of Computers)
  - **《软件学报》** (Journal of Software)
  - **《计算机研究与发展》** (Journal of Computer Research and Development)
  - **《中国科学：信息科学》** (Scientia Sinica Informationis)
  - **《自动化学报》** (Acta Automatica Sinica)
  - **《电子学报》** (Acta Electronica Sinica)
  - **《计算机辅助设计与图形学学报》** (Journal of Computer-Aided Design & Computer Graphics)
  - **《模式识别与人工智能》** / **《信息安全学报》** / **《通信学报》** / **《中国图象图形学报》**
- **T2 (CCF 中文 B 类 / T2 — Strong Domestic Core)**:
  - **《中文信息学报》**、**《智能系统学报》**、**《网络与信息安全学报》**、**《计算机科学》**、**《小型微型计算机系统》**、**《电子与信息学报》**、**《系统工程理论与实践》**、**《数据采集与处理》**、**《国防科技大学学报》**、**《清华大学学报（自然科学版）》**、**《北京航空航天大学学报》**等重点高校学报。
- **T3 (CCF 中文 C 类 / 北大中文核心 / CSCD 入门与工程应用)**:
  - **《计算机工程与应用》**、**《计算机应用》**、**《计算机应用研究》**、**《计算机工程》**、**《计算机工程与设计》**、**《计算机仿真》**、**《现代电子技术》**等。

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

# CS Research Skill (`cs-research-skill`)

<p align="center">
  <strong>计算机领域全梯度、一站式、证据锁定的科研与发论文 Agent Skill</strong><br/>
  <em>Full-Lifecycle, Evidence-Locked Computer Science Research &amp; Paper Publishing Agent Skill</em>
</p>

<p align="center">
  <a href="https://github.com/Eapp1e/cs-research-skill/releases"><img src="https://img.shields.io/badge/release-v0.1.0-blue.svg" alt="Release v0.1.0"></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT License"></a>
  <a href="https://github.com/Eapp1e/cs-research-skill/actions"><img src="https://img.shields.io/badge/tests-23%20passed-brightgreen.svg" alt="23 Tests Passed"></a>
  <img src="https://img.shields.io/badge/python-3.8%2B%20(zero%20deps)-yellow.svg" alt="Python 3.8+ Zero Dependencies">
  <img src="https://img.shields.io/badge/CS%20Venues-272%20(Tier%200%20%E2%86%92%20Tier%20S)-purple.svg" alt="272 CS Venues">
</p>

<p align="center">
  <strong>简体中文</strong> · <a href="./README_EN.md">English</a> · <a href="./CHANGELOG.md">Changelog</a>
</p>

---

覆盖 **计算机全部 10 大主流方向** × **从入门到超顶刊/顶会 6 大含金量梯度（272 个精选会刊）** × **广度+深度实时论文调研引擎** × **8 阶段证据锁定闭环（14 个零外部依赖确定性脚本）**，遵循开放 Agent Skills 标准，原生兼容 **Google Antigravity / Claude Code / Codex / Cursor**。

> **核心原则**：AI 是严谨的科研副驾（Co-pilot）与对抗式审计员，**绝不是造假枪手**。所有数值、公式、图表与引用必须可追溯至真实证据；缺失数据一律保留 `[TODO]`，拒绝幻觉。

---

## 核心特性

### 1. 方向/选题 → 广度 + 深度论文调研与详细报告引擎
给出任意计算机研究方向或选题，一键触发 [`deep_paper_survey.py`](./skills/cs-research-skill/scripts/deep_paper_survey.py) + [`09-broad-deep-paper-survey.md`](./skills/cs-research-skill/references/09-broad-deep-paper-survey.md)：
- **广度真实检索（零编造）**：联合检索 **OpenAlex**（高引奠基 + 近 2–3 年高增速前沿 + 相关性三通道）、**arXiv**（按 10 大 CS 方向自动映射 `cs.*` 分类）与 **Crossref**（IEEE/ACM/Springer/Elsevier 正式出版记录），自动跨源去重、输出 PRISMA 筛选漏斗，并**自动对齐 272 会刊库标注 Tier S/A/B/C/ZH/0 与 CCF 等级**。
- **2-Hop 引文滚雪球（`--snowball`）与深度剖析**：向后挖掘共引奠基名篇、向前追踪最新顶会跟进；自动进行高信噪比 MECE 技术范式聚类，精选 Top-K 关键论文构建深度档案（原文摘要 / 基准 / 指标 / 机制 / 局限），并衔接 Stage 1 生成可发表选题路线。
- **四合一产物同步落盘**：一键生成 `deep_survey_report.md`（中/英详细报告）、`survey_corpus.json`、`survey_refs.bib`（通过引用审计的干净 BibTeX）与 L1/L2 已核验的 `evidence_ledger.json`。

### 2. 计算机全梯度期刊与会议数据库（6 大梯度 · 272 个精选会刊）
内置结构化数据库 [`cs_venues_db.json`](./skills/cs-research-skill/resources/cs_venues_db.json) 与选刊/级联工具 [`venue_advisor.py`](./skills/cs-research-skill/scripts/venue_advisor.py)，对齐 **CCF 第七版目录（2026年3月）**、CORE/ICORE、中科院分区/JCR 及 CCF 中文科技期刊分级：
- **Tier S（超顶级 / 跨学科顶刊）**：*Nature Machine Intelligence*、*Nature Computational Science*、*Nature Communications*、*Science Robotics*、JACM、ACM CSUR、IEEE ComST、旗舰 CCF-A（SOSP/OSDI/SIGCOMM/IEEE S&P/NeurIPS/ICML/ICLR/CVPR/ACL/STOC/FOCS/SIGMOD/VLDB/SIGGRAPH/CHI 等）
- **Tier A（国际顶级 CCF-A / CORE A* / 新兴顶会）**：覆盖 10 大方向所有 CCF-A 会刊及 COLM、MLSys、CoRL、RSS、TMLR 等
- **Tier B（国际主流高含金量 CCF-B / 中科院一二区）**：EMNLP、IJCAI、ECCV、ICDM、CIKM、CoNEXT、ACSAC、ICRA、IEEE IoT-J、TNNLS、Pattern Recognition、KBS、TMM、TCSVT、EMSE 等
- **Tier C（国际实用入门 CCF-C / SCI 三四区 / EI）**：ICASSP、ICIP、IJCNN、WACV、PAKDD、ASIACCS、APSEC、ICC、GLOBECOM、Applied Intelligence 等
- **Tier ZH（国内中文计算机核心 T1 / T2 / T3）**：《计算机学报》《软件学报》《计算机研究与发展》《中国科学：信息科学》《自动化学报》《信息安全学报》等 T1 及 T2/T3，内置 GB/T 7714 双语排版规范
- **Tier 0（快速验证 / 预印本 / 阶梯跳板）**：arXiv (`cs.*`)、顶会 Workshops、ACL/EMNLP Findings、Short/Demo/Reproducibility Track，并内置**拒稿转投级联策略**与**会议→期刊 30%+ 增量扩展规范**

### 3. 覆盖计算机全学科 10 大主流方向 × 8 类论文原型 (`L1–L8`)
按研究方向自动切换评审标准与章节蓝图（见 [`02-cs-subfield-blueprints.md`](./skills/cs-research-skill/references/02-cs-subfield-blueprints.md)）：
1. **SYS**（体系结构 / 并行分布 / 存储）— 设计权衡、替代方案对比、尾延迟 P99
2. **NET**（计算机网络）— 真实流量/测试床验证、公平性、可增量部署性
3. **SEC**（安全与隐私）— 威胁模型（Threat Model）、自适应攻击者、伦理与负责任披露
4. **SEPL**（软件工程与编程语言）— 显式 RQ1–RQn、四维有效性威胁（Threats to Validity）、ACM Artifact Badges
5. **DBDM**（数据库 / 数据挖掘 / IR）— 成本模型、TPC/YCSB/工业级部署与 A/B 洞察
6. **THEORY**（理论计算机）— 非形式化主定理与界对比表、Proof Roadmap
7. **GM**（图形学 / 可视化 / 多媒体）— 视觉 Teaser、局部放大误差图、实时帧率与补充视频
8. **AI**（AI / ML / CV / NLP / Robotics）— 多种子置信区间、精准算力口径、防数据污染、Limitations
9. **HCI**（人机交互与普适计算）— IRB 伦理、统计功效、混合效应/ANOVA + 质性主题编码
10. **CROSS**（交叉前沿 / AI4Science / Quantum / 医学影像）— *Nature* Results-before-Methods 范式与中文 T1 范式

### 4. 8 阶段证据锁定闭环 × 14 个零依赖确定性审计脚本
- **S0 选题定级与持久化工作区** → **S1 5维 Idea 评估与科研合同（GATE 1）** → **S2 广度+深度文献调研与 MECE 定位** → **S3 实验协议、多种子统计检验与 4 层防造假审计（GATE 2）** → **S4 主张-证据图与出版级矢量绘图 QA** → **S5 发布会原则反防御写作 + 6 层中英学术去 AI 腔（GATE 3）** → **S6 7 模式 AI 失败门禁 + 代码-公式-数值对齐 + 3 层引用审计 + 5 席位模拟审稿（GATE 4）** → **S7 双盲脱敏提交 + 条件说服 Rebuttal $P(Z|X,Y)$ / 拒稿级联（GATE 5）** → **S8 Camera-Ready、代码开源 Artifact 审计与 PPT/海报**。

---

## 目录结构

```text
cs-research-skill/
├── README.md / README_EN.md                        # 中英双语说明文档
├── LICENSE                                         # MIT 开源协议
├── CHANGELOG.md                                    # 版本更新日志（v0.1.0）
├── plugin.json                                     # 开放 Agent Plugin 清单（v0.1.0）
├── install.ps1 / install.sh                        # 一键安装到 Antigravity / Claude Code / Codex / Cursor
├── .github/workflows/ci.yml                        # GitHub Actions 自动化测试与会刊库校验
├── skills/
│   └── cs-research-skill/
│       ├── SKILL.md                                # 主入口编排器（113 行精简渐进式披露）
│       ├── references/                             # 9 份按需加载的专业深度手册
│       │   ├── 01-cs-venues-matrix.md
│       │   ├── 02-cs-subfield-blueprints.md
│       │   ├── 03-ideation-and-lit-review.md
│       │   ├── 04-experiment-and-figures.md
│       │   ├── 05-writing-craft-and-deai.md
│       │   ├── 06-review-integrity-and-audit.md
│       │   ├── 07-submission-rebuttal-and-postpub.md
│       │   ├── 08-workspace-schemas.md
│       │   └── 09-broad-deep-paper-survey.md       # 广度+深度论文调研与详细报告编排手册
│       ├── resources/
│       │   ├── cs_venues_db.json                   # 272 个计算机全梯度会刊结构化数据库（0 误差校验通过）
│       │   └── templates/                          # 科研合同 / 主张-证据表 / Rebuttal 矩阵 / 深度调研报告模板
│       └── scripts/                                # 14 个零外部依赖（Python 3 stdlib）全周期确定性脚本
│           ├── deep_paper_survey.py                # 广度+深度论文调研引擎（OpenAlex/arXiv/Crossref + 2-Hop滚雪球 + CCF标级）
│           ├── init_paper_workspace.py             # 按 10 大方向自适应初始化跨会话持久化论文工程
│           ├── venue_advisor.py                    # 272 会刊全梯度选刊、个性化推荐（--recommend）、级联与库自检
│           ├── idea_and_contract_auditor.py        # S1 阶段 5 维打分门槛、证伪计划与科研合同门禁校验
│           ├── lit_evidence_auditor.py             # S2 阶段文献台账 L1/L2/L3 覆盖率、近3年时效与 MECE 审计
│           ├── exp_stats_and_table_builder.py      # S3 阶段多种子置信区间、配对置换检验、Cliff's d 与 LaTeX 制表
│           ├── figure_style_kit.py                 # S4 阶段出版栏宽、8 类 CS 图配方、图例/刻度/灰度视觉 QA
│           ├── draft_quality_checker.py            # S5 阶段摘要/缩写/术语漂移/断链\ref/去AI/反防御/脱敏/反向大纲
│           ├── bib_citation_auditor.py             # S6 阶段 BibTeX 语法/arXiv年份/中文分隔、L3语境与多源在线核验
│           ├── claim_evidence_validator.py         # S6 阶段主张-证据、摘要正文漂移、日志与代码超参同步校验
│           ├── formula_code_auditor.py             # S6 阶段公式符号完整性与代码归约/截断梯度一致性审计
│           ├── rebuttal_analyzer.py                # S7B 阶段条件说服心态诊断、全局共性提取与回复字数/语气审计
│           ├── submission_and_artifact_auditor.py  # S7A/S8 阶段插图路径/PDF-SVG 元数据脱敏与开源 Artifact 安全/复现检查
│           └── paper_gate_runner.py                # 全流程分阶段（S1/S2/S6/S7B/S8）一键聚合门禁与状态推进器
└── tests/
    └── test_cs_research_skill.py                   # 23 组永久单元/集成测试（含 6 大方向端到端仿真）
```

---

## 快速安装

```bash
git clone https://github.com/Eapp1e/cs-research-skill.git
cd cs-research-skill
```

### Windows PowerShell
```powershell
# 安装到当前工作区的 Antigravity (.agents/skills)
.\install.ps1 -Target antigravity -Workspace "D:\YourWorkspace"

# 或安装到全局 Claude Code / Codex / Cursor
.\install.ps1 -Target claude
.\install.ps1 -Target codex
.\install.ps1 -Target cursor
```

### macOS / Linux
```bash
chmod +x install.sh
./install.sh antigravity /path/to/workspace
./install.sh claude
./install.sh codex
./install.sh cursor
```

---

## 自然语言触发示例

```text
# 1. 给定方向/选题，一键开展广度+深度论文调研并输出详细报告
用 cs-research-skill 对 "KV cache compression for long-context LLM inference"（AI/SYS 方向）进行广度和深度文献调研，结合真实顶会论文与 2-hop 引文追踪，输出包含 MECE 分类、对比矩阵、研究空缺与可发选题的详细报告。

# 2. 从零全流程发起一篇计算机论文
用 cs-research-skill 启动一篇 LLM Agent 提示注入防御方向（SEC）的新论文项目，目标是冲刺 CCF-A，同时规划 CCF-B 保底级联方案。

# 3. 单阶段直达：选刊/选会与梯度规划
[direct-mode] 我有一篇联邦学习隐私保护的论文，实验已完成 3 个数据集，帮我规划 Tier A/B/C 和中文 T1 梯度投稿方案。

# 4. 单阶段直达：投稿前全套硬核审计
[direct-mode] 对我当前目录下的 paper/ 和 experiments/ 执行代码-公式-数值对齐、BibTeX 引用核查、去 AI 腔与双盲脱敏检查，再跑一轮 5 席位模拟审稿。

# 5. 单阶段直达：Rebuttal 条件说服分析
[direct-mode] 这是我收到的 3 位审稿人意见，请诊断每位审稿人的心态聚类并输出 Rebuttal 回应矩阵。
```

---

## 命令行脚本速查

```bash
# 1. 给定任意计算机方向/选题，一键跑广度+深度真实 API 论文调研（含 2-Hop 引文滚雪球与 CCF 标级）
python skills/cs-research-skill/scripts/deep_paper_survey.py \
  --topic "KV cache compression for long-context LLM inference" \
  --queries "KV cache eviction; KV cache quantization survey" \
  --subfield AI --snowball --deep-top 12 --lang zh --out-dir ./literature

# 2. 查看 272 个会刊库统计、数据库自检与个性化推荐
python skills/cs-research-skill/scripts/venue_advisor.py --summary
python skills/cs-research-skill/scripts/venue_advisor.py --validate-db
python skills/cs-research-skill/scripts/venue_advisor.py --recommend --subfield HCI --strength medium --max-turnaround 4
python skills/cs-research-skill/scripts/venue_advisor.py --subfield AI --tier A --cascade

# 3. 按方向自适应初始化持久化论文工程（SYS/SEC/SEPL/THEORY/HCI/Nature/中文T1 各带专属结构）
python skills/cs-research-skill/scripts/init_paper_workspace.py --dir ./my-paper --title "My CS Paper" --subfield SEC --tier A --archetype L4 --lang en

# 4. 一键运行全套投稿就绪度门禁（聚合文风/引用/双盲/日志/代码超参校验，输出 0-100 评分与 audit_bundle.md）
python skills/cs-research-skill/scripts/paper_gate_runner.py --project ./my-paper --anonymity

# 5. 反向大纲抽查与多源联网引用核验（Crossref/DBLP/OpenAlex/arXiv）
python skills/cs-research-skill/scripts/draft_quality_checker.py ./my-paper/paper --reverse-outline
python skills/cs-research-skill/scripts/bib_citation_auditor.py ./my-paper/paper --bib ./my-paper/paper/refs.bib --extract-contexts --online

# 6. 运行仓库全量回归测试（23 组单元/集成测试 + 6 大方向端到端仿真）
python -m unittest discover -s tests -v
```

---

## 开源协议

本项目基于 [MIT License](./LICENSE) 开源。欢迎 Issue / PR 共建计算机各细分方向会刊数据、评测配方与审计规则。

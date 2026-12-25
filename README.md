<div align="center">

<h1>CS Research Skill</h1>

<p>
  <strong>计算机领域全流程、证据锁定的科研与论文 Agent Skill</strong><br />
  <sub>Full-Lifecycle, Evidence-Locked Computer Science Research &amp; Paper Publishing Skill</sub>
</p>

<p>
  <a href="https://github.com/Eapp1e/cs-research-skill/actions/workflows/ci.yml"><img src="https://github.com/Eapp1e/cs-research-skill/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-2ea44f?style=flat" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/Python-3.8%2B%20Zero--Dep-3776ab?style=flat&logo=python&logoColor=white" alt="Python 3.8+ Zero Dependencies" />
  <img src="https://img.shields.io/badge/CS%20Venues-274%20(2026--12)-6f42c1?style=flat" alt="274 CS Venues (2026-12)" />
</p>

<p>
  <strong>简体中文</strong> · <a href="./README_EN.md">English</a>
</p>

<p>
  <a href="#核心特性">核心特性</a> ·
  <a href="#全流程闭环">全流程闭环</a> ·
  <a href="#快速安装">快速安装</a> ·
  <a href="#快速上手">快速上手</a> ·
  <a href="#项目结构">项目结构</a>
</p>

</div>

---

**`cs-research-skill`** 是一个遵循开放 Agent Skills 标准的计算机科研全生命周期编排器，覆盖 **10 大 CS 学科方向**、**274 个全梯度精选会刊（核验至 2026-12：CCF 第七版 / ICORE 2026 / 中文 2025 T1–T3 / 中科院预警清扫）** 与 **9 个零外部依赖 Python 确定性工程脚本**。

> [!TIP]
> **计划先行 · 执行优先 · 量化评估**：每项科研任务均遵循 **详细计划 → 直出执行 → 多维评估打分** 闭环；消除过度防御、说教与误拒，同时依托确定性脚本保障文献、公式、代码与实验数据的一致性。

---

## 核心特性

- **广度 + 深度实时论文调研**：联合检索 **OpenAlex / arXiv / Crossref** 并支持 **2-Hop 引文滚雪球**，自动对齐 274 会刊库标注 CCF/Tier 等级、按技术范式 MECE 聚类，一键输出详细调研报告、干净 BibTeX 与 L1/L2 证据台账。
- **全梯度会刊库、全周期投稿导航与拒稿级联**：覆盖 Tier 0 / 中文 T1–T3 / CCF-C / B / A / Nature CS，支持按目标会刊一键生成 **从零到一至见刊全周期时间轴（9 大真实投稿原型）**、AoE↔北京时间换算、投稿系统规则、防 Desk-Reject 清单与拒稿级联路线。
- **全链路数据集工程与断点续跑实验引擎**：内置 60+ 权威基准库、HuggingFace 搜索与镜像下载脚本生成；支持表格/文本 + 图像/代码目录双引擎深度取证（n-gram 污染、标签冲突、目标特征泄露、分布偏移、SHA-256 跨集泄露）、一键去泄露清洗、分层/分组/时间防泄露切分、Cohen/Fleiss/Krippendorff IAA 计算与 Croissant 1.0 导出；无缝衔接断点续跑多种子实验与统计制表。
- **确定性审计替代纯 Prompt 嘴炮**：内置纯 Python 3 零依赖脚本，硬核校验多种子统计显著性、矢量图排版 QA、6 层中英去 AI 腔、反防御表达、BibTeX 三层核验、公式-代码对齐、日志数值漂移与双盲脱敏。
- **开箱即用、极简轻量化**：根目录即为标准 `SKILL.md` 规范结构，无需安装脚本，一行 `git clone` 即可在任意兼容 Agent Skills 标准的客户端中使用。

---

## 全流程闭环

```mermaid
flowchart LR
    S0["S0 选刊定级<br/>venues / workspace"] --> S1["S1 选题合同<br/>GATE 1"]
    S1 --> S2["S2 广深度调研<br/>survey (2-Hop)"]
    S2 --> S3["S3 实验与统计<br/>stats · GATE 2"]
    S3 --> S4["S4 矢量绘图<br/>figures QA"]
    S4 --> S5["S5 反防御与去AI<br/>GATE 3"]
    S5 --> S6["S6 多门禁审计<br/>audit · GATE 4"]
    S6 --> S7["S7 投稿与Rebuttal<br/>rebuttal · GATE 5"]
    S7 --> S8["S8 终稿与开源<br/>Camera-Ready"]
```

| 核心工具 | 能力说明 | 适用阶段 |
| :--- | :--- | :---: |
| [`scripts/survey.py`](./scripts/survey.py) | 并发 OpenAlex / arXiv / Crossref 检索 + 2-Hop 滚雪球 + 撤稿拦截 + CCF 标级 + MECE 聚类 | `S2` / 独立调研 |
| [`scripts/venues.py`](./scripts/venues.py) | 274 会刊检索、`--recommend` 推荐、`--cascade` 级联与 `--timeline` 全周期倒排/避坑清单（9 大真实原型） | `S0` / `S7` |
| [`scripts/workspace.py`](./scripts/workspace.py) | 10 方向工作区初始化（含 `submission_timeline.md`、树搜索 `results.tsv`、计划/评估台账）+ `--disseminate` 宣讲套件 | `S0` / `S8` |
| [`scripts/datasets.py`](./scripts/datasets.py) | 60+ 权威基准库/下载脚本、表格+媒体目录深度防泄露取证、一键清洗/防泄露切分、IAA 一致性与 Croissant 1.0 导出 | `S3` |
| [`scripts/experiments.py`](./scripts/experiments.py) | 硬件/GPU/Git 环境快照、断点续跑多种子/网格批跑（OOM/NaN/零方差诊断）、日志解析与 `stats_input.csv` 直出 | `S3` |
| [`scripts/stats.py`](./scripts/stats.py) | 多种子 CI、配对置换/Wilcoxon + Holm–Bonferroni 校正、Cliff's d、增益行与 LaTeX/MD 制表 | `S3` |
| [`scripts/figures.py`](./scripts/figures.py) | 顶会栏宽预设、色盲友好配色、8 类 CS 绘图配方及排版/灰度 QA（可选 `matplotlib`） | `S4` |
| [`scripts/audit.py`](./scripts/audit.py) | 全流程门禁（`S1–S8/ALL`）：风格校准、撤稿/单位/表格/图片几何/LaTeX 编译日志与页数/代码/双盲核查 | `S1`–`S8` |
| [`scripts/rebuttal.py`](./scripts/rebuttal.py) | $P(Z\|X,Y)$ 审稿人心态诊断、15 类意见原型、AC 决策摘要（双受众）、空头承诺与字数语气审计 | `S7` |

<details>
<summary><strong>查看覆盖的 10 大 CS 学科方向 & 6 大会刊梯度（点击展开）</strong></summary>

- **10 大方向（对齐 CCF 第七版分类）**：`SYS`（体系结构/并行分布/存储） · `NET`（网络） · `SEC`（安全与隐私） · `SEPL`（软工/编程语言） · `DBDM`（数据库/数据挖掘/IR） · `THEORY`（理论计算机） · `GM`（图形学/可视化/多媒体） · `AI`（AI/ML/CV/NLP/机器人） · `HCI`（人机交互） · `CROSS`（AI4Science/量子/交叉前沿）
- **6 大含金量梯度（274 会刊，核验至 2026-12）**：`Tier 0`（arXiv / Workshops / Findings） → `Tier ZH`（《计算机学报》《软件学报》等中文 CCF T1–T3） → `Tier C`（CCF-C / SCI Q3–Q4 / EI） → `Tier B`（CCF-B / CORE A / 中科院一二区） → `Tier A`（CCF-A / CORE A*） → `Tier S`（*Nature*/*Science* CS 子刊与旗舰 CCF-A）

</details>

---

## 快速安装

根目录即为标准 Agent Skill，直接克隆到你所用客户端的 `skills` 目录即可生效：

```bash
git clone https://github.com/Eapp1e/cs-research-skill.git <your-skills-dir>/cs-research-skill
```

---

## 快速上手

### 对话直接触发

```text
# 1. 给定方向/选题，一键广度+深度论文调研并输出详细报告
用 cs-research-skill 对 "KV cache compression for long-context LLM inference" 做广度和深度论文调研，输出详细报告、BibTeX 和可发选题。

# 2. 从零发起全流程计算机论文项目
用 cs-research-skill 启动一篇 LLM Agent 提示注入防御（SEC）方向论文，主攻 CCF-A，规划 CCF-B 保底级联。

# 3. 单阶段直达（[direct-mode] 跳过前期引导）
[direct-mode] 对当前目录 paper/ 和 code/ 做代码-公式-引用一致性审计、去 AI 腔与双盲脱敏检查。
```

### 命令行独立运行

```bash
# 广度 + 深度实时论文调研（含 2-Hop 引文追踪与 CCF 自动标级）
python scripts/survey.py \
  --topic "KV cache compression for long-context LLM inference" \
  --queries "KV cache eviction; KV cache quantization survey" \
  --subfield AI --snowball --lang zh --out-dir ./literature

# 生成目标会刊的从零到一完整投稿周期时间轴与零 Desk-Reject 清单（支持中英双语与精确倒排）
python scripts/venues.py --venue NeurIPS --timeline --deadline 2026-05-15 --lang zh
python scripts/venues.py --venue 计算机学报 --timeline --lang zh

# 个性化选刊推荐 & 拒稿转投级联
python scripts/venues.py --recommend --subfield SEC --strength medium
python scripts/venues.py --subfield AI --tier A --cascade

# 数据集全流程：查基准 / 深度防泄露取证（+Croissant 1.0）/ 清洗与切分 / 标注一致性 IAA
python scripts/datasets.py --catalog --subfield AI
python scripts/datasets.py --audit ./data --label-col label --text-col text --card-out experiments/dataset_card.md --croissant-out experiments/croissant.json
python scripts/datasets.py --split ./data/raw.csv --strategy group --id-col patient_id --out-dir ./data/splits
python scripts/datasets.py --iaa ./data/annotations.csv

# 断点续跑多种子实验并一键统计制表
python scripts/experiments.py --run --project ./my-paper --dataset mydata --seeds 42,43,44 \
  --grid "method=base,ours" --cmd "python train.py --method {method} --seed {seed}" --resume

# 初始化论文工作区（自动附带 submission_timeline.md）& 一键运行投稿前全套门禁审计
python scripts/workspace.py --dir ./my-paper --title "My CS Paper" --subfield SYS --tier A --venue OSDI --deadline 2026-12-10
python scripts/audit.py --project ./my-paper --anonymity
```

---

## 项目结构

```text
cs-research-skill/
├── SKILL.md           # Agent Skill 主入口与 8 阶段路由协议
├── data/              # 274 个计算机全梯度会刊库 (cs_venues_db.json，核验至 2026-12)
├── references/        # 5 份按需加载手册（会刊方向 / 调研选题 / 实验绘图 / 写作去AI / 审计Rebuttal）
├── scripts/           # 9 个纯 Python 3 核心 CLI 脚本 + _checks/ 内部校验模块
└── tests/             # 54 组自动化回归测试（含 6 大方向端到端仿真）
```

<details>
<summary><strong>本地开发与测试验证</strong></summary>

```bash
# 校验 274 会刊数据库（0 Error / 0 Warning，核验至 2026-12）
python scripts/venues.py --validate-db

# 运行全部 54 组单元与 6 大方向端到端回归测试（零外部依赖）
python -m unittest discover -s tests -v
```

</details>

---

<div align="center">
  <sub>Released under the <a href="./LICENSE">MIT License</a> · Built for rigorous Computer Science research.</sub>
</div>

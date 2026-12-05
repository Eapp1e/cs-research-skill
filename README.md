<div align="center">

<h1>cs-research-skill</h1>

<p>
  <strong>计算机领域全流程、证据锁定的科研与论文 Agent Skill</strong><br />
  <sub>Full-Lifecycle, Evidence-Locked Computer Science Research &amp; Paper Publishing Skill</sub>
</p>

<p>
  <a href="https://github.com/Eapp1e/cs-research-skill/actions/workflows/ci.yml"><img src="https://github.com/Eapp1e/cs-research-skill/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-2ea44f?style=flat" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/Python-3.8%2B%20Zero--Dep-3776ab?style=flat&logo=python&logoColor=white" alt="Python 3.8+ Zero Dependencies" />
  <img src="https://img.shields.io/badge/CS%20Venues-272%20(Tier%200%20%E2%86%92%20S)-6f42c1?style=flat" alt="272 CS Venues" />
  <img src="https://img.shields.io/badge/Agents-Antigravity%20%7C%20Claude%20%7C%20Codex%20%7C%20Cursor-000000?style=flat" alt="Supported Agents" />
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

**`cs-research-skill`** 是一个遵循开放 Agent Skills 标准的计算机科研全生命周期编排器，覆盖 **10 大 CS 学科方向**、**272 个全梯度精选会刊（arXiv → 中文 CCF T1–T3 → CCF-C/B/A → Nature/Science CS）** 与 **7 个零外部依赖 Python 确定性工程脚本**。

> [!IMPORTANT]
> **零幻觉与证据锁定原则**：AI 是严谨的科研副驾与对抗式审计员，**绝不是造假枪手**。所有文献、数值、公式、图表与引用必须可追溯至真实 API 或本地证据；任何未提供的信息一律保留 `[TODO]`。

---

## 核心特性

- **广度 + 深度实时论文调研**：联合检索 **OpenAlex / arXiv / Crossref** 并支持 **2-Hop 引文滚雪球**，自动对齐 272 会刊库标注 CCF/Tier 等级、按技术范式 MECE 聚类，一键输出详细调研报告、干净 BibTeX 与 L1/L2 证据台账。
- **全梯度会刊库与拒稿级联**：覆盖 Tier 0 / 中文 T1–T3 / CCF-C / B / A / Nature CS，按研究方向、证据强度与审稿周期智能推荐冲刺/目标/保底梯队及会议转期刊路线。
- **确定性审计替代纯 Prompt 嘴炮**：内置纯 Python 3 零依赖脚本，硬核校验多种子统计显著性、矢量图排版 QA、6 层中英去 AI 腔、反防御表达、BibTeX 三层核验、公式-代码对齐、日志数值漂移与双盲脱敏。
- **开箱即用、极简轻量化**：根目录即为标准 Skill（`SKILL.md`），无需安装脚本，一行 `git clone` 原生适配 **Google Antigravity / Claude Code / Codex / Cursor**。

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
| [`scripts/survey.py`](./scripts/survey.py) | OpenAlex / arXiv / Crossref 多源检索 + 2-Hop 滚雪球 + CCF 自动标级 + MECE 聚类 + 四合一产物落盘 | `S2` / 独立调研 |
| [`scripts/venues.py`](./scripts/venues.py) | 272 个 CS 会刊检索、个性化梯队推荐（`--recommend`）、拒稿级联（`--cascade`）与库自检 | `S0` / `S7` |
| [`scripts/workspace.py`](./scripts/workspace.py) | 按 10 大 CS 方向自适应初始化持久化论文工作区与 LaTeX 章节骨架 | `S0` |
| [`scripts/stats.py`](./scripts/stats.py) | 多种子均值/标准差、Bootstrap CI、配对 Wilcoxon/置换检验、Cliff's d 与 LaTeX 制表 | `S3` |
| [`scripts/figures.py`](./scripts/figures.py) | 顶会栏宽预设、色盲友好配色、8 类 CS 绘图配方及图例重叠/裁切/灰度 QA（可选 `matplotlib`） | `S4` |
| [`scripts/audit.py`](./scripts/audit.py) | 全流程一键聚合门禁：文风/去 AI、BibTeX 三层核验、主张-日志-代码超参同步、公式对齐、双盲脱敏 | `S1`–`S8` |
| [`scripts/rebuttal.py`](./scripts/rebuttal.py) | 条件说服 $P(Z\|X,Y)$ 审稿人心态诊断、跨审稿人共性提取、回复字数与语气边界审计 | `S7` |

<details>
<summary><strong>查看覆盖的 10 大 CS 学科方向 & 6 大会刊梯度（点击展开）</strong></summary>

- **10 大方向（对齐 CCF 第七版分类）**：`SYS`（体系结构/并行分布/存储） · `NET`（网络） · `SEC`（安全与隐私） · `SEPL`（软工/编程语言） · `DBDM`（数据库/数据挖掘/IR） · `THEORY`（理论计算机） · `GM`（图形学/可视化/多媒体） · `AI`（AI/ML/CV/NLP/机器人） · `HCI`（人机交互） · `CROSS`（AI4Science/量子/交叉前沿）
- **6 大含金量梯度（272 会刊）**：`Tier 0`（arXiv / Workshops / Findings） → `Tier ZH`（《计算机学报》《软件学报》等中文 CCF T1–T3） → `Tier C`（CCF-C / SCI Q3–Q4 / EI） → `Tier B`（CCF-B / CORE A / 中科院一二区） → `Tier A`（CCF-A / CORE A*） → `Tier S`（*Nature*/*Science* CS 子刊与旗舰 CCF-A）

</details>

---

## 快速安装

根目录即为标准 Agent Skill，按你使用的客户端执行**一行克隆命令**即可生效：

```bash
# Google Antigravity（工作区级）
git clone https://github.com/Eapp1e/cs-research-skill.git .agents/skills/cs-research-skill

# Claude Code
git clone https://github.com/Eapp1e/cs-research-skill.git ~/.claude/skills/cs-research-skill

# Codex
git clone https://github.com/Eapp1e/cs-research-skill.git ~/.codex/skills/cs-research-skill

# Cursor
git clone https://github.com/Eapp1e/cs-research-skill.git ~/.cursor/skills/cs-research-skill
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

# 个性化选刊推荐 & 拒稿转投级联
python scripts/venues.py --recommend --subfield SEC --strength medium
python scripts/venues.py --subfield AI --tier A --cascade

# 初始化论文工作区 & 一键运行投稿前全套门禁审计
python scripts/workspace.py --dir ./my-paper --title "My CS Paper" --subfield SYS --tier A
python scripts/audit.py --project ./my-paper --anonymity
```

---

## 项目结构

```text
cs-research-skill/
├── SKILL.md           # Agent Skill 主入口与 8 阶段路由协议
├── data/              # 272 个计算机全梯度会刊库 (cs_venues_db.json)
├── references/        # 5 份按需加载手册（会刊方向 / 调研选题 / 实验绘图 / 写作去AI / 审计Rebuttal）
├── scripts/           # 7 个纯 Python 3 核心 CLI 脚本 + _checks/ 内部校验模块
└── tests/             # 23 组自动化回归测试（含 6 大方向端到端仿真）
```

<details>
<summary><strong>本地开发与测试验证</strong></summary>

```bash
# 校验 272 会刊数据库（0 Error / 0 Warning）
python scripts/venues.py --validate-db

# 运行全部 23 组单元与 6 大方向端到端回归测试（零外部依赖）
python -m unittest discover -s tests -v
```

</details>

---

<div align="center">
  <sub>Released under the <a href="./LICENSE">MIT License</a> · Built for rigorous Computer Science research.</sub>
</div>

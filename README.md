# cs-research-skill

<p align="center">
  <strong>计算机领域全流程、证据锁定的科研与论文 Agent Skill</strong><br/>
  <sub>Full-Lifecycle Computer Science Research &amp; Paper Publishing Agent Skill · 10 Subfields · 272 Venues · Zero Dependencies</sub>
</p>

<p align="center">
  <a href="https://github.com/Eapp1e/cs-research-skill/actions/workflows/ci.yml"><img src="https://github.com/Eapp1e/cs-research-skill/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/python-3.8%2B%20stdlib-blue.svg" alt="Python 3.8+ Stdlib">
  <img src="https://img.shields.io/badge/venues-272%20(Tier%200%20%E2%86%92%20S)-purple.svg" alt="272 Venues">
</p>

---

面向 **Google Antigravity / Claude Code / Codex / Cursor** 的开放 Agent Skill，覆盖计算机全学科 **10 大方向**、从 arXiv 到 CCF-A / Nature CS 的 **272 个精选会刊**，提供**实时论文广深度调研**、**选刊级联**、**统计绘图**、**中英去 AI 腔**、**代码-公式-引用一致性审计**与 **Rebuttal 辅助**。

> **零幻觉原则**：所有文献、数据、公式与图表必须可追溯至真实 API 或本地证据；缺失信息一律保留 `[TODO]`，绝不编造。

---

## 核心能力

| 模块 | 说明 | 对应脚本 |
| :--- | :--- | :--- |
| **广度+深度论文调研** | 联合检索 OpenAlex / arXiv / Crossref + 2-Hop 引文滚雪球，自动 CCF 标级、MECE 聚类并输出详细报告、BibTeX 与证据台账 | [`scripts/survey.py`](./scripts/survey.py) |
| **全梯度选刊与级联** | 内置 272 个会刊库（Tier 0 / 中文 CCF T1–T3 / CCF-C / B / A / Nature CS），支持个性化推荐与拒稿转投级联 | [`scripts/venues.py`](./scripts/venues.py) |
| **方向自适应工程** | 按 SYS / NET / SEC / SEPL / DBDM / THEORY / GM / AI / HCI / CROSS 一键初始化持久化论文工作区与 LaTeX 骨架 | [`scripts/workspace.py`](./scripts/workspace.py) |
| **多种子统计与制表** | 自动计算均值/标准差、Bootstrap CI、配对 Wilcoxon/置换检验、Cliff's d 并输出出版级 LaTeX 表格 | [`scripts/stats.py`](./scripts/stats.py) |
| **出版级绘图与 QA** | 内置顶会栏宽预设、色盲友好配色、8 类 CS 绘图配方及图例重叠/文字裁切/灰度自动质检（可选 `matplotlib`） | [`scripts/figures.py`](./scripts/figures.py) |
| **一键多门禁审计** | 聚合去 AI 腔、反防御表达、术语/缩写/断链、BibTeX 三层核验、公式-代码对齐、日志核对与双盲脱敏 | [`scripts/audit.py`](./scripts/audit.py) |
| **Rebuttal 分析** | 自动诊断审稿人心态、提取跨审稿人共性问题并校验回复字数与语气边界 | [`scripts/rebuttal.py`](./scripts/rebuttal.py) |

---

## 安装（一行命令，零依赖）

本仓库根目录即为标准 Agent Skill（`SKILL.md`），直接克隆到对应客户端的 `skills` 目录即可生效：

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

### 1. 对话中直接调用

- **广度+深度文献调研**：`用 cs-research-skill 对 "KV cache compression for long-context LLM inference" 做广度和深度论文调研，输出详细报告、BibTeX 和可发选题。`
- **全流程发起论文**：`用 cs-research-skill 启动一篇 LLM Agent 安全（SEC）方向论文，主攻 CCF-A，规划 CCF-B 保底级联。`
- **单阶段直达**：`[direct-mode] 对当前目录 paper/ 和 code/ 做代码-公式-引用一致性审计与双盲脱敏检查。`

### 2. 命令行独立运行

```bash
# 广度+深度真实论文调研（含 2-Hop 引文追踪 + 自动 CCF 标级）
python scripts/survey.py --topic "KV cache compression for long-context LLM inference" --subfield AI --snowball --lang zh --out-dir ./literature

# 选刊推荐与拒稿级联
python scripts/venues.py --recommend --subfield SEC --strength medium
python scripts/venues.py --subfield AI --tier A --cascade

# 初始化论文工作区 & 一键运行投稿前门禁审计
python scripts/workspace.py --dir ./my-paper --title "My CS Paper" --subfield SYS --tier A
python scripts/audit.py --project ./my-paper --anonymity
```

---

## 项目结构

```text
cs-research-skill/
├── SKILL.md           # Agent Skill 入口与 8 阶段路由协议
├── data/              # 272 个计算机全梯度会刊库 (cs_venues_db.json)
├── references/        # 5 份按需加载手册（会刊方向 / 调研选题 / 实验绘图 / 写作去AI / 审计Rebuttal）
├── scripts/           # 7 个纯 Python 3 核心 CLI 脚本 + _checks/ 内部校验模块
└── tests/             # 23 组自动化回归测试（含 6 大方向端到端仿真）
```

---

## 本地测试

```bash
python -m unittest discover -s tests -v
```

## License

[MIT](./LICENSE)

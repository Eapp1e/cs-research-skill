#!/usr/bin/env python3
"""
Initialize a persistent, evidence-locked CS paper project workspace (v2.0).

Upgrades in v2.0:
  - Subfield- & Tier-Adaptive LaTeX section scaffolding covering all 10 CS subfields:
      * SYS / NET: Motivation Observations -> Design (+Alternatives) -> Implementation -> Evaluation (P99)
      * SEC: Threat Model -> Design -> Security Analysis -> Evaluation -> Ethics & Disclosure
      * SEPL: Approach -> Empirical Evaluation (RQ1-RQ3) -> Threats to Validity (4 pillars)
      * THEORY: Informal Main Theorem -> Technical Overview (Proof Roadmap) -> Preliminaries -> Proofs
      * HCI: Formative Study -> System Design -> User Study (IRB & Stats) -> Design Implications
      * CROSS + Tier S (Nature): Results-before-Methods + Data & Code Availability
      * Tier ZH (Chinese T1-T3): Bilingual Abstract + GB/T 7714 + Algorithm/Complexity section
      * AI / DBDM / GM: Standard Conference/Journal 6-section skeleton with Limitations

Zero external dependencies (Python 3.8+ stdlib only).
"""

import argparse
import datetime
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Dict, List, Tuple

VALID_SUBFIELDS = {"SYS", "NET", "SEC", "SEPL", "DBDM", "THEORY", "GM", "AI", "HCI", "CROSS"}
VALID_TIERS = {"S", "A", "B", "C", "ZH", "0"}
VALID_ARCHETYPES = {"L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8"}


def get_section_blueprint(subfield: str, tier: str, lang: str) -> List[Tuple[str, str, str]]:
    """Return list of (filename, section_title, starter_comment) adapted to CS subfield & tier."""
    if lang == "zh" or tier == "ZH":
        return [
            ("00_abstract.tex", "摘要", "% 300-500字中文结构化摘要（问题-方法-结果-结论）+ 对应英文 Abstract\n\\TODO{Draft Chinese & English Abstracts}\n"),
            ("01_introduction.tex", "引言", "% 研究背景 -> 现有工作痛点 -> 核心思想 -> 关键贡献列表（对应章节号）\n\\TODO{Draft Introduction}\n"),
            ("02_related_work.tex", "相关工作", "% 按技术范式 MECE 分组评述国内外前沿文献，每组末尾明确指出本文差异\n\\TODO{Draft Related Work}\n"),
            ("03_method.tex", "问题定义与方法设计", "% 形式化定义、符号表、核心算法伪代码、理论/时间空间复杂度分析\n\\TODO{Draft Method and Complexity Analysis}\n"),
            ("04_experiments.tex", "实验与结果分析", "% 实验环境、基准数据集与基线对比、消融实验、参数敏感性与案例分析（双语图表题）\n\\TODO{Draft Experiments}\n"),
            ("05_conclusion.tex", "结束语", "% 总结贡献、诚实边界说明与未来工作（避免末尾突然自我否定）\n\\TODO{Draft Conclusion}\n"),
        ]

    if subfield == "CROSS" and tier == "S":
        return [
            ("00_abstract.tex", "Abstract", "% Nature-family Abstract: broad scientific problem -> key discovery -> headline evidence -> impact\n\\TODO{Draft Nature-style Abstract}\n"),
            ("01_introduction.tex", "Introduction", "% Accessible to broader scientific readership; crisp tension and central claim\n\\TODO{Draft Introduction}\n"),
            ("02_results.tex", "Results", "% Nature order: Results BEFORE Methods! Multi-panel vector figures + external validation\n\\TODO{Draft Results}\n"),
            ("03_discussion.tex", "Discussion", "% Scientific interpretation, bounded limitations, real-world significance\n\\TODO{Draft Discussion}\n"),
            ("04_methods.tex", "Methods", "% Self-contained protocols, math derivations, statistical tests, compute & datasets\n\\TODO{Draft Methods}\n"),
            ("05_availability.tex", "Data and Code Availability", "% Public repository, Zenodo DOI, dataset licenses & ethics/IRB statement\n\\TODO{Draft Data and Code Availability}\n"),
        ]

    if subfield in ("SYS", "NET"):
        return [
            ("00_abstract.tex", "Abstract", "% 5-sentence systems Abstract (Irene Zhang formula: X is better for Y in Z; zero undefined terms)\n\\TODO{Draft Abstract}\n"),
            ("01_introduction.tex", "Introduction", "% Problem -> Concrete Gaps G1-Gn -> Key Insight -> Numbered Contributions (§ refs)\n\\TODO{Draft Introduction}\n"),
            ("02_background_motivation.tex", "Background and Motivation", "% Define-before-use terminology + Production/Trace Observations O1-O3 driving design\n\\TODO{Draft Background and Motivation}\n"),
            ("03_design.tex", "System Design", "% Architecture Figure first -> Modules -> Explicitly discuss design alternatives & trade-offs\n\\TODO{Draft System Design}\n"),
            ("04_implementation.tex", "Implementation", "% Prototype language, LOC, kernel/hardware integration, engineering decisions\n\\TODO{Draft Implementation}\n"),
            ("05_evaluation.tex", "Evaluation", "% Setup -> E2E Throughput & Tail Latency (P95/P99) -> Microbenchmarks/Ablations -> Scalability -> Overhead\n\\TODO{Draft Evaluation}\n"),
            ("06_related_work.tex", "Related Work", "% Grouped by methodology; explicit differentiation for each group\n\\TODO{Draft Related Work}\n"),
            ("07_conclusion.tex", "Conclusion", "% 3-5 concise takeaway sentences; no new claims\n\\TODO{Draft Conclusion}\n"),
        ]

    if subfield == "SEC":
        return [
            ("00_abstract.tex", "Abstract", "% Problem -> Threat Gap -> Defense/Audit Mechanism -> Verified Attack/Defense Metrics\n\\TODO{Draft Abstract}\n"),
            ("01_introduction.tex", "Introduction", "% Security tension -> Adaptive failure of prior defenses -> Core mechanism -> Contributions\n\\TODO{Draft Introduction}\n"),
            ("02_threat_model.tex", "Threat Model and Assumptions", "% Adversary Goals, Knowledge (white/gray/black-box), Capabilities, Trust Base (TCB)\n\\TODO{Draft Threat Model}\n"),
            ("03_design.tex", "System / Defense Design", "% Core architecture, protocol/algorithm steps, design trade-offs\n\\TODO{Draft Design}\n"),
            ("04_security_analysis.tex", "Security Analysis", "% Formal proof / DP accounting / adaptive adversary bypass resistance analysis\n\\TODO{Draft Security Analysis}\n"),
            ("05_evaluation.tex", "Evaluation", "% Attack success / TPR@low-FPR (1e-3), adaptive attacks, runtime/memory overhead\n\\TODO{Draft Evaluation}\n"),
            ("06_ethics_disclosure.tex", "Ethics and Responsible Disclosure", "% IRB approval, 90-day coordinated disclosure, benign isolated testing\n\\TODO{Draft Ethics and Responsible Disclosure}\n"),
            ("07_related_work.tex", "Related Work", "% Grouped by attack/defense class\n\\TODO{Draft Related Work}\n"),
            ("08_conclusion.tex", "Conclusion", "% Crisp summary & bounded security guarantees\n\\TODO{Draft Conclusion}\n"),
        ]

    if subfield == "SEPL":
        return [
            ("00_abstract.tex", "Abstract", "% Problem -> Gap -> Tool/Formalism -> Quantitative Results across Benchmarks\n\\TODO{Draft Abstract}\n"),
            ("01_introduction.tex", "Introduction", "% Software/PL bottleneck -> Concrete example -> Approach -> Contributions & Artifact availability\n\\TODO{Draft Introduction}\n"),
            ("02_background.tex", "Motivating Example and Background", "% Concrete running code example illustrating why prior tools/type systems fail\n\\TODO{Draft Background}\n"),
            ("03_approach.tex", "Approach / Formalization", "% Architecture OR formal syntax, semantics & soundness proof roadmap\n\\TODO{Draft Approach}\n"),
            ("04_evaluation.tex", "Empirical Evaluation", "% Explicit RQ1-RQ3 -> Benchmarks -> Statistical tests (Wilcoxon + Cliff's delta)\n\\TODO{Draft Empirical Evaluation}\n"),
            ("05_threats_to_validity.tex", "Threats to Validity", "% Mandatory 4 pillars: Internal, External, Construct, and Conclusion Validity\n\\TODO{Draft Threats to Validity}\n"),
            ("06_related_work.tex", "Related Work", "% Grouped by methodology\n\\TODO{Draft Related Work}\n"),
            ("07_conclusion.tex", "Conclusion", "% Concise synthesis & ACM Artifact Badge pointers\n\\TODO{Draft Conclusion}\n"),
        ]

    if subfield == "THEORY":
        return [
            ("00_abstract.tex", "Abstract", "% Problem -> Tight Upper/Lower Bound Theorem -> Key Proof Technique\n\\TODO{Draft Abstract}\n"),
            ("01_introduction.tex", "Introduction", "% Informal Main Theorem(s) + Prior Bounds Comparison Table (n, m, d, eps, delta)\n\\TODO{Draft Introduction}\n"),
            ("02_technical_overview.tex", "Technical Overview (Proof Roadmap)", "% High-level bottleneck, why naive attempts fail, exact proof intuition before formal lemmas\n\\TODO{Draft Technical Overview}\n"),
            ("03_preliminaries.tex", "Preliminaries and Notation", "% Formal model, exact definitions, notation table\n\\TODO{Draft Preliminaries}\n"),
            ("04_main_results.tex", "Main Algorithm and Formal Proofs", "% Modular Lemmas -> Main Theorem (no hand-waved edge cases)\n\\TODO{Draft Main Results}\n"),
            ("05_conclusion.tex", "Open Problems and Conclusion", "% Tightness gaps & open theoretical questions\n\\TODO{Draft Conclusion}\n"),
        ]

    if subfield == "HCI":
        return [
            ("00_abstract.tex", "Abstract", "% Human-centered tension -> System/Study Design -> Quantitative + Qualitative Findings\n\\TODO{Draft Abstract}\n"),
            ("01_introduction.tex", "Introduction", "% User need -> Limitation of existing interfaces -> Design/Study contribution\n\\TODO{Draft Introduction}\n"),
            ("02_related_work.tex", "Related Work", "% Thematic synthesis of HCI/CSCW/UbiComp prior art\n\\TODO{Draft Related Work}\n"),
            ("03_formative_design.tex", "Formative Study and Design Goals", "% Need-finding insights -> Design Goals DG1-DGk\n\\TODO{Draft Formative Study}\n"),
            ("04_system.tex", "Interactive System Design", "% Interface walkthrough, interaction mechanisms & implementation\n\\TODO{Draft System Design}\n"),
            ("05_user_study.tex", "User Study", "% IRB, recruitment/demographics, counterbalanced protocol, ANOVA/mixed-effects + thematic quotes (P1-Pn)\n\\TODO{Draft User Study}\n"),
            ("06_discussion.tex", "Discussion, Design Implications and Limitations", "% Actionable design implications, ethical reflection, scope limits\n\\TODO{Draft Discussion}\n"),
            ("07_conclusion.tex", "Conclusion", "% Concise summary\n\\TODO{Draft Conclusion}\n"),
        ]

    # Default: AI / DBDM / GM / general CROSS
    return [
        ("00_abstract.tex", "Abstract", "% 5-sentence Abstract (150-250 words; concrete tension -> insight -> mechanism -> headline numbers)\n\\TODO{Draft Abstract}\n"),
        ("01_introduction.tex", "Introduction", "% 6-paragraph Intro: Territory -> Gap -> Insight -> Approach -> Evidence -> Contributions\n\\TODO{Draft Introduction}\n"),
        ("02_related_work.tex", "Related Work", "% MECE thematic groups with explicit positioning contrast\n\\TODO{Draft Related Work}\n"),
        ("03_method.tex", "Methodology", "% Problem Formulation + Need -> Mechanism -> Property + Complexity\n\\TODO{Draft Method}\n"),
        ("04_experiments.tex", "Experiments", "% Organized by RQs / Claims: Main Table, Ablations, Efficiency/Cost, Failure Analysis\n\\TODO{Draft Experiments}\n"),
        ("05_conclusion.tex", "Limitations and Conclusion", "% Honest bounded Limitations + crisp Conclusion\n\\TODO{Draft Limitations and Conclusion}\n"),
    ]


def build_main_tex(title: str, sections: List[Tuple[str, str, str]], is_zh: bool) -> str:
    doc_cls = r"\documentclass[UTF8,a4paper,10pt]{ctexart}" if is_zh else r"\documentclass[10pt]{article}"
    input_enc = "" if is_zh else "\\usepackage[utf8]{inputenc}\n"
    author = "匿名作者" if is_zh else "Anonymous Author(s)"
    bib_style = "gbt7714-numerical" if is_zh else "plain"

    lines = [
        doc_cls,
        input_enc + r"\usepackage{amsmath,amssymb,amsthm}",
        r"\usepackage{graphicx}",
        r"\usepackage{booktabs}",
        r"\usepackage{hyperref}",
        r"\hypersetup{pdfauthor={}, pdftitle={}}",
        r"\newcommand{\TODO}[1]{\textbf{[TODO: #1]}}",
        "",
        f"\\title{{{title}}}",
        f"\\author{{{author}}}",
        r"\date{}",
        "",
        r"\begin{document}",
        r"\maketitle",
        "",
    ]

    for fname, sec_title, _ in sections:
        stem = fname[:-4]
        if fname.startswith("00_abstract"):
            lines.extend([r"\begin{abstract}", f"\\input{{sections/{stem}}}", r"\end{abstract}", ""])
        else:
            lines.extend([f"\\section{{{sec_title}}}", f"\\label{{sec:{stem}}}", f"\\input{{sections/{stem}}}", ""])

    lines.extend([f"\\bibliographystyle{{{bib_style}}}", r"\bibliography{refs}", r"\end{document}", ""])
    return "\n".join(lines)


def write_if_missing(path: Path, content: str, force: bool = False) -> bool:
    if path.exists() and not force:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True


def generate_dissemination_pack(root: Path, minutes: int = 12, force: bool = False) -> Dict[str, object]:
    """Generate Stage 8 Assertion-Evidence Beamer deck, 3-column Poster layout & timed Oral Talk Script."""
    state_p = root / "paper_state.json"
    state = json.loads(state_p.read_text(encoding="utf-8")) if state_p.exists() else {}
    title = str(state.get("project_title") or root.name)
    venue = str(state.get("venue_plan", {}).get("primary", {}).get("name") or "Conference")
    sf = str(state.get("cs_subfield") or "CS")
    is_zh = str(state.get("language") or "en") == "zh"

    story_txt = (root / "paper_story.md").read_text(encoding="utf-8", errors="replace") if (root / "paper_story.md").exists() else ""
    claim_m = re.search(r"\*\*One-Sentence Claim\*\*:\s*`([^`]+)`", story_txt)
    core_claim = claim_m.group(1) if claim_m else f"{title}: [TODO: core assertion takeaway]"

    abs_p = root / "paper" / "sections" / "00_abstract.tex"
    abs_txt = abs_p.read_text(encoding="utf-8", errors="replace").strip() if abs_p.exists() else ""
    abs_clean = re.sub(r"\\[a-zA-Z]+\{([^}]*)\}", r"\1", re.sub(r"(?<!\\)%.*", "", abs_txt)).strip()[:320]

    figs = sorted(list((root / "figures" / "out").glob("*.pdf")) + list((root / "figures" / "out").glob("*.png"))) if (root / "figures" / "out").exists() else []
    main_fig = f"../figures/out/{figs[0].name}" if figs else ""

    slides_dir = root / "slides"
    slides_dir.mkdir(parents=True, exist_ok=True)
    total_words = max(350, minutes * 130)

    # 1. Assertion-Evidence Beamer Deck (white clean academic theme, full-sentence takeaway titles)
    fig_block = (
        f"  \\centering\n  \\includegraphics[width=0.88\\linewidth,height=0.65\\textheight,keepaspectratio]{{{main_fig}}}\n"
        if main_fig
        else "  \\centering\n  \\fbox{\\parbox{0.8\\linewidth}{\\centering\\vspace{2em}[Insert Primary Quantitative Figure / Architecture PDF]\\vspace{2em}}}\n"
    )
    beamer_pkg = "\\usepackage{ctex}\n" if is_zh else ""
    deck_tex = (
        "% Assertion-Evidence Academic Beamer Deck (clean white theme, 16:9)\n"
        "\\documentclass[aspectratio=169,11pt]{beamer}\n"
        "\\usetheme{metropolis}\n"
        "\\setbeamercolor{background canvas}{bg=white}\n"
        f"{beamer_pkg}"
        "\\usepackage{graphicx}\n\\usepackage{booktabs}\n\n"
        f"\\title{{{title}}}\n"
        f"\\subtitle{{{venue} ({sf})}}\n"
        "\\author{[Authors]}\n"
        "\\date{\\today}\n\n"
        "\\begin{document}\n"
        "\\maketitle\n\n"
        "% Slide 1: Problem & Bottleneck (Assertion Title)\n"
        "\\begin{frame}{Existing approaches fail under [TODO: Core Bottleneck]}\n"
        f"  {abs_clean or '[State the concrete limitation + root cause in <=25 words, paired with a motivating visual.]'}\n"
        "\\end{frame}\n\n"
        "% Slide 2: Core Insight & Architecture\n"
        f"\\begin{{frame}}{{{core_claim[:90]}}}\n"
        "  \\begin{itemize}\n"
        "    \\item \\textbf{Key Insight}: [TODO: 1-line mechanism delta]\n"
        "    \\item \\textbf{Architecture}: [TODO: link Draw.io / vector overview diagram]\n"
        "  \\end{itemize}\n"
        "\\end{frame}\n\n"
        "% Slide 3: Headline Quantitative Evidence\n"
        "\\begin{frame}{Our method outperforms strong baselines on [TODO: Primary Metric]}\n"
        f"{fig_block}"
        "\\end{frame}\n\n"
        "% Slide 4: Ablations & Takeaways\n"
        "\\begin{frame}{Ablations confirm every module contributes; code is open-source}\n"
        "  \\begin{itemize}\n"
        "    \\item \\textbf{Ablation Takeaway}: [TODO: component removal delta]\n"
        "    \\item \\textbf{Artifact / Code}: [TODO: GitHub URL + QR code]\n"
        "  \\end{itemize}\n"
        "\\end{frame}\n"
        "\\end{document}\n"
    )

    # 2. NeurIPS Paper2Poster-style Hierarchical 3-Column Poster Layout
    poster_md = (
        f"# Academic Poster Layout Spec: {title}\n\n"
        f"- **Venue**: `{venue}` (`{sf}`) · **Recommended Size**: `A0 Landscape (1189 x 841 mm)` · **Visual Ratio Target**: `>=50% figures/tables, <=300 words total`\n\n"
        "## Top Takeaway Banner (Full Width)\n"
        f"- **Headline Assertion**: {core_claim}\n"
        "- **30-Second Elevator Pitch**: `[1 sentence problem -> 1 sentence mechanism -> 1 headline verified number]`\n\n"
        "## 3-Column Visual Grid\n"
        "| Column 1 (Problem & Motivation, 28%) | Column 2 (Method & Architecture, 40%) | Column 3 (Verified Results & Artifact, 32%) |\n"
        "| :--- | :--- | :--- |\n"
        f"| - Concrete bottleneck visual<br/>- Root cause in 2 short bullets | - Vector architecture diagram (`figures/out/`)<br/>- Core equation / module triad (Design -> Why -> Gain) | - Primary figure (`{figs[0].name if figs else 'main_plot.pdf'}`)<br/>- Compact 4-row booktabs main table<br/>- QR code to paper & code repo |\n"
    )

    # 3. Timed Oral Talk Script (130 wpm calibration)
    w_s1 = int(total_words * 0.20)
    w_s2 = int(total_words * 0.30)
    w_s3 = int(total_words * 0.35)
    w_s4 = total_words - w_s1 - w_s2 - w_s3
    script_md = (
        f"# Timed Oral Presentation Script: {title}\n\n"
        f"- **Target Duration**: `{minutes} min` · **Speaking Pace**: `~130 wpm` · **Word Budget**: `~{total_words} words`\n\n"
        f"## Slide 1 — Problem & Tension (~{round(minutes * 0.20, 1)} min, ~{w_s1} words)\n"
        "- Hook with the concrete failure mode; avoid reading background slides verbatim.\n\n"
        f"## Slide 2 — Core Insight & Method (~{round(minutes * 0.30, 1)} min, ~{w_s2} words)\n"
        f"- Core assertion: `{core_claim}`\n- Walk through the architecture diagram left-to-right.\n\n"
        f"## Slide 3 — Main Results & Visual Proof (~{round(minutes * 0.35, 1)} min, ~{w_s3} words)\n"
        "- Point directly to axes, baseline gap, and statistical significance before switching slides.\n\n"
        f"## Slide 4 — Ablation, Scope & Closing (~{round(minutes * 0.15, 1)} min, ~{w_s4} words)\n"
        "- Summarize 1 memorable takeaway + invite questions with QR code visible.\n\n"
        "## Anticipated Q&A Backup Bullets\n"
        "- **Q1 (Baseline / Overhead)**: `[Link to exact ablation / latency table]`\n"
        "- **Q2 (Failure Boundaries)**: `[State honest scope boundary from Limitations]`\n"
    )

    write_if_missing(slides_dir / "deck.tex", deck_tex, force)
    write_if_missing(slides_dir / "poster_layout.md", poster_md, force)
    write_if_missing(slides_dir / "talk_script.md", script_md, force)
    return {
        "project": str(root),
        "minutes": minutes,
        "word_budget": total_words,
        "outputs": [str(slides_dir / "deck.tex"), str(slides_dir / "poster_layout.md"), str(slides_dir / "talk_script.md")],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Scaffold a subfield-adaptive CS paper workspace & Stage 8 dissemination assets (v3.0).")
    parser.add_argument("--dir", "-d", type=Path, required=True, help="Target project directory")
    parser.add_argument("--title", default="", help="Working paper title (required unless --disseminate is set)")
    parser.add_argument("--subfield", "-s", default="AI", help="CS subfield (SYS/NET/SEC/SEPL/DBDM/THEORY/GM/AI/HCI/CROSS)")
    parser.add_argument("--tier", "-t", default="A", help="Target venue tier (S/A/B/C/ZH/0)")
    parser.add_argument("--venue", default="[TODO: Target Venue]", help="Primary target venue name (e.g., NeurIPS, OSDI, TPAMI, CJC)")
    parser.add_argument("--deadline", default="", help="Optional exact submission deadline YYYY-MM-DD (anchors submission_timeline.md & work_plan.md)")
    parser.add_argument("--archetype", "-a", default="L1", help="Paper archetype (L1-L8)")
    parser.add_argument("--lang", "-l", default="en", choices=["en", "zh"], help="Manuscript language")
    parser.add_argument("--double-blind", action="store_true", default=True, help="Mark venue as double-blind")
    parser.add_argument("--disseminate", action="store_true", help="Generate Stage 8 Beamer deck, Poster layout & timed Talk Script into slides/")
    parser.add_argument("--minutes", type=int, default=12, help="Target oral talk length in minutes for --disseminate (default: 12)")
    parser.add_argument("--force", action="store_true", help="Overwrite existing starter files")
    args = parser.parse_args()

    if args.disseminate:
        res = generate_dissemination_pack(args.dir.resolve(), minutes=args.minutes, force=args.force)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if not args.title:
        print("ERROR: --title is required when initializing a workspace.", file=sys.stderr)
        return 2

    sf = args.subfield.upper()
    tr = args.tier.upper()
    arch = args.archetype.upper()

    if sf not in VALID_SUBFIELDS:
        print(f"ERROR: Invalid subfield '{sf}'. Valid: {sorted(VALID_SUBFIELDS)}", file=sys.stderr)
        return 2
    if tr not in VALID_TIERS:
        print(f"ERROR: Invalid tier '{tr}'. Valid: {sorted(VALID_TIERS)}", file=sys.stderr)
        return 2
    if arch not in VALID_ARCHETYPES:
        print(f"ERROR: Invalid archetype '{arch}'. Valid: {sorted(VALID_ARCHETYPES)}", file=sys.stderr)
        return 2
    if args.deadline.strip():
        try:
            datetime.date.fromisoformat(args.deadline.strip())
        except ValueError as e:
            print(f"ERROR: Invalid --deadline '{args.deadline}' (expected YYYY-MM-DD): {e}", file=sys.stderr)
            return 2

    root = args.dir.resolve()
    for sd in ("literature", "experiments/results", "figures/out", "paper/sections", "paper/tables", "reviews", "submission", "rebuttal"):
        (root / sd).mkdir(parents=True, exist_ok=True)

    today = datetime.date.today().isoformat()
    is_zh = args.lang == "zh" or tr == "ZH"
    sections = get_section_blueprint(sf, tr, "zh" if is_zh else "en")

    state = {
        "schema_version": "1.1",
        "project_title": args.title,
        "created_at": today,
        "cs_subfield": sf,
        "paper_archetype": arch,
        "language": "zh" if is_zh else "en",
        "venue_plan": {
            "primary": {
                "name": args.venue,
                "tier": tr,
                "double_blind": bool(args.double_blind and not is_zh),
                "target_deadline": args.deadline.strip() or "[TODO: YYYY-MM-DD]",
            },
            "stretch": {"name": "[TODO]", "tier": "S" if tr == "A" else tr},
            "backup": {"name": "[TODO]", "tier": "B" if tr in ("S", "A") else "C"},
        },
        "current_stage": "S0",
        "gates_approved": {
            "gate_1_research_contract": False,
            "gate_2_experiment_integrity": False,
            "gate_3_draft_complete": False,
            "gate_4_pre_submission_audit": False,
            "gate_5_submission_or_rebuttal": False,
        },
        "sections_blueprint": [f for f, _, _ in sections],
        "review_rounds_completed": 0,
        "history": [{"date": today, "event": "workspace_initialized", "stage": "S0"}],
    }
    write_if_missing(root / "paper_state.json", json.dumps(state, indent=2, ensure_ascii=False) + "\n", args.force)

    inline_templates = {
        root / "research_contract.md": '# Research Contract (`GATE 1`)\n\n> Lock this contract with explicit human approval before executing major experiments or drafting the manuscript.\n\n## 1. Identity & Target Venues\n- **Working Title**: `[TODO: crisp, concrete title]`\n- **CS Subfield**: `[SYS | NET | SEC | SEPL | DBDM | THEORY | GM | AI | HCI | CROSS]`\n- **Paper Archetype**: `[L1 Method | L2 System | L3 Empirical Law | L4 Audit/Measurement | L5 Mechanism | L6 Theory | L7 Benchmark/Resource | L8 Survey/SoK]`\n- **Language & Format**: `[EN LaTeX | ZH LaTeX | ZH Word | EN Typst]`\n- **Target Venue Ladder** *(verify latest official CFP & CCF 7th Ed. 2026 PDF)*:\n  - **Primary Target**: `[Venue Name — Tier ?]` (Deadline: `YYYY-MM-DD`, Page limit: `?`, Double-blind: `Yes/No`)\n  - **Stretch Target**: `[Venue Name — Tier ?]`\n  - **Backup / Cascade Target**: `[Venue Name — Tier ?]`\n\n## 2. Original User Direction (Verbatim)\n> [Paste user\'s exact initial direction/constraints verbatim here so intent never drifts.]\n\n## 3. Core Scientific Framing\n- **Research Tension**: What specific bottleneck or unmet requirement makes this problem important right now?\n- **Root Cause**: Why do dominant prior approaches fail on this tension?\n- **Contribution Delta (No Buzzwords)**: Delete the method name and "novel"—what exact mechanism, representation, proof, or system design changes?\n- **Closest 3 Prior Works & Checkable Difference**:\n  1. `[Author et al., Venue Year]` — Differs because `...`\n  2. `[Author et al., Venue Year]` — Differs because `...`\n  3. `[Author et al., Venue Year]` — Differs because `...`\n\n## 4. Testable Hypotheses & Falsification Pilot\n- **Primary Hypothesis ($H_1$)**: `If [mechanism M] resolves [cause C], then [metric Y] improves by >= [delta] on [regime R] under equal budget [B].`\n- **Strongest Alternative Explanation ($H_0$)**: What simpler confounder could fake the gain?\n- **48-Hour Kill Test (Cheapest Decisive Pilot)**: Exact small-scale experiment that could falsify $H_1$.\n- **Compute / Time / Data Constraints**: `[e.g., 4x A100 for 5 days; open datasets only; IRB required?]`\n\n## 5. Planned Contributions ($C_1 \\dots C_k$)\n- **C1**: `[Concrete, testable contribution mapped to §Method + §Eval]`\n- **C2**: `[...]`\n- **C3**: `[...]`\n\n## 6. Human Approval Sign-Off\n- [ ] Scope, venue tier, and falsification plan reviewed and approved by author (`Date: YYYY-MM-DD`).\n',
        root / "claim_evidence_map.md": '# Claim–Evidence Traceability Matrix\n\n> Every major claim in Title, Abstract, Introduction, Method, Experiments, and Conclusion MUST map 1-to-1 to a verified artifact (`experiments/results/*`, `code/*`, proof theorem, or L3-verified citation). Any row without verified evidence MUST keep status `TODO` and remain marked `[TODO]` / `\\TODO{}` in the manuscript.\n\n| Claim ID | Section | Exact Manuscript Claim | Headline Number(s) | Evidence Artifact / Source Path | Metric Scope & Conditions | Audit Status |\n| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n| `C1` | Abstract / §1 | `[TODO: state primary claim]` | `[TODO]` | `experiments/results/main.json` | `[e.g., 3 seeds, dataset X, equal FLOPs]` | `TODO` |\n| `C2` | §3 / §4.2 | `[TODO: ablation mechanism claim]` | `[TODO]` | `experiments/results/ablation.json` | `[component removed, identical setup]` | `TODO` |\n| `C3` | §4.3 | `[TODO: efficiency / cost claim]` | `[TODO]` | `experiments/results/profile.json` | `[exact GPU model, batch size, P99]` | `TODO` |\n\n## Unresolved `[TODO]` & Risk Ledger\n- `[TODO]` List any missing baseline, unverified citation, or pending statistical test here before submission.\n',
        root / "rebuttal" / "rebuttal_matrix.md": '# Conditional-Persuasion Rebuttal Matrix $P(Z=1 \\mid X, Y)$\n\n> Read ALL external reviews before drafting any single response. Never fabricate rebuttal numbers—mark unexecuted runs `[TO RUN: ...]`.\n\n## 1. Cross-Reviewer Summary & Shared Concerns\n| Reviewer | Score / Conf | Diagnosed Mindset ($X$) | Identifying Phrases | Recommended Strategy Vector ($Y$) |\n| :--- | :--- | :--- | :--- | :--- |\n| **R1** | `? / ?` | `[X1 Open / X2 Skim / X3 Skeptic / X4 Harsh / X5 Purist]` | `"..."` | `...` |\n| **R2** | `? / ?` | `...` | `"..."` | `...` |\n| **R3** | `? / ?` | `...` | `"..."` | `...` |\n\n### Shared Concerns (Candidate for Global / Common Response)\n- **G1**: `[Concern raised by ≥2 reviewers]` → `[Single crisp data-backed resolution]`\n\n---\n\n## 2. Per-Concern Execution Plan\n\n### `R1.W1`: [Short Concern Title]\n- **Concern Type**: `[misunderstanding | evidence_gap | novelty_positioning | baseline_fairness | scope_claim | theory_proof | efficiency_cost | writing_clarity | ethics_repro]`\n- **Mindset-Calibrated Strategy**: `[Tailored to R1\'s cluster X]`\n- **Direct Answer (Sentence 1)**: `[Bottom-line answer up front]`\n- **Evidence Pointer**: `[Existing Table/§ OR New Experiment Result / [TO RUN]]`\n- **Concrete Manuscript Edit**: `[Exact section/table/lines to revise in camera-ready/revision]`\n- **Tone Guardrail (Avoid)**: `[No "you misunderstood", no defensive hedging, no unverified over-promise]`\n\n---\n\n## 3. Pre-Submit Rebuttal Integrity Checklist\n- [ ] Every numbered Weakness and Question from every reviewer is explicitly addressed.\n- [ ] Zero fabricated or estimated numbers (`[TO RUN]` resolved or honestly scoped out).\n- [ ] Zero defensive / blaming phrasing.\n- [ ] Strict venue character / word / page limits verified.\n- [ ] For journal R&R: `latexdiff` highlighted revision PDF + clean manuscript synced 100%.\n',
    }
    for dst_path, body in inline_templates.items():
        write_if_missing(dst_path, body, args.force)

    write_if_missing(
        root / "work_plan.md",
        f"# Detailed Execution Plan: {args.title}\n\n"
        f"- **Subfield / Archetype / Tier**: `{sf}` / `{arch}` / `Tier {tr}` (`{args.venue}`)\n"
        f"- **Created**: `{today}`\n\n"
        "## 1. Stage-by-Stage Execution Roadmap & Quantitative Acceptance Criteria\n"
        "| Stage | Planned Tasks | Primary Script / Tool | Target Deliverable | Quantitative Acceptance Gate | Status |\n"
        "| :--- | :--- | :--- | :--- | :--- | :---: |\n"
        "| **S0** | Venue ladder, workspace & format lock | `scripts/venues.py`, `scripts/workspace.py` | `paper_state.json` | 0 DB errors; stretch/target/backup locked | `DONE` |\n"
        "| **S1** | 5-dim idea evaluation & falsification test | `scripts/audit.py --stage S1` | `idea_card.md`, `research_contract.md` | Min dim >= 3, mean >= 3.8, `PASS` | `PENDING` |\n"
        "| **S2** | Broad+deep survey, 2-hop snowball & MECE | `scripts/survey.py`, `scripts/audit.py --stage S2` | `literature/deep_survey_report.md`, `survey_refs.bib` | >= 30 screened papers, 0 BibTeX errors, 0 `[DEEP-READ]` | `PENDING` |\n"
        "| **S3** | Multi-seed experiments, ablations & stats | `scripts/stats.py` | `experiments/protocol.md`, `paper/tables/*.tex` | >= 3 seeds, CI + p-value verified, 0 log drift | `PENDING` |\n"
        "| **S4** | Claim-evidence lock & vector figures QA | `scripts/figures.py` | `claim_evidence_map.md`, `figures/*.pdf` | 100% claim coverage, 0 layout/overlap issues | `PENDING` |\n"
        "| **S5** | Full-section drafting, anti-defensive & de-AI | `scripts/_checks/draft.py` | `paper/main.tex`, `paper/sections/*.tex` | 0 blocking prose/ref/term errors | `PENDING` |\n"
        "| **S6** | Multi-gate audit & 5-seat simulated review | `scripts/audit.py --stage S6` | `reviews/audit_bundle.md`, `reviews/panel_review.md` | Readiness >= 90/100, 0 P0 defects | `PENDING` |\n"
        "| **S7** | Double-blind scrub, submit & rebuttal | `scripts/rebuttal.py`, `scripts/audit.py --stage S7B` | `submission/`, `rebuttal/rebuttal_matrix.md` | 0 anonymity leaks; 100% concerns addressed | `PENDING` |\n"
        "| **S8** | Camera-ready, artifact check & slides | `scripts/audit.py --stage S8` | `camera_ready/`, `artifact_checklist.md` | 0 secret leaks; repro checklist passed | `PENDING` |\n\n"
        "## 2. Resource, Compute & Timeline Budget\n"
        f"- **Deadline**: `{args.deadline.strip() or '[TODO: YYYY-MM-DD]'}` (see `submission_timeline.md`) · **Compute**: `[TODO: GPUs / hours]` · **Key Dependencies**: `[TODO]`\n\n"
        "## 3. Risk Register & Fallbacks\n"
        "| Risk | Impact | Mitigation / Fallback |\n"
        "| :--- | :---: | :--- |\n"
        "| Main hypothesis falsified in 48h kill test | High | Pivot mechanism or re-scope to measurement/analysis archetype (`L3`/`L4`) |\n"
        "| Compute / deadline overrun | Medium | Prioritize core main-table + key ablation; cascade to next venue tier via `venues.py --cascade` |\n",
        args.force,
    )
    write_if_missing(
        root / "evaluation_log.md",
        f"# Stage Evaluation & Quality Ledger: {args.title}\n\n"
        "> Record an objective quantitative + qualitative evaluation after every completed stage or iteration.\n\n"
        "## 1. Milestone Evaluation History\n"
        "| Stage / Round | Date | Req. Coverage | Deterministic Script Metrics | Soundness | Evidence | Completeness | Venue-Fit | Clarity | Blocking Issues | Decision |\n"
        "| :--- | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |\n"
        f"| `S0 Init` | `{today}` | `PASS` | `workspace.py` exit 0 ({len(sections)} sections) | `-` | `-` | `5/5` | `5/5` | `-` | `0` | `PROCEED` |\n\n"
        "## 2. Detailed Stage Assessments & Iteration Deltas\n"
        "<!-- Append per-stage evaluation notes: verified wins, remaining [TODO] gaps, weak spots, and concrete next actions. -->\n",
        args.force,
    )

    write_if_missing(
        root / "idea_card.md",
        f"# Idea Card: {args.title}\n\n## Original User Query (Verbatim)\n> [TODO: paste exact prompt]\n\n"
        "## 5-Dimensional Evaluation (1-5)\n- Problem Significance & Tension: `/5`\n- Core Mechanism Delta: `/5`\n"
        "- Causal / Theoretical Soundness: `/5`\n- Resource Feasibility: `/5`\n- Defensibility vs Prior Art: `/5`\n\n"
        "## 48-Hour Falsification Kill Test\n- Hypothesis H1: `[TODO]`\n- Null Explanation H0: `[TODO]`\n",
        args.force,
    )
    write_if_missing(
        root / "paper_story.md",
        f"# Paper Story: {args.title}\n\n"
        "- **One-Sentence Claim**: `We show that [TODO] achieves [TODO] under [TODO], because [TODO].`\n"
        "- **Research Tension**: `[TODO]`\n"
        "- **Contribution Delta (No Buzzwords)**: `[TODO]`\n"
        "- **Memorable Handle**: `[TODO]`\n"
        "- **Headline Numbers (Verified Only)**: `[TODO]`\n",
        args.force,
    )
    write_if_missing(
        root / "literature" / "evidence_ledger.json",
        json.dumps({"schema_version": "1.0", "search_cutoff": today, "entries": []}, indent=2) + "\n",
        args.force,
    )
    write_if_missing(
        root / "literature" / "positioning.md",
        "# Literature Positioning Matrix\n\n| Work | Venue & Year | Mechanism | Assumption | Gap Addressed by Us |\n"
        "| :--- | :--- | :--- | :--- | :--- |\n| `[TODO]` | | | | |\n",
        args.force,
    )
    write_if_missing(
        root / "experiments" / "protocol.md",
        "# Experiment Protocol\n\n## 1. Datasets / Benchmarks & Splits\n- `[TODO]`\n\n"
        "## 2. Fair Baselines (Same Budget / Same Step)\n- `[TODO]`\n\n"
        "## 3. Ablations Mapped to Claims\n- `[TODO]`\n\n"
        "## 4. Resource Accounting & Statistical Tests\n- Seeds: `>=3`; Metrics: `mean +- std`; Hardware: `[TODO]`\n",
        args.force,
    )
    write_if_missing(
        root / "experiments" / "results.tsv",
        "run_id\tparent_run_id\ttimestamp\thypothesis\tchange_summary\tprimary_metric\tbaseline_delta\tseed_n\tdecision\tnotes\n",
        args.force,
    )

    write_if_missing(root / "paper" / "main.tex", build_main_tex(args.title, sections, is_zh), args.force)
    write_if_missing(root / "paper" / "refs.bib", "% Verified BibTeX entries (DBLP / Crossref / arXiv / CNKI)\n", args.force)

    for fname, _, body in sections:
        write_if_missing(root / "paper" / "sections" / fname, body, args.force)

    # Auto-generate venue-accurate end-to-end submission_timeline.md (S0 -> S8)
    tl_content = ""
    if args.venue and not args.venue.startswith("[TODO"):
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import venues as venues_mod

            db_p = Path(__file__).resolve().parent.parent / "data" / "cs_venues_db.json"
            v_list = venues_mod.load_db(db_p)["venues"] if db_p.exists() else []
            v_rec = venues_mod.resolve_venue(v_list, args.venue, fallback_lang="zh" if is_zh else "en")
            tl_lang = "zh" if is_zh else "en"
            tl_data = venues_mod.build_submission_timeline_data(v_rec, deadline_str=args.deadline.strip(), lang=tl_lang)
            tl_content = venues_mod.render_submission_timeline_md(tl_data, lang=tl_lang) + "\n"
        except Exception:
            tl_content = ""
    if not tl_content:
        tl_content = (
            f"# Submission Timeline & Milestones: {args.title}\n\n"
            f"Run `python scripts/venues.py --venue <TARGET_VENUE> --timeline --deadline YYYY-MM-DD --out submission_timeline.md` "
            "to populate exact calendar milestones, portal policies, and zero-desk-reject checklists.\n"
        )
    write_if_missing(root / "submission_timeline.md", tl_content, args.force)

    print(f"Initialized CS paper workspace at: {root}")
    print(f"  Subfield={sf} | Archetype={arch} | Tier={tr} | Lang={'zh' if is_zh else 'en'} | Sections={len(sections)}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())

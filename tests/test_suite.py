#!/usr/bin/env python3
"""
Permanent Unit & 6-Scenario Full-Lifecycle Regression Suite for `cs-research-skill` (v0.1.0).
Covers all 16 deterministic Python scripts, 274-venue DB (verified 2026-12), broad+deep paper survey engine,
progressive-disclosure compliance, and 6 cross-subfield E2E simulations.

Run with:
    python -m unittest discover -s tests -v
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT
SCRIPTS_DIR = SKILL_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))


def run_cli(script_name: str, *args: str):
    cmd = [sys.executable, str(SCRIPTS_DIR / script_name), *args]
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


class TestSkillCompliance(unittest.TestCase):
    def test_skill_md_frontmatter_and_progressive_disclosure(self):
        skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill_md.startswith("---\nname: cs-research-skill\n"))
        self.assertIn("description:", skill_md[:1200])
        self.assertLessEqual(len(skill_md.splitlines()), 160, "SKILL.md must stay lean for progressive disclosure")

    def test_all_relative_links_resolve(self):
        md_files = [SKILL_DIR / "SKILL.md", REPO_ROOT / "README.md", *sorted((SKILL_DIR / "references").glob("*.md"))]
        if (REPO_ROOT / "README_EN.md").exists():
            md_files.append(REPO_ROOT / "README_EN.md")
        for md in md_files:
            txt = md.read_text(encoding="utf-8")
            for lk in re.findall(r"\]\(((?:\.\./|\./)[^)#]+)\)", txt):
                resolved = (md.parent / lk).resolve()
                self.assertTrue(resolved.exists(), f"Broken link '{lk}' in {md}")

    def test_cp1252_utf8_cli_safety(self):
        env = dict(os.environ)
        env["PYTHONIOENCODING"] = "cp1252"
        cmd = [sys.executable, str(SCRIPTS_DIR / "venues.py"), "--recommend", "--subfield", "SEPL", "--pref", "zh"]
        r = subprocess.run(cmd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("软件学报", r.stdout)


class TestVenueDatabaseAndAdvisor(unittest.TestCase):
    def test_validate_db_zero_errors_zero_warnings(self):
        p = run_cli("venues.py", "--validate-db")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("Errors: 0 | Warnings: 0 | Passed: True", p.stdout)

    def test_filters_cascade_and_recommend(self):
        p_ccf = run_cli("venues.py", "--subfield", "AI", "--ccf", "A", "--json")
        self.assertEqual(p_ccf.returncode, 0)
        abbrs = {v["abbr"] for v in json.loads(p_ccf.stdout)}
        self.assertTrue({"NeurIPS", "ICML", "ICLR", "CVPR", "ACL"}.issubset(abbrs))

        p_rec = run_cli("venues.py", "--recommend", "--subfield", "HCI", "--strength", "medium", "--max-turnaround", "4")
        self.assertEqual(p_rec.returncode, 0)
        self.assertIn("UIST", p_rec.stdout)
        self.assertIn("TOCHI", p_rec.stdout)

        p_zh = run_cli("venues.py", "--recommend", "--subfield", "SEPL", "--pref", "zh")
        self.assertEqual(p_zh.returncode, 0)
        self.assertIn("软件学报", p_zh.stdout)

        p_cas = run_cli("venues.py", "--subfield", "SEC", "--tier", "A", "--cascade")
        self.assertEqual(p_cas.returncode, 0)
        self.assertIn("IEEE-SP", p_cas.stdout)
        self.assertIn("ACSAC", p_cas.stdout)


class TestStage1AndStage2Auditors(unittest.TestCase):
    def test_idea_and_contract_blocked_pivot_pass_and_kill(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            run_cli("workspace.py", "--dir", str(root), "--title", "T", "--subfield", "AI", "--tier", "A")
            self.assertTrue((root / "work_plan.md").exists())
            self.assertTrue((root / "evaluation_log.md").exists())
            self.assertIn("Quantitative Acceptance Gate", (root / "work_plan.md").read_text(encoding="utf-8"))
            self.assertIn("Milestone Evaluation History", (root / "evaluation_log.md").read_text(encoding="utf-8"))
            r_blk = json.loads(run_cli("_checks/idea.py", "--project", str(root), "--json").stdout)
            self.assertEqual(r_blk["verdict"], "BLOCKED")

            (root / "idea_card.md").write_text(
                "## Original User Query (Verbatim)\n> Cut KV memory by 40%.\n"
                "## 5-Dimensional Evaluation (1-5)\n- Problem Significance & Tension: 4.0/5\n- Core Mechanism Delta: 3.0/5\n"
                "- Causal / Theoretical Soundness: 3.5/5\n- Resource Feasibility: 4.5/5\n- Defensibility vs Prior Art: 3.5/5\n"
                "## 48-Hour Falsification Kill Test\n- Hypothesis H1: Slab pruning saves 40% VRAM.\n- Null Explanation H0: Random drop matches.\n",
                encoding="utf-8",
            )
            (root / "research_contract.md").write_text(
                "## 3. Core Scientific Framing\n- Closest 3 Prior Works & Checkable Difference:\n"
                "  1. Kwon et al., SOSP 2023 - Differs in slab compression.\n  2. Liu et al., ICML 2024 - Differs in bitwidth.\n"
                "## 5. Planned Contributions\n- **C1**: Slab eviction.\n"
                "## 6. Human Approval Sign-Off\n- [x] Scope, venue tier, and falsification plan reviewed and approved.\n",
                encoding="utf-8",
            )
            r_piv = json.loads(run_cli("_checks/idea.py", "--project", str(root), "--tier", "A", "--json").stdout)
            self.assertEqual(r_piv["verdict"], "PIVOT")
            self.assertEqual(r_piv["best_fit_tier"], "B")

            r_pass = json.loads(run_cli("_checks/idea.py", "--project", str(root), "--tier", "B", "--json").stdout)
            self.assertEqual(r_pass["verdict"], "PASS")

    def test_lit_ledger_sync_stubs_recency_and_mece(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            run_cli("workspace.py", "--dir", str(root), "--title", "L", "--subfield", "AI")
            (root / "paper" / "sections" / "02_related_work.tex").write_text("See~\\cite{a2025, b2026}.\n", encoding="utf-8")
            (root / "paper" / "refs.bib").write_text(
                "@inproceedings{a2025, author={A}, title={T1}, booktitle={ICLR}, year={2025}}\n"
                "@inproceedings{b2026, author={B}, title={T2}, booktitle={ICML}, year={2026}}\n",
                encoding="utf-8",
            )
            r1 = json.loads(run_cli("_checks/lit.py", "--project", str(root), "--sync-stubs", "--json").stdout)
            self.assertEqual(r1["stubs_added"], 2)
            self.assertFalse(r1["passed"])

            led = json.loads((root / "literature" / "evidence_ledger.json").read_text(encoding="utf-8"))
            for i, e in enumerate(led["entries"]):
                e.update({"l1_exists": True, "l2_metadata_verified": True, "l3_verified_claims": ["Verified"], "scope_caveats": "Std", "taxonomy_cluster": f"C{i}"})
            (root / "literature" / "evidence_ledger.json").write_text(json.dumps(led), encoding="utf-8")
            (root / "literature" / "positioning.md").write_text(
                "| Work | Venue | Mechanism | Assumption | Gap |\n| :--- | :--- | :--- | :--- | :--- |\n"
                "| A | ICLR 2025 | M1 | A1 | G1 |\n| B | ICML 2026 | M2 | A2 | G2 |\n| C | SOSP 2024 | M3 | A3 | G3 |\n| **Ours** | **Target** | **M*** | **None** | **All** |\n",
                encoding="utf-8",
            )
            p2 = run_cli("_checks/lit.py", "--project", str(root), "--json")
            self.assertEqual(p2.returncode, 0, p2.stdout)
            self.assertEqual(json.loads(p2.stdout)["l3_coverage_pct"], 100.0)


class TestStatsAndTableBuilder(unittest.TestCase):
    def test_multiseed_stats_tex_escape_and_significance(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            csv_p = root / "runs.csv"
            csv_p.write_text(
                "dataset,method,seed,accuracy,latency_ms\n"
                "D1,Base_A,1,80.1,20.4\nD1,Base_A,2,80.4,20.8\nD1,Base_A,3,79.9,20.2\nD1,Base_A,4,80.2,20.5\nD1,Base_A,5,80.0,20.6\nD1,Base_A,6,80.3,20.3\n"
                "D1,Ours_V2,1,86.1,13.4\nD1,Ours_V2,2,86.4,13.8\nD1,Ours_V2,3,85.9,13.2\nD1,Ours_V2,4,86.2,13.5\nD1,Ours_V2,5,86.0,13.6\nD1,Ours_V2,6,86.3,13.3\n"
                "D1,OneSeed,1,81.0,15.0\n",
                encoding="utf-8",
            )
            tex_p = root / "tab.tex"
            p = run_cli("stats.py", "-i", str(csv_p), "-m", "accuracy,latency_ms", "--lower-better", "latency_ms", "--ours", "Ours_V2", "--tex-out", str(tex_p), "--json")
            self.assertEqual(p.returncode, 0, p.stderr)
            rep = json.loads(p.stdout)
            self.assertTrue(any("LOW-SEEDS" in w and "OneSeed" in w for w in rep["warnings"]))
            tex = tex_p.read_text(encoding="utf-8")
            self.assertIn("latency\\_ms", tex)
            self.assertIn("Ours\\_V2", tex)
            self.assertIn("$^{*}$", tex)

    def test_stats_v2_holm_bonferroni_wilcoxon_delta_and_markdown(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            csv_p = root / "runs2.csv"
            csv_p.write_text(
                "dataset,method,seed,acc,lat\n"
                "D1,BaseA,1,78.0,22.0\nD1,BaseA,2,78.5,22.5\nD1,BaseA,3,77.8,21.8\nD1,BaseA,4,78.2,22.1\nD1,BaseA,5,78.1,22.2\nD1,BaseA,6,78.3,22.4\n"
                "D1,BaseB,1,80.0,19.0\nD1,BaseB,2,80.4,19.3\nD1,BaseB,3,79.9,18.9\nD1,BaseB,4,80.2,19.1\nD1,BaseB,5,80.1,19.2\nD1,BaseB,6,80.3,19.0\n"
                "D1,Ours,1,86.0,13.0\nD1,Ours,2,86.4,13.2\nD1,Ours,3,85.9,12.8\nD1,Ours,4,86.2,13.1\nD1,Ours,5,86.1,13.0\nD1,Ours,6,86.3,12.9\n",
                encoding="utf-8",
            )
            tex_p = root / "t.tex"
            md_p = root / "t.md"
            p = run_cli("stats.py", "-i", str(csv_p), "-m", "acc,lat", "--lower-better", "lat", "--ours", "Ours", "--delta", "--tex-out", str(tex_p), "--md-out", str(md_p), "--json")
            self.assertEqual(p.returncode, 0, p.stderr)
            rep = json.loads(p.stdout)
            acc_tests = [t for t in rep["significance_tests"] if t["metric"] == "acc"]
            self.assertEqual(len(acc_tests), 2)
            for t in acc_tests:
                self.assertIsNotNone(t["wilcoxon_p"])
                self.assertIsNotNone(t["p_holm"])
                self.assertGreaterEqual(t["p_holm"], t["paired_perm_p"])
            self.assertIn("D1|acc", rep["deltas_vs_best_baseline"])
            self.assertIn("$\\Delta$ vs. Best Baseline", tex_p.read_text(encoding="utf-8"))
            self.assertIn("**Δ vs. Best Baseline**", md_p.read_text(encoding="utf-8"))


class TestDraftQualityCheckerV3(unittest.TestCase):
    def test_zero_false_positives_on_valid_academic_tex_and_md(self):
        with tempfile.TemporaryDirectory() as td:
            tex = Path(td) / "valid.tex"
            tex.write_text(
                "\\section{Proof}\\label{sec:p}\n"
                "\\begin{proof}\nWe prove convergence in $O(\\log n)$ steps.\\end{proof}\n"
                "Accuracy improves significantly over baseline\n(paired Wilcoxon test, $p < 0.005$).\n"
                "See Section~\\ref{sec:p}.\n"
                "\\begin{lstlisting}\n# serves as /usr/bin/env\nreturn '---'\n\\end{lstlisting}\n",
                encoding="utf-8",
            )
            p = run_cli("_checks/draft.py", str(tex), "--lang", "en", "--anonymity", "--json")
            rep = json.loads(p.stdout)
            self.assertEqual(p.returncode, 0, rep)
            self.assertEqual(rep["errors"], [])
            self.assertEqual(rep["warnings"], [])

    def test_v3_catches_all_new_and_legacy_defects(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "00_abstract.tex").write_text("We study QZAX~\\cite{a2025}. QZAX uses fine-tuning.\n", encoding="utf-8")
            (d / "01_intro.tex").write_text(
                '\\hypersetup{pdfauthor={Alice}}\n\\orcidlink{0000-0001-2345-6789}\n'
                'In this section, we compare finetuning using "bad quotes" in Figure \\ref{fig:used} and \\ref{sec:missing}. [TODO: x]\n'
                '\\begin{figure}\\label{fig:used}\\end{figure}\\begin{figure}\\label{fig:orphan}\\end{figure}\n',
                encoding="utf-8",
            )
            p = run_cli("_checks/draft.py", str(d), "--lang", "en", "--anonymity", "--json")
            rep = json.loads(p.stdout)
            self.assertEqual(p.returncode, 1)
            for etag in ("[ANONYMITY-LEAK]", "[UNDEF-REF]", "[TODO-BLOCKER]"):
                self.assertTrue(any(etag in e for e in rep["errors"]), rep["errors"])
            for wtag in ("[ABSTRACT-CITE]", "[ACRONYM-UNDEFINED]", "[TERM-DRIFT]", "[ORPHAN-LABEL]", "[LATEX-QUOTES]", "[LATEX-NBSP]", "[WEAK-OPENER]"):
                self.assertTrue(any(wtag in w for w in rep["warnings"]), rep["warnings"])


class TestBibClaimFormulaRebuttalAndPreflight(unittest.TestCase):
    def test_bib_macros_arxiv_mismatch_and_zh_author_sep(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "p.tex").write_text("See~\\cite{ok2024, badax2023, zh2025}.\n", encoding="utf-8")
            (d / "r.bib").write_text(
                '@string{osdi = "OSDI"}\n'
                '@inproceedings{ok2024, author={A. Smith}, title={Clean}, booktitle="Proc. " # osdi, year={2024}}\n'
                '@article{badax2023, author={B. Lee}, title={Drift}, journal={arXiv:2501.00001}, year={2023}}\n'
                '@article{zh2025, author={张三，李四}, title={中文论文}, journal={计算机学报}, year={2025}}\n',
                encoding="utf-8",
            )
            rep = json.loads(run_cli("_checks/bib.py", str(d / "p.tex"), "--bib", str(d / "r.bib"), "--json").stdout)
            self.assertFalse(any("ok2024" in e for e in rep["errors"]))
            self.assertTrue(any("ARXIV-YEAR-MISMATCH" in e for e in rep["errors"]))
            self.assertTrue(any("ZH-AUTHOR-SEP" in e for e in rep["errors"]))

    def test_formula_code_and_abstract_body_drift(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "paper" / "sections").mkdir(parents=True)
            (root / "code").mkdir()
            (root / "paper" / "sections" / "00_abstract.tex").write_text("Our method reaches 89.4\\% accuracy.\n", encoding="utf-8")
            (root / "paper" / "sections" / "03_method.tex").write_text(
                "Weight $\\alpha$ is tuned.\n\\begin{equation}L = \\frac{1}{N} \\sum_i (\\alpha l_i + \\lambda D_{KL}(p\\|q))\\end{equation}\n",
                encoding="utf-8",
            )
            (root / "paper" / "sections" / "04_exp.tex").write_text("Final accuracy is 87.6\\% with learning rate 3e-4.\n", encoding="utf-8")
            (root / "code" / "cfg.yaml").write_text("learning_rate: 1e-4\n", encoding="utf-8")
            (root / "code" / "loss.py").write_text("def f(x, t): return (x - t.detach()).sum(reduction='sum')\n", encoding="utf-8")
            (root / "claim_evidence_map.md").write_text(
                "| Claim ID | Section | Exact Manuscript Claim | Headline Number(s) | Evidence Artifact / Source Path | Metric Scope & Conditions | Audit Status |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| `C1` | §4 | Acc | `87.6%` | `paper/sections/04_exp.tex` | std | `VERIFIED` |\n",
                encoding="utf-8",
            )
            rf = json.loads(run_cli("_checks/formula.py", str(root / "paper"), "--code", str(root / "code"), "--json").stdout)
            self.assertTrue(any("REDUCTION-MISMATCH" in e for e in rf["errors"]))
            self.assertTrue(any("SYMBOL-UNEXPLAINED" in w and "\\lambda" in w for w in rf["warnings"]))
            self.assertTrue(any("UNMENTIONED-STOPGRAD" in w for w in rf["warnings"]))

            rc = json.loads(run_cli("_checks/claims.py", "--map", str(root / "claim_evidence_map.md"), "--root", str(root), "--json").stdout)
            self.assertTrue(any("CODE-HYPERPARAM-MISMATCH" in e for e in rc["errors"]))
            self.assertTrue(any("ABSTRACT-BODY-DRIFT" in w for w in rc["warnings"]))

    def test_rebuttal_analyzer_mindsets_and_draft_budget(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            rev = root / "reviews.md"
            rev.write_text(
                "## Reviewer 1\n### Weaknesses\n1. Missing ablation and statistical seed test.\n"
                "## Reviewer 2\n### Weaknesses\n1. Limited novelty, looks incremental.\n",
                encoding="utf-8",
            )
            bad = root / "bad.md"
            bad.write_text("R1.W1: You misunderstood. [TO RUN]\n", encoding="utf-8")
            p = run_cli("rebuttal.py", "--reviews", str(rev), "--draft", str(bad), "--max-chars", "10", "--json")
            self.assertEqual(p.returncode, 1)
            rep = json.loads(p.stdout)
            self.assertEqual(rep["reviewers"][0]["mindset_id"], "X3_Rigorous_Skeptic")
            self.assertEqual(rep["reviewers"][1]["mindset_id"], "X4_Harsh_Novelty_Dismissive")
            da = rep["draft_audit"]
            self.assertTrue(any("UNADDRESSED-CONCERN" in e for e in da["errors"]))
            self.assertTrue(any("CHAR-BUDGET-EXCEEDED" in e for e in da["errors"]))
            self.assertTrue(any("DEFENSIVE-TONE" in w for w in da["warnings"]))

    def test_submission_preflight_and_artifact_auditor(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            art = root / "repo"
            art.mkdir()
            (art / "run.py").write_text('token = "ghp_1234567890abcdefghijklmnopqrstuv"\n', encoding="utf-8")
            p1 = run_cli("_checks/submission.py", "--mode", "artifact", "--project", str(art), "--json")
            self.assertEqual(p1.returncode, 1)
            self.assertTrue(any("SECRET-LEAK" in e for e in json.loads(p1.stdout)["errors"]))

            (art / "run.py").write_text("import random\nrandom.seed(7)\n", encoding="utf-8")
            (art / "README.md").write_text("# Code\n`pip install -r requirements.txt` then `python run.py` to reproduce.\n", encoding="utf-8")
            (art / "LICENSE").write_text("MIT\n", encoding="utf-8")
            (art / "requirements.txt").write_text("numpy==2.0.0\n", encoding="utf-8")
            (art / "CITATION.cff").write_text("cff-version: 1.2.0\n", encoding="utf-8")
            p2 = run_cli("_checks/submission.py", "--mode", "artifact", "--project", str(art), "--json")
            self.assertEqual(p2.returncode, 0, p2.stdout)


class TestFigureStyleKitV3(unittest.TestCase):
    def test_legend_overlap_bad_layout_and_4_recipes_pass(self):
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
        except ImportError:
            self.skipTest("matplotlib not installed")

        import figures as fsk

        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            fsk.setup_publication_style("ieee_single")
            fig, ax = plt.subplots()
            ax.plot([0, 1, 2, 3, 4], [5, 5, 5, 5, 5], label="Flat")
            ax.set_ylim(0, 10)
            ax.legend(loc="center")
            rep_leg = fsk.audit_and_export(fig, out / "leg")
            plt.close(fig)
            self.assertFalse(rep_leg["qa_passed"])
            self.assertTrue(rep_leg["layout_issues"]["legend_overlaps"])

            fsk.setup_publication_style("nature_double")
            fig2, axes = plt.subplots(1, 2, figsize=(7.0, 2.7))
            fsk.plot_security_roc_logfpr(axes[0], {"Ours": ([1e-4, 1e-3, 1e-2, 1.0], [0.7, 0.91, 0.98, 1.0])})
            fsk.plot_grouped_bar_sig(axes[1], ["A", "B"], {"Ours": ([85, 90], [1, 1]), "Base": ([78, 82], [1, 1])}, ylabel="Score", sig_stars={0: "**"})
            axes[1].set_ylim(0, 118)
            fig2.tight_layout(pad=0.6)
            fsk.add_panel_labels(fig2, list(axes))
            rep_ok = fsk.audit_and_export(fig2, out / "ok2", apply_tight_layout=False)
            plt.close(fig2)
            self.assertTrue(rep_ok["qa_passed"], rep_ok)

            self.assertEqual(run_cli("figures.py", "--demo-test", str(out), "--preset", "zh_single", "--lang", "zh").returncode, 0)


class TestDeepPaperSurveyEngine(unittest.TestCase):
    def test_offline_dedup_ccf_tagging_report_bib_and_ledger_integration(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            run_cli("workspace.py", "--dir", str(root), "--title", "KVSurveyTest", "--subfield", "AI")
            sample_corpus = [
                {
                    "title": "Scissorhands: Exploiting Persistence for KV Cache Compression",
                    "authors": ["Zichang Liu", "Aditya Desai"],
                    "year": 2023,
                    "venue_raw": "arXiv",
                    "citations": 50,
                    "doi": "10.48550/arXiv.2305.17118",
                    "arxiv_id": "2305.17118",
                    "url": "https://arxiv.org/abs/2305.17118",
                    "abstract": "KV cache compression reduces VRAM on LongBench and ShareGPT with minimal perplexity drop.",
                    "sources": ["arxiv:relevance"],
                },
                {
                    # Duplicate of above with published venue & higher citations (should merge & upgrade!)
                    "title": "Scissorhands: Exploiting Persistence for KV Cache Compression&amp;nbsp;",
                    "authors": ["Zichang Liu", "Aditya Desai", "Fangshuo Liao"],
                    "year": 2023,
                    "venue_raw": "Advances in Neural Information Processing Systems",
                    "citations": 630,
                    "doi": "10.48550/arXiv.2305.17118",
                    "arxiv_id": "2305.17118",
                    "url": "https://openreview.net/scissorhands",
                    "abstract": "Longer abstract on KV cache compression reducing VRAM and improving throughput on LongBench.",
                    "sources": ["openalex:cited_by_count:desc"],
                },
                {
                    "title": "CacheGen: KV Cache Compression and Streaming for Fast LLM Serving",
                    "authors": ["Yuhan Liu", "Hanchen Li"],
                    "year": 2024,
                    "venue_raw": "ACM SIGCOMM Conference (SIGCOMM)",
                    "citations": 482,
                    "doi": "10.1145/3651890.3672274",
                    "arxiv_id": "",
                    "url": "https://doi.org/10.1145/3651890.3672274",
                    "abstract": "Streaming KV cache compression reduces TTFT latency and network overhead on ShareGPT.",
                    "sources": ["openalex:cited_by_count:desc"],
                },
                {
                    "title": "A Survey of KV Cache Compression for Large Language Model Inference",
                    "authors": ["Haoyang Li", "Wei Chen"],
                    "year": 2025,
                    "venue_raw": "ACM Computing Surveys",
                    "citations": 120,
                    "doi": "10.1145/9999999",
                    "arxiv_id": "",
                    "url": "https://doi.org/10.1145/9999999",
                    "abstract": "Comprehensive taxonomy of KV cache eviction, quantization, and merging on LongBench and RULER.",
                    "sources": ["crossref"],
                },
                {
                    # Off-topic noise paper (should be screened out!)
                    "title": "Soil Nitrogen Dynamics in Alpine Grasslands",
                    "authors": ["John Botanist"],
                    "year": 2024,
                    "venue_raw": "Ecology Journal",
                    "citations": 900,
                    "doi": "10.1000/soil",
                    "arxiv_id": "",
                    "url": "https://doi.org/10.1000/soil",
                    "abstract": "Measuring alpine nitrogen cycling under summer rainfall.",
                    "sources": ["openalex"],
                },
            ]
            local_in = root / "sample_raw.json"
            local_in.write_text(json.dumps(sample_corpus), encoding="utf-8")

            p = run_cli(
                "survey.py",
                "--topic", "KV cache compression for LLM inference",
                "--subfield", "AI",
                "--local-json", str(local_in),
                "--out-dir", str(root / "literature"),
                "--merge-bib", str(root / "paper" / "refs.bib"),
                "--deep-top", "3",
                "--lang", "zh",
                "--json",
            )
            self.assertEqual(p.returncode, 0, p.stderr)
            rep = json.loads(p.stdout)
            self.assertEqual(rep["prisma"]["raw_harvested"], 5)
            self.assertEqual(rep["prisma"]["after_dedup"], 4)
            self.assertEqual(rep["prisma"]["screened_out"], 1)
            self.assertEqual(rep["prisma"]["included"], 3)
            # Verify venue upgrade from arXiv -> NeurIPS (Tier S) + SIGCOMM (Tier S) + CSUR (Tier S)
            self.assertEqual(rep["top_tiers"].get("S"), 3, rep)

            # Verify report, bib, and evidence_ledger were written & pass bib_citation_auditor!
            md = (root / "literature" / "deep_survey_report.md").read_text(encoding="utf-8")
            self.assertIn("Scissorhands", md)
            self.assertIn("LongBench", md)
            self.assertNotIn("&amp;nbsp;", md)
            self.assertNotIn("Soil Nitrogen", md)

            # Cross-check generated survey_refs.bib parses with 0 errors
            (root / "paper" / "sections" / "02_related_work.tex").write_text(
                "Prior work~\\cite{" + ", ".join(x["key"] for x in rep["deep_top_titles"]) + "} studied KV compression.\n",
                encoding="utf-8",
            )
            p_bib = run_cli("_checks/bib.py", str(root / "paper"), "--bib", str(root / "paper" / "refs.bib"), "--json")
            self.assertEqual(p_bib.returncode, 0, p_bib.stdout)

    def test_v11_author_sanitization_venue_alias_mece_and_en_i18n(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            sample = [
                {
                    "title": "IPIGuard: Tool Dependency Graph Defense Against Prompt Injection",
                    "authors": ["Association for Computational Linguistics 2025", "An, Hengyu", "Jinghuai Zhang"],
                    "year": 2025,
                    "venue_raw": "Conference on Empirical Methods in Natural Language Processing (EMNLP)",
                    "citations": 120,
                    "doi": "10.18653/v1/2025.emnlp-main.53",
                    "arxiv_id": "",
                    "url": "https://aclanthology.org/2025.emnlp-main.53.pdf",
                    "abstract": "While existing defenses fail against prompt injection, our tool graph guardrail cuts ASR on AgentDojo.",
                    "sources": ["openalex"],
                },
                {
                    "title": "Ef\ufb01cient Causal Guardrails for Indirect Prompt Injection",
                    "authors": ["Elena C\u00f3rdoba", "Wei Li"],
                    "year": 2025,
                    "venue_raw": "Findings of the Association for Computational Linguistics: EMNLP (Findings of EMNLP)",
                    "citations": 80,
                    "doi": "10.18653/v1/2025.findings-emnlp.10",
                    "arxiv_id": "",
                    "url": "https://aclanthology.org/2025.findings-emnlp.10.pdf",
                    "abstract": "Guardrails isolate untrusted tool outputs while preserving utility on AgentDojo.",
                    "sources": ["openalex"],
                },
                {
                    "title": "Sandboxing Tool Calls Against Prompt Injection Attacks",
                    "authors": ["Alice Chen"],
                    "year": 2024,
                    "venue_raw": "Zenodo (CERN European Organization for Nuclear Research)",
                    "citations": 30,
                    "doi": "10.5281/zenodo.12345",
                    "arxiv_id": "",
                    "url": "https://zenodo.org/records/12345",
                    "abstract": "While attackers inject malicious prompts, tool sandboxing blocks unauthorized API calls.",
                    "sources": ["openalex"],
                },
            ]
            local_in = root / "sec_raw.json"
            local_in.write_text(json.dumps(sample, ensure_ascii=False), encoding="utf-8")
            p = run_cli(
                "survey.py",
                "--topic", "prompt injection defense for LLM agents",
                "--subfield", "SEC",
                "--local-json", str(local_in),
                "--out-dir", str(root / "out_en"),
                "--lang", "en",
                "--json",
            )
            self.assertEqual(p.returncode, 0, p.stderr)
            rep = json.loads(p.stdout)
            corpus = json.loads((root / "out_en" / "survey_corpus.json").read_text(encoding="utf-8"))["papers"]
            by_title = {x["title"][:8]: x for x in corpus}

            # Corporate author filtered + comma surname parsed ("An, Hengyu" -> "an2025ipiguard") + EMNLP -> Tier B
            self.assertEqual(by_title["IPIGuard"]["bib_key"], "an2025ipiguard")
            self.assertEqual(by_title["IPIGuard"]["venue_abbr"], "EMNLP")
            self.assertEqual(by_title["IPIGuard"]["tier"], "B")
            # NFKC ligature normalized + NFKD accent folded ("Córdoba" -> "cordoba") + Findings -> ACL-Findings (Tier 0)
            self.assertEqual(by_title["Efficien"]["bib_key"], "cordoba2025causal")
            self.assertEqual(by_title["Efficien"]["venue_abbr"], "ACL-Findings")
            self.assertEqual(by_title["Efficien"]["tier"], "0")
            # Zenodo classified as Tier 0 preprint/repository (not Unranked)
            self.assertEqual(by_title["Sandboxi"]["tier"], "0")
            # Zero stopword garbage clusters like "While"
            self.assertFalse(any("while" in c.lower() for c in rep["clusters"]), rep["clusters"])
            # 100% English report when --lang en (no stray Chinese headings/labels)
            md_en = (root / "out_en" / "deep_survey_report.md").read_text(encoding="utf-8")
            self.assertNotIn("元数据", md_en)
            self.assertNotIn("基于以上广度统计", md_en)
            self.assertIn("Deep Mechanistic Dissection", md_en)

    def test_survey_v2_quality_metrics_api_health_and_expanded_venues(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            sample = [
                {
                    "title": "FlashServing: Low Tail Latency LLM Serving on CloudLab",
                    "authors": ["Lin Wei"],
                    "year": 2026,
                    "venue_raw": "Conference on Machine Learning and Systems",
                    "citations": 95,
                    "doi": "10.1000/mlsys.1",
                    "arxiv_id": "",
                    "url": "https://doi.org/10.1000/mlsys.1",
                    "abstract": "Evaluates QPS, tail latency, and bandwidth on CloudLab and ShareGPT for fast serving.",
                    "sources": ["openalex"],
                },
                {
                    "title": "SecureIoT: Detecting Evasion in Edge Networks",
                    "authors": ["Samira Patel"],
                    "year": 2025,
                    "venue_raw": "IEEE Internet of Things Journal",
                    "citations": 40,
                    "doi": "10.1000/iotj.2",
                    "arxiv_id": "",
                    "url": "https://doi.org/10.1000/iotj.2",
                    "abstract": "Evaluates tail latency and energy for serving edge neural workloads.",
                    "sources": ["crossref"],
                },
            ]
            local_in = root / "s2.json"
            local_in.write_text(json.dumps(sample), encoding="utf-8")
            p = run_cli("survey.py", "--topic", "tail latency serving", "--subfield", "SYS", "--local-json", str(local_in), "--out-dir", str(root / "lit"), "--json")
            self.assertEqual(p.returncode, 0, p.stderr)
            rep = json.loads(p.stdout)
            qm = rep["quality_metrics"]
            self.assertEqual(qm["tier_sa_pct"], 50.0)
            self.assertEqual(qm["tier_sab_zh_pct"], 100.0)
            self.assertEqual(qm["abstract_coverage_pct"], 100.0)
            self.assertIn("local_json", qm["api_health"])
            corpus = json.loads((root / "lit" / "survey_corpus.json").read_text(encoding="utf-8"))
            self.assertEqual(corpus["schema_version"], "2.0")
            abbrs = {x["venue_abbr"] for x in corpus["papers"]}
            self.assertIn("MLSys", abbrs)
            self.assertIn("IoTJ", abbrs)
            # Lock invariant: 100% of VENUE_ALIAS_MAP targets must exist verbatim in cs_venues_db.json
            import survey as survey_mod
            db_abbrs = {v["abbr"].lower() for v in json.loads((REPO_ROOT / "data" / "cs_venues_db.json").read_text(encoding="utf-8"))["venues"]}
            for alias, target in survey_mod.VENUE_ALIAS_MAP:
                self.assertIn(target.lower(), db_abbrs, f"VENUE_ALIAS_MAP target '{target}' (for '{alias}') missing from cs_venues_db.json")
            # Ensure arXiv query builder strips stopwords & hyphens and caps to <=4 core terms
            aq = survey_mod._build_arxiv_query("KV cache compression for long-context LLM inference", subfield="AI")
            self.assertNotIn("all:for", aq)
            self.assertNotIn("long-context", aq)
            self.assertIn("cat:cs.LG", aq)

    def test_draft_v31_dup_words_and_unbalanced_env(self):
        with tempfile.TemporaryDirectory() as td:
            tex = Path(td) / "bad_env.tex"
            tex.write_text(
                "\\begin{figure}\nWe evaluate the the latency on clean workloads.\n\\begin{equation}\nx = 1\n",
                encoding="utf-8",
            )
            p = run_cli("_checks/draft.py", str(tex), "--lang", "en", "--json")
            rep = json.loads(p.stdout)
            self.assertEqual(p.returncode, 1)
            self.assertTrue(any("[UNBALANCED-ENV]" in e for e in rep["errors"]), rep["errors"])
            self.assertTrue(any("[DUP-WORD]" in w for w in rep["warnings"]), rep["warnings"])

    def test_bib_v21_cited_duplicate_paper_and_dup_doi(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "p.tex").write_text("Prior work~\\cite{v2017a, v2017b} introduced transformers.\n", encoding="utf-8")
            (d / "r.bib").write_text(
                "@inproceedings{v2017a, author={A. Vaswani}, title={Attention Is All You Need}, booktitle={NeurIPS}, year={2017}, doi={10.1000/att}}\n"
                "@article{v2017b, author={A. Vaswani}, title={Attention is all you need!}, journal={NeurIPS}, year={2017}, doi={10.1000/att}}\n",
                encoding="utf-8",
            )
            p = run_cli("_checks/bib.py", str(d / "p.tex"), "--bib", str(d / "r.bib"), "--json")
            rep = json.loads(p.stdout)
            self.assertEqual(p.returncode, 1)
            self.assertTrue(any("[CITED-DUP-PAPER]" in e for e in rep["errors"]), rep["errors"])

    def test_audit_v3_auto_syncs_plan_and_eval_log_and_stage_s5_all(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "proj"
            run_cli("workspace.py", "--dir", str(root), "--title", "AutoSync", "--subfield", "AI", "--tier", "A", "--venue", "ICLR")
            (root / "paper" / "refs.bib").write_text("@inproceedings{a2024, author={A. Li}, title={Demo}, booktitle={ICLR}, year={2024}}\n", encoding="utf-8")
            for f in (root / "paper" / "sections").glob("*.tex"):
                f.write_text("Clean sentence citing~\\cite{a2024}.\n", encoding="utf-8")
            p5 = run_cli("audit.py", "--project", str(root), "--stage", "S5", "--json")
            self.assertEqual(p5.returncode, 0, p5.stdout)
            self.assertIn("`DONE`", (root / "work_plan.md").read_text(encoding="utf-8"))
            self.assertIn("`S5 Audit`", (root / "evaluation_log.md").read_text(encoding="utf-8"))
            pall = run_cli("audit.py", "--project", str(root), "--stage", "ALL", "--json")
            rep_all = json.loads(pall.stdout)
            self.assertEqual(rep_all["stage"], "ALL")
            self.assertTrue({"S1", "S2", "S5", "S6"}.issubset(set(rep_all["stages"].keys())))

    def test_draft_v32_table_lint_catches_vertical_hline_caption_and_col_mismatch(self):
        with tempfile.TemporaryDirectory() as td:
            tex = Path(td) / "bad_tab.tex"
            tex.write_text(
                "\\begin{table}[t]\n"
                "\\begin{tabular}{|l|c|c|}\n"
                "\\hline\n"
                "Method & Acc & Lat \\\\\n"
                "Ours & 91.2 \\\\\n"
                "\\hline\n"
                "\\end{tabular}\n"
                "\\caption{Caption mistakenly below table.}\n"
                "\\label{tab:bad}\n"
                "\\end{table}\n"
                "See Table~\\ref{tab:bad}.\n",
                encoding="utf-8",
            )
            p = run_cli("_checks/draft.py", str(tex), "--lang", "en", "--json")
            rep = json.loads(p.stdout)
            self.assertEqual(p.returncode, 1)
            self.assertTrue(any("[TABLE-COL-MISMATCH]" in e for e in rep["errors"]), rep["errors"])
            for tag in ("[TABLE-VERTICAL-RULES]", "[TABLE-NO-BOOKTABS]", "[TABLE-CAPTION-BELOW]"):
                self.assertTrue(any(tag in w for w in rep["warnings"]), rep["warnings"])

    def test_draft_v32_style_calibration_and_citation_dump(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            ref = root / "ref_paper.tex"
            ref.write_text(
                "We design a compact scheduler for GPU serving. Our method reduces P99 tail latency by 38\\% on ShareGPT.\n"
                "We evaluate three workloads under equal memory budgets. Results show consistent gains across batch sizes.\n\n"
                "Smith et al. \\cite{s1} proposed static pruning for caches. "
                "Lee et al. \\cite{l2} introduced layer-wise quantization for tensors. "
                "Wang et al. \\cite{w3} explored heuristic token dropping during decoding.\n",
                encoding="utf-8",
            )
            style_out = root / "style_profile.json"
            p_cal = run_cli("_checks/draft.py", str(ref), "--calibrate-style", "--style-out", str(style_out))
            self.assertEqual(p_cal.returncode, 0, p_cal.stderr)
            prof = json.loads(style_out.read_text(encoding="utf-8"))
            self.assertGreaterEqual(prof["sentences_analyzed"], 5)
            self.assertIn("drafting_guidance", prof)
            self.assertGreater(prof["voice"]["active_first_person_we_pct"], 0.0)

            p_chk = run_cli("_checks/draft.py", str(ref), "--lang", "en", "--json")
            rep = json.loads(p_chk.stdout)
            self.assertTrue(any("[CITATION-DUMP]" in w for w in rep["warnings"]), rep["warnings"])

    def test_submission_v2_binary_png_and_pdf_figure_lint(self):
        import struct
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            run_cli("workspace.py", "--dir", str(root), "--title", "FigLint", "--subfield", "AI", "--tier", "A")
            # Build minimal valid binary PNG header (400x60px -> triggers both LOW-RES and EXTREME-ASPECT!)
            png_bytes = (
                b"\x89PNG\r\n\x1a\n"
                + struct.pack(">I", 13) + b"IHDR" + struct.pack(">IIBBBBB", 400, 60, 8, 2, 0, 0, 0) + b"\x00\x00\x00\x00"
                + struct.pack(">I", 0) + b"IEND" + b"\x00\x00\x00\x00"
            )
            (root / "figures" / "out" / "tiny.png").write_bytes(png_bytes)
            # Build minimal valid PDF with extreme MediaBox (720pt x 36pt = 10in x 0.5in)
            (root / "figures" / "out" / "strip.pdf").write_bytes(b"%PDF-1.4\n1 0 obj<</MediaBox [0 0 720 36]>>endobj\n%%EOF\n")
            (root / "paper" / "sections" / "04_experiments.tex").write_text(
                "\\includegraphics{figures/out/tiny.png}\n\\includegraphics{figures/out/strip.pdf}\n",
                encoding="utf-8",
            )
            p = run_cli("_checks/submission.py", "--mode", "submission", "--project", str(root), "--json")
            rep = json.loads(p.stdout)
            self.assertEqual(len(rep["figure_geometries"]), 2)
            self.assertTrue(any("[FIG-LOW-RES]" in w and "tiny.png" in w for w in rep["warnings"]), rep["warnings"])
            self.assertTrue(any("[FIG-EXTREME-ASPECT]" in w and "strip.pdf" in w for w in rep["warnings"]), rep["warnings"])

    def test_claims_v31_conclusion_body_drift(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "paper" / "sections").mkdir(parents=True)
            (root / "paper" / "sections" / "04_experiments.tex").write_text("Our method reaches 87.6\\% accuracy.\n", encoding="utf-8")
            (root / "paper" / "sections" / "05_conclusion.tex").write_text("In summary, our method reaches 92.4\\% accuracy.\n", encoding="utf-8")
            (root / "claim_evidence_map.md").write_text(
                "| Claim ID | Section | Exact Manuscript Claim | Headline Number(s) | Evidence Artifact / Source Path | Metric Scope & Conditions | Audit Status |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| `C1` | §4 | Acc | `87.6%` | `paper/sections/04_experiments.tex` | std | `VERIFIED` |\n",
                encoding="utf-8",
            )
            rc = json.loads(run_cli("_checks/claims.py", "--map", str(root / "claim_evidence_map.md"), "--root", str(root), "--json").stdout)
            self.assertTrue(any("[CONCLUSION-BODY-DRIFT]" in w and "92.4" in w for w in rc["warnings"]), rc["warnings"])

    def test_workspace_scaffolds_two_loop_results_tsv(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "ws"
            p = run_cli("workspace.py", "--dir", str(root), "--title", "LoopTest", "--subfield", "SYS", "--tier", "A")
            self.assertEqual(p.returncode, 0, p.stderr)
            tsv = root / "experiments" / "results.tsv"
            self.assertTrue(tsv.exists())
            hdr = tsv.read_text(encoding="utf-8").splitlines()[0]
            self.assertIn("hypothesis", hdr)
            self.assertIn("decision", hdr)

    def test_bib_v22_retraction_gate_and_survey_filters_retracted(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "p.tex").write_text("Prior results~\\cite{bad2022, ok2024} were analyzed.\n", encoding="utf-8")
            (d / "r.bib").write_text(
                "@article{bad2022, author={A. Fraud}, title={RETRACTED: Magic Quantum Speedup}, journal={Nature}, year={2022}}\n"
                "@inproceedings{ok2024, author={B. Clean}, title={Solid Systems Study}, booktitle={OSDI}, year={2024}}\n",
                encoding="utf-8",
            )
            p = run_cli("_checks/bib.py", str(d / "p.tex"), "--bib", str(d / "r.bib"), "--json")
            rep = json.loads(p.stdout)
            self.assertEqual(p.returncode, 1)
            self.assertTrue(any("[RETRACTED-PAPER]" in e and "bad2022" in e for e in rep["errors"]), rep["errors"])

        # Also verify survey.py score_and_enrich screens out retracted papers
        sys.path.insert(0, str(SCRIPTS_DIR))
        import survey as survey_mod
        lookup = survey_mod.load_venue_lookup(REPO_ROOT / "data" / "cs_venues_db.json")
        papers = [
            {"title": "KV Cache Compression via Eviction", "abstract": "kv cache compression for llm", "year": 2024, "venue_raw": "NeurIPS", "citations": 50, "is_retracted": False},
            {"title": "KV Cache Compression via Magic", "abstract": "kv cache compression for llm", "year": 2024, "venue_raw": "NeurIPS", "citations": 999, "is_retracted": True},
            {"title": "RETRACTED: KV Cache Compression Study", "abstract": "kv cache compression for llm", "year": 2023, "venue_raw": "ICML", "citations": 500, "is_retracted": False},
        ]
        kept, screened = survey_mod.score_and_enrich(papers, {"kv", "cache", "compression"}, lookup, 2023, 2026)
        self.assertEqual(len(kept), 1)
        self.assertEqual(screened, 2)

    def test_draft_v33_si_unit_drift(self):
        with tempfile.TemporaryDirectory() as td:
            tex = Path(td) / "units.tex"
            tex.write_text(
                "Latency drops to 12.4 ms on the first node and 15.1 msec on the second node. "
                "Peak VRAM stays at 16 GB versus 24 GiB for the baseline.\n",
                encoding="utf-8",
            )
            p = run_cli("_checks/draft.py", str(tex), "--lang", "en", "--json")
            rep = json.loads(p.stdout)
            unit_warns = [w for w in rep["warnings"] if "[UNIT-DRIFT]" in w]
            self.assertGreaterEqual(len(unit_warns), 2, rep["warnings"])
            self.assertTrue(any("ms" in w and "msec" in w for w in unit_warns), unit_warns)
            self.assertTrue(any("GB" in w and "GiB" in w for w in unit_warns), unit_warns)

    def test_submission_v21_latex_compile_log_and_page_limit(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "log_proj"
            run_cli("workspace.py", "--dir", str(root), "--title", "LogCheck", "--subfield", "AI", "--tier", "A", "--venue", "NeurIPS")
            state_path = root / "paper_state.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            state["venue_plan"]["primary"]["max_pages"] = 9
            state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")

            (root / "paper" / "main.log").write_text(
                "This is pdfTeX, Version 3.141592653\n"
                "Overfull \\hbox (18.4pt too wide) in paragraph at lines 42--45\n"
                "! Undefined control sequence.\n"
                "LaTeX Warning: Citation `foo2025' on page 2 undefined on input line 50.\n"
                "LaTeX Warning: Label `sec:dup' multiply defined.\n"
                "Output written on main.pdf (11 pages, 245123 bytes).\n",
                encoding="utf-8",
            )
            p = run_cli("_checks/submission.py", "--mode", "submission", "--project", str(root), "--json")
            rep = json.loads(p.stdout)
            self.assertEqual(p.returncode, 1)
            self.assertEqual(rep["compiled_pages"], 11)
            for tag in ("[PAGE-LIMIT-EXCEEDED]", "[LATEX-UNDEF-CMD]", "[LATEX-UNDEF-CITE]"):
                self.assertTrue(any(tag in e for e in rep["errors"]), rep["errors"])
            for tag in ("[LATEX-DUP-LABEL]", "[LATEX-OVERFULL-HBOX]"):
                self.assertTrue(any(tag in w for w in rep["warnings"]), rep["warnings"])

    def test_rebuttal_v2_fifteen_archetypes_ac_brief_and_vague_promise(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            rev = d / "reviews_raw.md"
            rev.write_text(
                "## Reviewer 1\n### Weaknesses\n"
                "1. Possible data leakage and train-test overlap on benchmark splits.\n"
                "2. Hyperparameter sensitivity to lambda is not studied.\n"
                "## Reviewer 2\n### Weaknesses\n"
                "1. Incremental novelty and straightforward combination.\n"
                "2. Missing error bars and statistical significance across seeds.\n",
                encoding="utf-8",
            )
            mat = d / "rebuttal_matrix.md"
            p1 = run_cli("rebuttal.py", "--reviews", str(rev), "--out", str(mat), "--json")
            self.assertEqual(p1.returncode, 0, p1.stderr)
            res = json.loads(p1.stdout)
            r1_types = [c["type"] for c in res["reviewers"][0]["concerns"]]
            r2_types = [c["type"] for c in res["reviewers"][1]["concerns"]]
            self.assertIn("data_leakage_contamination", r1_types)
            self.assertIn("hyperparam_sensitivity", r1_types)
            self.assertIn("missing_std_significance", r2_types)
            mat_txt = mat.read_text(encoding="utf-8")
            self.assertIn("Area Chair Executive Brief", mat_txt)

            draft = d / "response.md"
            draft.write_text(
                "R1.W1: Verified zero overlap.\n"
                "R1.W2: We will add additional experiments in the camera-ready.\n"
                "R2.W1: See differentiation table.\n"
                "R2.W2: Added 5-seed Wilcoxon p<0.01.\n",
                encoding="utf-8",
            )
            p2 = run_cli("rebuttal.py", "--reviews", str(rev), "--draft", str(draft), "--json")
            self.assertEqual(p2.returncode, 0, p2.stdout)
            audit_res = json.loads(p2.stdout)["draft_audit"]
            self.assertTrue(any("[VAGUE-PROMISE]" in w for w in audit_res["warnings"]), audit_res["warnings"])

    def test_workspace_v3_tree_results_tsv_and_disseminate_beamer_poster(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "dissem"
            p_init = run_cli("workspace.py", "--dir", str(root), "--title", "FlashTree", "--subfield", "AI", "--tier", "A", "--venue", "ICML")
            self.assertEqual(p_init.returncode, 0, p_init.stderr)
            hdr = (root / "experiments" / "results.tsv").read_text(encoding="utf-8").splitlines()[0]
            self.assertIn("parent_run_id", hdr)

            p_dis = run_cli("workspace.py", "--dir", str(root), "--disseminate", "--minutes", "10")
            self.assertEqual(p_dis.returncode, 0, p_dis.stderr)
            out_json = json.loads(p_dis.stdout)
            self.assertEqual(out_json["word_budget"], 1300)
            deck = (root / "slides" / "deck.tex").read_text(encoding="utf-8")
            poster = (root / "slides" / "poster_layout.md").read_text(encoding="utf-8")
            script = (root / "slides" / "talk_script.md").read_text(encoding="utf-8")
            self.assertIn("\\documentclass[aspectratio=169,11pt]{beamer}", deck)
            self.assertIn("3-Column Visual Grid", poster)
            self.assertIn("1300 words", script)

    def test_venues_v2_timeline_ml_openreview_and_systems_hotcrp(self):
        # 1. ML OpenReview (NeurIPS) with exact anchored deadline in Chinese
        p1 = run_cli("venues.py", "--venue", "NeurIPS", "--timeline", "--deadline", "2026-05-15", "--lang", "zh")
        self.assertEqual(p1.returncode, 0, p1.stderr)
        self.assertIn("OpenReview", p1.stdout)
        self.assertIn("2026-05-08", p1.stdout)  # T-7d Abstract Registration DDL
        self.assertIn("2026-05-15", p1.stdout)  # T-0d Full Paper DDL
        self.assertIn("AoE", p1.stdout)
        self.assertIn("零 Desk-Reject", p1.stdout)

        # 2. Systems HotCRP (OSDI) JSON + English markdown check
        p2 = run_cli("venues.py", "--venue", "OSDI", "--timeline", "--lang", "en", "--json")
        self.assertEqual(p2.returncode, 0, p2.stderr)
        d2 = json.loads(p2.stdout)
        self.assertEqual(d2["archetype"], "CONF_SYS_SEC_SE_DB")
        self.assertIn("HotCRP", d2["portal"])
        self.assertIn("Shepherding", d2["rebuttal_policy"])
        self.assertTrue(any("Artifact Evaluation" in m["stage"] for m in d2["milestones"]))

    def test_venues_v2_timeline_acl_arr_and_theory_no_rebuttal(self):
        p_acl = run_cli("venues.py", "--venue", "ACL", "--timeline", "--lang", "en", "--json")
        self.assertEqual(p_acl.returncode, 0, p_acl.stderr)
        d_acl = json.loads(p_acl.stdout)
        self.assertEqual(d_acl["archetype"], "CONF_ACL_ARR")
        self.assertTrue(any("Commitment" in m["stage"] for m in d_acl["milestones"]))
        self.assertTrue(any("Limitations" in c for c in d_acl["preflight_checklist"]))

        p_stoc = run_cli("venues.py", "--venue", "STOC", "--timeline", "--lang", "en", "--json")
        self.assertEqual(p_stoc.returncode, 0, p_stoc.stderr)
        d_stoc = json.loads(p_stoc.stdout)
        self.assertEqual(d_stoc["archetype"], "CONF_THEORY")
        self.assertIn("NO rebuttal", d_stoc["rebuttal_policy"])
        self.assertTrue(any("alphabetical" in c.lower() for c in d_stoc["preflight_checklist"]))

    def test_venues_v2_timeline_journals_ieee_nature_and_chinese_zh(self):
        # IEEE Trans (TPAMI)
        p_tp = run_cli("venues.py", "--venue", "TPAMI", "--timeline", "--lang", "en", "--json")
        self.assertEqual(p_tp.returncode, 0, p_tp.stderr)
        d_tp = json.loads(p_tp.stdout)
        self.assertEqual(d_tp["archetype"], "ARCHIVAL_JOURNAL")
        self.assertIn("latexdiff", d_tp["rebuttal_policy"])
        self.assertTrue(any("Galley Proofs" in m["stage"] for m in d_tp["milestones"]))

        # Nature CS (NMI)
        p_nmi = run_cli("venues.py", "--venue", "Nature Machine Intelligence", "--timeline", "--lang", "en", "--json")
        self.assertEqual(p_nmi.returncode, 0, p_nmi.stderr)
        d_nmi = json.loads(p_nmi.stdout)
        self.assertEqual(d_nmi["archetype"], "NATURE_SCIENCE_JOURNAL")
        self.assertTrue(any("Source Data" in c for c in d_nmi["preflight_checklist"]))
        self.assertIn("Embargo", d_nmi["arxiv_policy"])

        # Chinese Core T1 (fuzzy match by Chinese title '计算机学报' -> CJC)
        p_zh = run_cli("venues.py", "--venue", "计算机学报", "--timeline", "--lang", "zh")
        self.assertEqual(p_zh.returncode, 0, p_zh.stderr)
        self.assertIn("CJC", p_zh.stdout)
        self.assertIn("GB/T 7714-2015", p_zh.stdout)
        self.assertIn("保密审查", p_zh.stdout)
        self.assertIn("网络首发", p_zh.stdout)

    def test_workspace_v31_auto_generates_submission_timeline_with_deadline(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "iclr_ws"
            p = run_cli(
                "workspace.py", "--dir", str(root), "--title", "DeadlineFlow",
                "--subfield", "AI", "--tier", "A", "--venue", "ICLR", "--deadline", "2026-10-01",
            )
            self.assertEqual(p.returncode, 0, p.stderr)
            tl = root / "submission_timeline.md"
            self.assertTrue(tl.exists())
            tl_txt = tl.read_text(encoding="utf-8")
            self.assertIn("2026-09-24", tl_txt)  # T-7d Abstract DDL
            self.assertIn("2026-10-01", tl_txt)
            self.assertIn("OpenReview", tl_txt)
            state = json.loads((root / "paper_state.json").read_text(encoding="utf-8"))
            self.assertEqual(state["venue_plan"]["primary"]["target_deadline"], "2026-10-01")
            self.assertIn("2026-10-01", (root / "work_plan.md").read_text(encoding="utf-8"))

    def test_db_v12_2026_12_ground_truth_and_no_delisted_mtap(self):
        db = json.loads((REPO_ROOT / "data" / "cs_venues_db.json").read_text(encoding="utf-8"))
        self.assertEqual(db["schema_version"], "1.2")
        self.assertEqual(db["last_verified"], "2026-12-25")
        by_abbr = {v["abbr"]: v for v in db["venues"]}
        # CCF 7th Ed (2026-03-31) verified A-tier upgrades & transitions
        self.assertEqual((by_abbr["TMM"]["tier"], by_abbr["TMM"]["ccf"]), ("A", "A"))
        self.assertEqual((by_abbr["Bioinfo"]["tier"], by_abbr["Bioinfo"]["ccf"]), ("A", "A"))
        self.assertEqual((by_abbr["ATC"]["tier"], by_abbr["ATC"]["ccf"]), ("A", "A"))
        self.assertIn("ACM SIGOPS", by_abbr["ATC"]["full_name"])
        self.assertEqual((by_abbr["HPDC"]["tier"], by_abbr["HPDC"]["ccf"]), ("A", "A"))
        # SCIE-delisted MTAP replaced by active SCIE MMSJ
        self.assertNotIn("MTAP", by_abbr)
        self.assertEqual(by_abbr["MMSJ"]["ccf"], "C")
        # CCF 2025 Chinese Computing High-Quality Journal Catalog T1/T2 accuracy
        self.assertEqual(by_abbr["JEIT-ZH"]["ccf"], "T1")
        self.assertEqual(by_abbr["JCIP-ZH"]["ccf"], "T1")
        self.assertEqual(by_abbr["PR-AI-ZH"]["ccf"], "T2")
        # Nickname resolution for transitioned USENIX ATC -> ACM SIGOPS ATC
        p_atc = run_cli("venues.py", "--venue", "USENIX ATC", "--timeline", "--lang", "en", "--json")
        self.assertEqual(p_atc.returncode, 0, p_atc.stderr)
        self.assertEqual(json.loads(p_atc.stdout)["venue"]["abbr"], "ATC")

    def test_experiments_datasets_catalog_covers_all_10_subfields(self):
        p = run_cli("experiments.py", "--datasets", "--json")
        self.assertEqual(p.returncode, 0, p.stderr)
        data = json.loads(p.stdout)
        curated = data["curated"]
        sfs = {b["subfield"] for b in curated}
        self.assertEqual(sfs, {"SYS", "NET", "SEC", "SEPL", "DBDM", "THEORY", "GM", "AI", "HCI", "CROSS"})
        p_sec = run_cli("experiments.py", "--datasets", "--subfield", "SEC", "--offline")
        self.assertEqual(p_sec.returncode, 0, p_sec.stderr)
        self.assertIn("AgentDojo", p_sec.stdout)
        self.assertIn("hf-mirror.com", p_sec.stdout)

    def test_experiments_audit_data_catches_leakage_temporal_imbalance_and_pii(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            train_csv = d / "train.csv"
            test_csv = d / "test.csv"
            card = d / "experiments" / "dataset_card.md"
            # Build imbalanced train set with 1 leaked sample, 1 temporal-future sample, 1 NaN, and 1 PII email
            train_rows = [
                "id,date,text,score,label",
                "u1,2025-01-10,Clean training example alpha,0.5,0",
                "u2,2025-01-11,Leaked prompt injection sample!,0.8,1",
                "u3,2026-06-01,Future timestamp leaks past test,nan,0",
                "u4,2025-01-12,Contact alice@secretlab.edu for details,0.3,0",
                "u5,2025-01-13,Benign sample five,0.2,0",
                "u6,2025-01-14,Benign sample six,0.4,0",
                "u7,2025-01-15,Benign sample seven,0.6,0",
                "u8,2025-01-16,Benign sample eight,0.7,0",
            ]
            test_rows = [
                "id,date,text,score,label",
                "u2,2025-05-01,leaked prompt injection sample,0.9,1",
                "u9,2025-05-02,Fresh test sample nine,0.4,0",
            ]
            train_csv.write_text("\n".join(train_rows) + "\n", encoding="utf-8")
            test_csv.write_text("\n".join(test_rows) + "\n", encoding="utf-8")

            p = run_cli(
                "experiments.py", "--audit-data", str(d),
                "--label-col", "label", "--text-col", "text", "--id-col", "id", "--time-col", "date",
                "--card-out", str(card), "--json",
            )
            self.assertEqual(p.returncode, 1)
            rep = json.loads(p.stdout)
            for tag in ("[DATA-LEAKAGE-NORMALIZED]", "[ID-LEAKAGE]", "[TEMPORAL-LEAKAGE]", "[NAN-INF-VALUES]"):
                self.assertTrue(any(tag in e for e in rep["errors"]), rep["errors"])
            for tag in ("[CLASS-IMBALANCE]", "[PII-DETECTED]"):
                self.assertTrue(any(tag in w for w in rep["warnings"]), rep["warnings"])
            self.assertTrue(card.exists())
            self.assertIn("SHA-256", card.read_text(encoding="utf-8"))

    def test_experiments_runner_multiseed_resume_oom_nan_and_stats_chain(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "exp_proj"
            run_cli("workspace.py", "--dir", str(root), "--title", "RunnerTest", "--subfield", "AI", "--tier", "A", "--venue", "ICLR")
            # 1. Valid multi-seed script emitting JSON metrics
            train_py = root / "train.py"
            train_py.write_text(
                "import argparse, json\n"
                "ap = argparse.ArgumentParser()\n"
                "ap.add_argument('--method'); ap.add_argument('--seed', type=int)\n"
                "a = ap.parse_args()\n"
                "base = 80.0 if a.method == 'base' else 86.5\n"
                "acc = round(base + (a.seed % 5) * 0.4, 2)\n"
                "print(json.dumps({'acc': acc, 'lat_ms': round(12.0 - (2.0 if a.method=='ours' else 0.0) + (a.seed%3)*0.1, 2)}))\n",
                encoding="utf-8",
            )
            cmd = f'"{sys.executable}" train.py --method {{method}} --seed {{seed}}'
            # Dry run first
            p_dry = run_cli("experiments.py", "--run", "--project", str(root), "--dataset", "bench", "--seeds", "42,43,44", "--grid", "method=base,ours", "--cmd", cmd, "--dry-run", "--json")
            self.assertEqual(p_dry.returncode, 0, p_dry.stderr)
            self.assertEqual(json.loads(p_dry.stdout)["total_jobs"], 6)

            # Real 6-run sweep
            p_run = run_cli("experiments.py", "--run", "--project", str(root), "--dataset", "bench", "--seeds", "42,43,44", "--grid", "method=base,ours", "--primary-metric", "acc", "--cmd", cmd, "--json")
            self.assertEqual(p_run.returncode, 0, p_run.stdout)
            r_run = json.loads(p_run.stdout)
            self.assertEqual(r_run["succeeded"], 6)
            self.assertEqual(r_run["stats_rows"], 6)
            stats_csv = Path(r_run["stats_csv"])
            self.assertTrue(stats_csv.exists())

            # Resume skips all 6 already-OK runs!
            p_res = run_cli("experiments.py", "--run", "--project", str(root), "--dataset", "bench", "--seeds", "42,43,44", "--grid", "method=base,ours", "--cmd", cmd, "--resume", "--json")
            self.assertEqual(p_res.returncode, 0)
            self.assertEqual(json.loads(p_res.stdout)["skipped_resume"], 6)

            # Pipe stats_input.csv directly into scripts/stats.py!
            p_st = run_cli("stats.py", "--input", str(stats_csv), "--metrics", "acc,lat_ms", "--lower-better", "lat_ms", "--ours", "ours", "--delta", "--json")
            self.assertEqual(p_st.returncode, 0, p_st.stderr)
            st_out = json.loads(p_st.stdout)
            self.assertEqual(set(st_out["methods"]), {"base", "ours"})
            self.assertIn("bench|acc", st_out["deltas_vs_best_baseline"])

            # Failure diagnostics: OOM + NaN + Zero-Variance seeds
            bad_py = root / "bad.py"
            bad_py.write_text("import sys; print('loss=nan'); print('RuntimeError: CUDA out of memory', file=sys.stderr); sys.exit(1)\n", encoding="utf-8")
            p_bad = run_cli("experiments.py", "--run", "--project", str(root), "--dataset", "oom", "--seeds", "1", "--cmd", f'"{sys.executable}" bad.py', "--json")
            self.assertEqual(p_bad.returncode, 1)
            r_bad = json.loads(p_bad.stdout)
            self.assertTrue(any("[OOM-FAILURE]" in e and "[NAN-DIVERGENCE]" in e for e in r_bad["errors"]), r_bad["errors"])

            det_py = root / "det.py"
            det_py.write_text("print('acc=75.0')\n", encoding="utf-8")
            p_det = run_cli("experiments.py", "--run", "--project", str(root), "--dataset", "const", "--seeds", "1,2,3", "--cmd", f'"{sys.executable}" det.py', "--json")
            self.assertEqual(p_det.returncode, 0)
            self.assertTrue(any("[ZERO-VARIANCE-SEEDS]" in w for w in json.loads(p_det.stdout)["warnings"]))

    def test_experiments_env_check_and_parse_logs(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "env_proj"
            (root / "experiments" / "logs").mkdir(parents=True)
            p_env = run_cli("experiments.py", "--env-check", "--project", str(root), "--json")
            self.assertEqual(p_env.returncode, 0, p_env.stderr)
            self.assertTrue((root / "experiments" / "hardware_env.json").exists())
            self.assertIn("paper_setup_sentence", json.loads(p_env.stdout))

            # Create 2 clean logs + 1 NaN log
            (root / "experiments" / "logs" / "ours_s42.log").write_text("epoch=10 acc=91.2 f1=89.5\n", encoding="utf-8")
            (root / "experiments" / "logs" / "ours_s43.log").write_text("epoch=10 acc=91.8 f1=90.1\n", encoding="utf-8")
            (root / "experiments" / "logs" / "bad_s44.log").write_text("epoch=2 loss=nan\n", encoding="utf-8")
            out_csv = root / "experiments" / "results" / "parsed.csv"
            p_log = run_cli("experiments.py", "--parse-logs", str(root / "experiments" / "logs"), "--out", str(out_csv), "--json")
            self.assertEqual(p_log.returncode, 1)
            rep = json.loads(p_log.stdout)
            self.assertEqual(rep["ok_runs"], 2)
            self.assertEqual(rep["failed_runs"], 1)
            self.assertTrue(out_csv.exists())
            self.assertTrue(any("[LOW-SEEDS]" in w for w in rep["warnings"]), rep["warnings"])

    def test_audit_stage_s3_gate_and_all_dashboard(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "s3_proj"
            run_cli("workspace.py", "--dir", str(root), "--title", "Stage3Gate", "--subfield", "AI", "--tier", "A", "--venue", "NeurIPS")
            # Initially blocked (no results)
            p_blk = run_cli("audit.py", "--project", str(root), "--stage", "S3", "--json")
            self.assertEqual(p_blk.returncode, 1)
            self.assertEqual(json.loads(p_blk.stdout)["verdict"], "BLOCKED")

            # Populate clean protocol, dataset card, hardware env, and 3-seed results
            (root / "experiments" / "protocol.md").write_text("# Experiment Protocol\nDatasets: MMLU. Seeds: 42,43,44.\n", encoding="utf-8")
            (root / "experiments" / "dataset_card.md").write_text("# Dataset Card\nVerified clean.\n", encoding="utf-8")
            run_cli("experiments.py", "--env-check", "--project", str(root))
            (root / "experiments" / "results.tsv").write_text(
                "run_id\tparent_run_id\ttimestamp\thypothesis\tchange_summary\tprimary_metric\tbaseline_delta\tseed_n\tdecision\tnotes\n"
                "r1\troot\t2026-12-25\th1\tours\tacc=88.2\t+2.1\t3\tKEEP\tok\n",
                encoding="utf-8",
            )
            for sd, val in ((42, 88.1), (43, 88.5), (44, 87.9)):
                (root / "experiments" / "results" / f"ours_s{sd}.json").write_text(
                    json.dumps({"run_id": f"ours_s{sd}", "dataset": "mmlu", "method": "ours", "seed": sd, "status": "OK", "metrics": {"acc": val}}),
                    encoding="utf-8",
                )
            p_ok = run_cli("audit.py", "--project", str(root), "--stage", "S3", "--advance", "--json")
            self.assertEqual(p_ok.returncode, 0, p_ok.stdout)
            rep_ok = json.loads(p_ok.stdout)
            self.assertEqual(rep_ok["verdict"], "READY")
            self.assertIn("`S3 Audit`", (root / "evaluation_log.md").read_text(encoding="utf-8"))
            state = json.loads((root / "paper_state.json").read_text(encoding="utf-8"))
            self.assertTrue(state["gates_approved"]["gate_2_experiment_integrity"])

            # Verify S3 appears in --stage ALL dashboard
            p_all = run_cli("audit.py", "--project", str(root), "--stage", "ALL", "--json")
            self.assertIn("S3", json.loads(p_all.stdout)["stages"])

    def test_datasets_v2_catalog_40plus_and_download_script(self):
        p = run_cli("datasets.py", "--catalog", "--json")
        self.assertEqual(p.returncode, 0, p.stderr)
        curated = json.loads(p.stdout)["curated"]
        self.assertGreaterEqual(len(curated), 40)
        self.assertTrue(any("C-Eval" in b["name"] for b in curated))
        self.assertTrue(any("MMMU" in b["name"] for b in curated))
        with tempfile.TemporaryDirectory() as td:
            dl = Path(td) / "dl.py"
            p_dl = run_cli("datasets.py", "--download-script", str(dl), "--dataset-id", "TIGER-Lab/MMLU-Pro")
            self.assertEqual(p_dl.returncode, 0, p_dl.stderr)
            txt = dl.read_text(encoding="utf-8")
            self.assertIn("hf-mirror.com", txt)
            self.assertIn("sha256_manifest.json", txt)

    def test_datasets_v2_forensics_ngram_conflict_target_leak_and_shift(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            # Train has: contradictory labels on same row, target-leaking feature proxy (proxy == label),
            # 10-word span that embeds into a longer test prompt (n-gram contamination), mojibake, and label/length shift!
            train_rows = [
                "text,proxy,num_x,label",
                "short alpha beta gamma delta epsilon zeta eta theta iota,1,10,1",
                "short alpha beta gamma delta epsilon zeta eta theta iota,1,10,0",  # LABEL-CONFLICT!
            ] + [f"clean train item {i} with normal words,{i % 2},{i},{i % 2}" for i in range(46)] + [
                "clean train item mojibake \ufffd,1,9999,1",
            ]
            # Test has much longer text containing the exact 6-gram span + shifted label prior (100% label=1)
            test_rows = [
                "text,proxy,num_x,label",
                "This much longer unseen prompt actually wraps short alpha beta gamma delta epsilon zeta eta theta iota inside extra context words here for eval,1,10,1",
                "Another very long evaluation paragraph with lots of additional context tokens to trigger a clear length shift compared to short training rows,1,12,1",
            ]
            (d / "train.csv").write_text("\n".join(train_rows) + "\n", encoding="utf-8")
            (d / "test.csv").write_text("\n".join(test_rows) + "\n", encoding="utf-8")
            p = run_cli("datasets.py", "--audit", str(d), "--label-col", "label", "--text-col", "text", "--ngram", "6", "--json")
            self.assertEqual(p.returncode, 1)
            rep = json.loads(p.stdout)
            self.assertTrue(any("[LABEL-CONFLICT]" in e for e in rep["errors"]), rep["errors"])
            for tag in ("[NGRAM-CONTAMINATION]", "[TARGET-LEAKAGE-SUSPECT]", "[LABEL-SHIFT]", "[LENGTH-SHIFT]", "[ENCODING-MOJIBAKE]"):
                self.assertTrue(any(tag in w for w in rep["warnings"]), f"Missing {tag} in {rep['warnings']}")

    def test_datasets_v2_unstructured_media_folder_sha256_leak_and_bad_png(self):
        import struct
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "img_ds"
            (root / "train" / "cat").mkdir(parents=True)
            (root / "train" / "dog").mkdir(parents=True)
            (root / "test" / "cat").mkdir(parents=True)
            good_png = (
                b"\x89PNG\r\n\x1a\n"
                + struct.pack(">I", 13) + b"IHDR" + struct.pack(">IIBBBBB", 64, 64, 8, 2, 0, 0, 0) + b"\x00\x00\x00\x00"
                + struct.pack(">I", 0) + b"IEND" + b"\x00\x00\x00\x00"
            )
            (root / "train" / "cat" / "a.png").write_bytes(good_png)
            (root / "train" / "dog" / "broken.png").write_bytes(b"NOT_A_PNG_HEADER_12345")
            # Renamed identical binary copy leaked into test!
            (root / "test" / "cat" / "renamed_dup.png").write_bytes(good_png)
            p = run_cli("datasets.py", "--audit", str(root), "--json")
            self.assertEqual(p.returncode, 1)
            rep = json.loads(p.stdout)
            self.assertEqual(rep["mode"], "media_folder")
            self.assertTrue(any("[MEDIA-LEAKAGE-EXACT]" in e for e in rep["errors"]), rep["errors"])
            self.assertTrue(any("[INVALID-IMAGE-HEADER]" in e for e in rep["errors"]), rep["errors"])

    def test_datasets_v2_clean_and_leakage_proof_splits_stratified_group_temporal(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            # 1. Test --clean removes NaN, dup & train->test leak while preserving test
            tr = d / "raw_train.csv"
            te = d / "raw_test.csv"
            tr.write_text("text,val,label\nalpha,1,0\nalpha,1,0\nleaked,2,1\nbad,nan,0\nbeta,3,1\n", encoding="utf-8")
            te.write_text("text,val,label\nleaked,2,1\ngamma,4,0\n", encoding="utf-8")
            cdir = d / "cleaned"
            p_c = run_cli("datasets.py", "--clean", "--train", str(tr), "--test", str(te), "--text-col", "text", "--out-dir", str(cdir))
            self.assertEqual(p_c.returncode, 0, p_c.stderr)
            man = json.loads(p_c.stdout)
            self.assertEqual(man["splits"]["train"]["dropped_cross_leak"], 1)
            self.assertEqual(man["splits"]["train"]["dropped_nan_inf"], 1)
            self.assertEqual(man["splits"]["test"]["clean_rows"], 2)  # canonical test preserved!
            # Re-auditing cleaned outputs must PASS 100%
            p_chk = run_cli("datasets.py", "--audit", "--train", str(cdir / "raw_train.csv"), "--test", str(cdir / "raw_test.csv"), "--text-col", "text", "--json")
            self.assertEqual(p_chk.returncode, 0, p_chk.stdout)

            # 2. Test leakage-proof --split across group, temporal, and stratified modes
            raw_all = d / "all.csv"
            rows = ["pid,date,feat,label"]
            for i in range(20):
                rows.append(f"p{i // 2},2025-01-{i + 1:02d},sample_{i},{i % 2}")
            rows.append("p0,2025-01-01,sample_0,0")  # duplicate row that MUST be deduped before split
            raw_all.write_text("\n".join(rows) + "\n", encoding="utf-8")

            for strat, extra in [
                ("stratified", ("--label-col", "label")),
                ("group", ("--id-col", "pid")),
                ("temporal", ("--time-col", "date")),
            ]:
                sdir = d / f"split_{strat}"
                ps = run_cli("datasets.py", "--split", str(raw_all), "--strategy", strat, *extra, "--out-dir", str(sdir))
                self.assertEqual(ps.returncode, 0, f"{strat} failed: {ps.stdout} {ps.stderr}")
                sres = json.loads(ps.stdout)
                self.assertTrue(sres["post_split_audit_passed"], sres)
                self.assertEqual(sres["deduped_rows"], 20)

    def test_datasets_v2_iaa_cohen_fleiss_krippendorff_and_croissant_jsonld(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            # 2-rater near-perfect annotations -> high Cohen's k, Fleiss' k & Krippendorff's alpha
            ann = d / "annotations.csv"
            ann.write_text(
                "id,r1,r2\n"
                "1,1,1\n2,1,1\n3,2,2\n4,2,2\n5,3,3\n6,3,3\n7,1,1\n8,2,2\n9,3,3\n10,2,3\n",
                encoding="utf-8",
            )
            p_iaa = run_cli("datasets.py", "--iaa", str(ann), "--ordinal", "--json")
            self.assertEqual(p_iaa.returncode, 0, p_iaa.stdout)
            iaa = json.loads(p_iaa.stdout)
            self.assertGreater(iaa["cohen_kappa"], 0.80)
            self.assertGreater(iaa["fleiss_kappa"], 0.80)
            self.assertGreater(iaa["krippendorff_alpha"], 0.85)
            self.assertEqual(iaa["krippendorff_level"], "ordinal")

            # Croissant 1.0 JSON-LD export
            (d / "train.csv").write_text("text,label\na,0\nb,1\n", encoding="utf-8")
            croiss = d / "croissant.json"
            p_cr = run_cli("datasets.py", "--audit", str(d / "train.csv"), "--croissant-out", str(croiss), "--dataset-name", "BenchX", "--json")
            self.assertEqual(p_cr.returncode, 0, p_cr.stdout)
            cobj = json.loads(croiss.read_text(encoding="utf-8"))
            self.assertEqual(cobj["conformsTo"], "http://mlcommons.org/croissant/1.0")
            self.assertEqual(cobj["name"], "BenchX")
            self.assertTrue(len(cobj["distribution"]) == 1 and cobj["distribution"][0]["sha256"])

    def test_audit_stage_s3_blocks_when_dataset_card_is_blocked(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "leak_s3"
            run_cli("workspace.py", "--dir", str(root), "--title", "LeakBlock", "--subfield", "AI", "--tier", "A")
            (root / "experiments" / "protocol.md").write_text("Clean protocol.\n", encoding="utf-8")
            (root / "experiments" / "results" / "r1.json").write_text(json.dumps({"acc": 90.0}), encoding="utf-8")
            # Write a BLOCKED dataset_card.md (as produced by datasets.py --audit when leakage exists)
            (root / "experiments" / "dataset_card.md").write_text(
                "# Dataset Provenance Card\n- **Audited**: `2026-12-25` · **Gate Verdict**: `BLOCKED`\n",
                encoding="utf-8",
            )
            p = run_cli("audit.py", "--project", str(root), "--stage", "S3", "--json")
            self.assertEqual(p.returncode, 1)
            rep = json.loads(p.stdout)
            self.assertEqual(rep["verdict"], "BLOCKED")
            self.assertTrue(any("[BLOCKED-DATASET-CARD]" in e for e in rep["detail"]["errors"]), rep["detail"]["errors"])


class TestSixSubfieldEndToEndSimulations(unittest.TestCase):
    def _write_sections(self, root: Path, mapping: dict):
        for k, v in mapping.items():
            (root / "paper" / "sections" / k).write_text(v, encoding="utf-8")

    def _make_demo_fig(self, out_dir: Path, preset: str, lang: str = "en"):
        args = ["--demo-test", str(out_dir), "--preset", preset]
        if lang != "en":
            args.extend(["--lang", lang])
        run_cli("figures.py", *args)
        pdf = out_dir / f"demo_{preset}_{lang}.pdf"
        if not pdf.exists():
            # Zero-dependency CI fallback when optional matplotlib is not installed
            out_dir.mkdir(parents=True, exist_ok=True)
            pdf.write_bytes(b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n")

    def _run_ready_100(self, root: Path, extra_args=()):
        p = run_cli("audit.py", "--project", str(root), "--stage", "S6", *extra_args, "--json")
        rep = json.loads(p.stdout)
        self.assertEqual(p.returncode, 0, rep)
        self.assertEqual(rep["verdict"], "READY", rep)
        self.assertEqual(rep["readiness_score"], 100, rep)

    def test_e2e_1_sys_osdi_tier_a(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "sys"
            run_cli("workspace.py", "--dir", str(root), "--title", "SlabKV", "--subfield", "SYS", "--tier", "A", "--venue", "OSDI", "--archetype", "L2")
            (root / "experiments" / "results" / "m.json").write_text(json.dumps({"speedup": 1.84, "p99_ms": 14.2}), encoding="utf-8")
            (root / "paper" / "refs.bib").write_text("@inproceedings{kwon2023vllm, author={Woosuk Kwon}, title={vLLM}, booktitle={SOSP}, year={2023}}\n", encoding="utf-8")
            self._make_demo_fig(root / "figures" / "out", "ieee_single")
            self._write_sections(root, {
                "00_abstract.tex": "Contiguous allocation wastes GPU memory. SlabKV cuts P99 latency to 14.2 ms with 1.84x throughput.\n",
                "01_introduction.tex": "Long-context serving hits fragmentation~\\cite{kwon2023vllm}. Section~\\ref{sec:03_design} details our design.\n",
                "02_background_motivation.tex": "Trace workloads show uneven slab lifetimes.\n",
                "03_design.tex": "SlabKV coalesces pages dynamically.\n",
                "04_implementation.tex": "Implemented in 3,100 lines of C++ and CUDA.\n",
                "05_evaluation.tex": "SlabKV achieves 14.2 ms P99 latency and 1.84x throughput (Figure~\\ref{fig:sys}).\n\\begin{figure}\\includegraphics{figures/out/demo_ieee_single_en.pdf}\\label{fig:sys}\\end{figure}\n",
                "06_related_work.tex": "Prior paging~\\cite{kwon2023vllm} lacks coalescing.\n",
                "07_conclusion.tex": "SlabKV sustains 1.84x throughput at 14.2 ms P99.\n",
            })
            (root / "claim_evidence_map.md").write_text(
                "| Claim ID | Section | Exact Manuscript Claim | Headline Number(s) | Evidence Artifact / Source Path | Metric Scope & Conditions | Audit Status |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| `C1` | Abstract | Cuts P99 and boosts throughput | `14.2 ms, 1.84x` | `experiments/results/m.json` | A100, 3 runs | `VERIFIED` |\n",
                encoding="utf-8",
            )
            self._run_ready_100(root)

    def test_e2e_2_sec_oakland_tier_s_with_rebuttal(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "sec"
            run_cli("workspace.py", "--dir", str(root), "--title", "CertGuard", "--subfield", "SEC", "--tier", "S", "--venue", "IEEE-SP", "--archetype", "L4")
            (root / "experiments" / "results" / "s.json").write_text(json.dumps({"asr": 1.8, "ms": 3.4}), encoding="utf-8")
            (root / "paper" / "refs.bib").write_text("@inproceedings{c2023, author={N. Carlini}, title={Aligned}, booktitle={NeurIPS}, year={2023}}\n", encoding="utf-8")
            self._make_demo_fig(root / "figures" / "out", "ieee_single")
            self._write_sections(root, {
                "00_abstract.tex": "Prompt injections hijack agents. CertGuard lowers adaptive ASR to 1.8\\% at 3.4 ms overhead.\n",
                "01_introduction.tex": "Adaptive attackers bypass filters~\\cite{c2023}. Section~\\ref{sec:02_threat_model} states our threat model.\n",
                "02_threat_model.tex": "The adversary controls untrusted web inputs outside the TCB.\n",
                "03_design.tex": "CertGuard isolates untrusted spans with capability tokens.\n",
                "04_security_analysis.tex": "\\begin{proof} Capability checks guarantee isolation.\\end{proof}\n",
                "05_evaluation.tex": "Adaptive ASR falls to 1.8\\% at 3.4 ms overhead.\n",
                "06_ethics_disclosure.tex": "All tests ran in isolated sandboxes under institutional ethics review.\n",
                "07_related_work.tex": "Alignment evaluations~\\cite{c2023} expose adaptive bypasses.\n",
                "08_conclusion.tex": "CertGuard bounds adaptive ASR to 1.8\\% at 3.4 ms overhead.\n",
            })
            (root / "claim_evidence_map.md").write_text(
                "| Claim ID | Section | Exact Manuscript Claim | Headline Number(s) | Evidence Artifact / Source Path | Metric Scope & Conditions | Audit Status |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| `C1` | Abstract | Cuts adaptive ASR | `1.8%, 3.4 ms` | `experiments/results/s.json` | Adaptive suite | `VERIFIED` |\n",
                encoding="utf-8",
            )
            self._run_ready_100(root, ("--anonymity",))
            (root / "rebuttal" / "reviews_raw.md").write_text("## Reviewer 1\n### Weaknesses\n1. Evaluate multi-turn injections.\n", encoding="utf-8")
            (root / "rebuttal" / "response.md").write_text("R1.W1: Added 5-turn adaptive benchmark; ASR remains 1.8%.\n", encoding="utf-8")
            self.assertEqual(run_cli("audit.py", "--project", str(root), "--stage", "S7B").returncode, 0)

    def test_e2e_3_sepl_icse_tier_a_with_artifact(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "sepl"
            run_cli("workspace.py", "--dir", str(root), "--title", "PatchLens", "--subfield", "SEPL", "--tier", "A", "--venue", "ICSE", "--archetype", "L1")
            (root / "experiments" / "results" / "se.json").write_text(json.dumps({"resolved_pct": 64.2}), encoding="utf-8")
            (root / "paper" / "refs.bib").write_text("@inproceedings{j2024, author={C. Jimenez}, title={SWE-bench}, booktitle={ICLR}, year={2024}}\n", encoding="utf-8")
            self._make_demo_fig(root / "figures" / "out", "acm_single")
            self._write_sections(root, {
                "00_abstract.tex": "Automated program repair struggles on cross-file bugs. PatchLens resolves 64.2\\% of issues.\n",
                "01_introduction.tex": "Repository-level benchmarks~\\cite{j2024} challenge local repair tools. Section~\\ref{sec:05_threats_to_validity} details validity threats.\n",
                "02_background.tex": "Cross-file call graphs capture hidden side effects.\n",
                "03_approach.tex": "PatchLens indexes symbol dependencies prior to patch synthesis.\n",
                "04_evaluation.tex": "PatchLens resolves 64.2\\% of bugs across 5 seeds (Wilcoxon $p < 0.01$).\n",
                "05_threats_to_validity.tex": "Internal, external, construct, and conclusion validity threats are bounded by multi-seed tests.\n",
                "06_related_work.tex": "Prior benchmarks~\\cite{j2024} established repository repair metrics.\n",
                "07_conclusion.tex": "PatchLens raises repository repair resolution to 64.2\\%.\n",
            })
            (root / "claim_evidence_map.md").write_text(
                "| Claim ID | Section | Exact Manuscript Claim | Headline Number(s) | Evidence Artifact / Source Path | Metric Scope & Conditions | Audit Status |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| `C1` | Abstract | Resolves 64.2% bugs | `64.2%` | `experiments/results/se.json` | 5 seeds | `VERIFIED` |\n",
                encoding="utf-8",
            )
            self._run_ready_100(root)

    def test_e2e_4_ai_iclr_tier_s(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "ai"
            run_cli("workspace.py", "--dir", str(root), "--title", "GradAlign", "--subfield", "AI", "--tier", "S", "--venue", "ICLR", "--archetype", "L1")
            (root / "experiments" / "results" / "ai.json").write_text(json.dumps({"mmlu": 86.5}), encoding="utf-8")
            (root / "code").mkdir()
            (root / "code" / "cfg.yaml").write_text("learning_rate: 2e-5\nepochs: 3\nseed: 42\n", encoding="utf-8")
            (root / "paper" / "refs.bib").write_text("@inproceedings{r2024, author={R. Rafailov}, title={DPO}, booktitle={NeurIPS}, year={2023}}\n", encoding="utf-8")
            self._make_demo_fig(root / "figures" / "out", "neurips_full")
            self._write_sections(root, {
                "00_abstract.tex": "Preference tuning suffers length bias. GradAlign reaches 86.5\\% accuracy on MMLU.\n",
                "01_introduction.tex": "Offline preference objectives~\\cite{r2024} drift under length skew. Section~\\ref{sec:03_method} defines our objective.\n",
                "02_related_work.tex": "Direct preference optimization~\\cite{r2024} avoids online reward modeling.\n",
                "03_method.tex": "We train with learning rate 2e-5 for 3 epochs using weight $\\beta$.\n\\begin{equation}L = \\frac{1}{N}\\sum_i \\beta \\ell_i\\end{equation}\n",
                "04_experiments.tex": "GradAlign achieves 86.5\\% accuracy on MMLU across 5 seeds.\n",
                "05_conclusion.tex": "Limitations: evaluated on models up to 32B parameters. GradAlign sustains 86.5\\% on MMLU.\n",
            })
            (root / "claim_evidence_map.md").write_text(
                "| Claim ID | Section | Exact Manuscript Claim | Headline Number(s) | Evidence Artifact / Source Path | Metric Scope & Conditions | Audit Status |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| `C1` | Abstract | Achieves 86.5% on MMLU | `86.5%` | `experiments/results/ai.json` | 5 seeds | `VERIFIED` |\n",
                encoding="utf-8",
            )
            self._run_ready_100(root)

    def test_e2e_5_theory_stoc_tier_s(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "theory"
            run_cli("workspace.py", "--dir", str(root), "--title", "Tight Streaming Sketches", "--subfield", "THEORY", "--tier", "S", "--venue", "STOC", "--archetype", "L6")
            (root / "paper" / "refs.bib").write_text("@inproceedings{w2014, author={D. Woodruff}, title={Sketching}, booktitle={FOCS}, year={2014}}\n", encoding="utf-8")
            self._make_demo_fig(root / "figures" / "out", "neurips_full")
            self._write_sections(root, {
                "00_abstract.tex": "Linear sketching faces space lower bounds. We give an optimal algorithm matching the lower bound up to constants.\n",
                "01_introduction.tex": "Prior sketches~\\cite{w2014} lose logarithmic factors. Section~\\ref{sec:02_technical_overview} outlines the proof.\n",
                "02_technical_overview.tex": "Our proof roadmap combines level sampling with martingale concentration.\n",
                "03_preliminaries.tex": "Parameter $\\varepsilon$ controls approximation accuracy.\n",
                "04_main_results.tex": "\\begin{theorem}Our algorithm uses $O(\\varepsilon^{-2})$ words.\\end{theorem}\n\\begin{proof}We prove the bound via induction.\\end{proof}\n",
                "05_conclusion.tex": "Closing the multiplicative constant remains open.\n",
            })
            (root / "claim_evidence_map.md").write_text(
                "| Claim ID | Section | Exact Manuscript Claim | Headline Number(s) | Evidence Artifact / Source Path | Metric Scope & Conditions | Audit Status |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| `C1` | §4 | Optimal space bound | `Theorem 1` | `paper/sections/04_main_results.tex` | Turnstile model | `VERIFIED` |\n",
                encoding="utf-8",
            )
            self._run_ready_100(root)

    def test_e2e_6_zh_t1_cjc(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "zh_cjc"
            run_cli("workspace.py", "--dir", str(root), "--title", "高并发动态图索引优化", "--subfield", "DBDM", "--tier", "ZH", "--venue", "CJC", "--archetype", "L1", "--lang", "zh")
            (root / "experiments" / "results" / "z.json").write_text(json.dumps({"qps_gain": 42.6, "mem_gb": 11.4}), encoding="utf-8")
            (root / "paper" / "refs.bib").write_text("@article{z2025, author={张三 and 李四}, title={图索引调度}, journal={计算机学报}, year={2025}}\n", encoding="utf-8")
            self._make_demo_fig(root / "figures" / "out", "zh_single", "zh")
            self._write_sections(root, {
                "00_abstract.tex": "高并发动态图查询面临索引维护代价高的问题。本文提出分段增量索引，在 LDBC 数据集上将吞吐提升 42.6\\%，内存占用为 11.4 GB。\n",
                "01_introduction.tex": "现有静态索引难以兼顾更新延迟~\\cite{z2025}。第~\\ref{sec:03_method} 节给出形式化定义。\n",
                "02_related_work.tex": "前人研究~\\cite{z2025} 讨论了静态调度，未覆盖高频写偏斜场景。\n",
                "03_method.tex": "增量更新复杂度为 $O(\\log |V|)$。\n",
                "04_experiments.tex": "实验显示吞吐提升 42.6\\%（配对 t检验，$p < 0.01$），峰值内存 11.4 GB。\n",
                "05_conclusion.tex": "分段增量索引在读多写偏斜负载下将吞吐提升 42.6\\%。\n",
            })
            (root / "claim_evidence_map.md").write_text(
                "| Claim ID | Section | Exact Manuscript Claim | Headline Number(s) | Evidence Artifact / Source Path | Metric Scope & Conditions | Audit Status |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| `C1` | 摘要 | 吞吐提升且内存可控 | `42.6%, 11.4 GB` | `experiments/results/z.json` | LDBC 3 seeds | `VERIFIED` |\n",
                encoding="utf-8",
            )
            self._run_ready_100(root)


if __name__ == "__main__":
    unittest.main()

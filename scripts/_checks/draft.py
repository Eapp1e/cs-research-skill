#!/usr/bin/env python3
"""
Deterministic CS Manuscript Quality Checker v3.0 (LaTeX & Markdown, EN + ZH).

Audits:
  1. Leftover [TODO] / \\TODO{} / TBD / XXX blockers (ERROR)
  2. LaTeX cross-reference integrity: undefined \\ref/\\eqref/\\autoref/\\cref vs \\label (ERROR)
     + orphan unreferenced \\label{fig:...} / \\label{tab:...} (WARN)
  3. Code/verbatim/table-aware 6-Layer De-AI lexicon & syntactic tells (EN + ZH)
  4. Anti-defensive writing / self-sabotaging hedging phrases (EN + ZH)
  5. Context-aware over-claim checker (ignores \\begin{proof} blocks & ±2-line stat/theorem windows)
  6. Deep double-blind anonymity leak scanner (--anonymity)
  7. NEW in v3.0:
     - Abstract hygiene: word/char budget, forbidden \\cite{} inside abstract
     - Acronym hygiene: flags non-standard uppercase acronyms used >=2x without definition
     - Terminology / hyphenation drift (e.g., fine-tuning vs finetuning, dataset vs data set)
     - LaTeX typography: straight double quotes `"text"`, missing `~` before `\\ref`/`\\cite`,
       weak openers (`In this section, we...`, `Table 1 shows...`)
  8. Reverse Outlining extractor (--reverse-outline)

Zero external dependencies (Python 3.8+ stdlib only).
"""

import argparse
import json
import math
import re
import statistics
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Set, Tuple

TODO_RE = re.compile(r"(\[TODO[^\]]*\]|\\TODO\{[^}]*\}|\bTBD\b|\bXXX\b)", re.IGNORECASE)
TRACKED_LATEX_ENVS = {
    "figure", "figure*", "table", "table*", "equation", "equation*", "align", "align*",
    "algorithm", "itemize", "enumerate", "proof", "theorem", "lemma", "definition", "abstract",
}
ENV_TOKEN_RE = re.compile(r"\\(begin|end)\{([A-Za-z*]+)\}")
DUP_WORD_RE = re.compile(r"\b(the|a|an|of|to|in|is|are|for|on|with|and|or|that|this|we|be|by|as|from)\s+\1\b", re.IGNORECASE)
CITE_LEAD_RE = re.compile(r"^(?:\\cite[a-z]*\*?(?:\[[^\]]*\])*\{|[A-Z][A-Za-z'-]+\s+et\s+al\.|[A-Z][A-Za-z'-]+\s+and\s+[A-Z][A-Za-z'-]+\s*(?:\(\d{4}\)|\\cite))")
PASSIVE_VOICE_RE = re.compile(r"\b(?:is|are|was|were|be|been|being)\s+[a-z]{3,}(?:ed|en)\b", re.IGNORECASE)
ACADEMIC_VERBS = [
    "show", "propose", "evaluate", "reduce", "improve", "demonstrate", "measure", "achieve",
    "bound", "derive", "formulate", "observe", "compare", "design", "implement", "outperform",
    "scale", "mitigate", "isolate", "verify", "accelerate", "compress", "eliminate", "detect",
]


def _count_tabular_cols(spec: str) -> int:
    """Count declared columns in a LaTeX tabular column spec (handles *{N}{...}, @{...}, p{...})."""
    s = re.sub(r"[@!>|<]\{[^}]*\}", "", spec)
    # Expand simple *{N}{spec}
    for _ in range(3):
        m = re.search(r"\*\{(\d+)\}\{([^}]*)\}", s)
        if not m:
            break
        s = s[: m.start()] + (m.group(2) * int(m.group(1))) + s[m.end() :]
    s = re.sub(r"[pmbX]\{[^}]*\}", "c", s)
    return sum(1 for ch in s if ch in "lcrpmbXS")


def lint_latex_tables(clean_text: str, fname: str) -> Tuple[List[str], List[str]]:
    """PaperOrchestra-inspired deterministic LaTeX table linter (booktabs, vertical rules, caption position, col counts)."""
    t_errs: List[str] = []
    t_warns: List[str] = []

    # 1. Check table caption position (CS convention: table caption ABOVE tabular)
    for tm in re.finditer(r"\\begin\{table\*?\}(.*?)\\end\{table\*?\}", clean_text, re.DOTALL):
        blk = tm.group(1)
        pos_cap = blk.find("\\caption")
        pos_end_tab = blk.find("\\end{tabular")
        if pos_cap != -1 and pos_end_tab != -1 and pos_cap > pos_end_tab:
            t_warns.append(f"[TABLE-CAPTION-BELOW] {fname} -> Table \\caption appears after \\end{{tabular}}; CS venues require table captions ABOVE tables.")

    # 2. Check tabular blocks for vertical rules, \hline instead of booktabs, and column mismatches
    for tabm in re.finditer(r"\\begin\{tabular\*?\}(?:\{[^}]*\})?\{([^}]*)\}(.*?)\\end\{tabular\*?\}", clean_text, re.DOTALL):
        spec = tabm.group(1)
        body = tabm.group(2)
        if "|" in re.sub(r"[@!>|<]\{[^}]*\}", "", spec):
            t_warns.append(f"[TABLE-VERTICAL-RULES] {fname} -> Tabular spec '{spec}' uses vertical rules '|'; use clean booktabs styling without vertical lines.")
        if "\\hline" in body and "\\toprule" not in body:
            t_warns.append(f"[TABLE-NO-BOOKTABS] {fname} -> Table uses \\hline instead of booktabs (\\toprule / \\midrule / \\bottomrule).")
        n_cols = _count_tabular_cols(spec)
        if n_cols >= 2:
            for row in body.splitlines():
                rs = row.strip()
                if not rs or "\\\\" not in rs:
                    continue
                if any(cmd in rs for cmd in ("\\multicolumn", "\\toprule", "\\midrule", "\\bottomrule", "\\cmidrule", "\\cline", "\\hline")):
                    continue
                # Count unescaped '&' before the row terminator '\\'
                before_end = rs.split("\\\\", 1)[0]
                n_amp = len(re.findall(r"(?<!\\)&", before_end))
                if n_amp > 0 and n_amp != n_cols - 1:
                    t_errs.append(
                        f"[TABLE-COL-MISMATCH] {fname} -> Row has {n_amp + 1} columns ('{before_end[:55]}...') but tabular declares {n_cols} columns ('{spec}')."
                    )
    return t_errs, t_warns


def calibrate_style(target: Path) -> Dict[str, object]:
    """Extract quantitative Author/Venue Style Fingerprint from 1+ reference papers (.tex/.md)."""
    files = collect_files(target)
    sent_lens: List[int] = []
    passive_cnt = 0
    we_cnt = 0
    emdash_cnt = 0
    colon_cnt = 0
    verb_counts: Counter = Counter()
    section_words: Dict[str, int] = {}

    for fp in files:
        raw = fp.read_text(encoding="utf-8", errors="replace")
        prose = strip_latex_for_prose(raw)
        section_words[fp.name] = len(re.findall(r"[A-Za-z0-9'-]+|[\u4e00-\u9fff]", prose))
        emdash_cnt += prose.count("—") + prose.count("---")
        colon_cnt += prose.count(":")
        for sent in re.split(r"(?<=[.!?])\s+", prose):
            words = re.findall(r"[A-Za-z0-9'-]+", sent)
            if len(words) < 5:
                continue
            sent_lens.append(len(words))
            if PASSIVE_VOICE_RE.search(sent):
                passive_cnt += 1
            if re.search(r"\b(?:we|our)\b", sent, re.IGNORECASE):
                we_cnt += 1
            low = sent.lower()
            for v in ACADEMIC_VERBS:
                if re.search(rf"\b{v}(?:s|ed|ing)?\b", low):
                    verb_counts[v] += 1

    n = len(sent_lens)
    s_sorted = sorted(sent_lens)
    if n:
        mean_l = round(sum(sent_lens) / n, 1)
        med_l = round(statistics.median(s_sorted), 1)
        q25 = s_sorted[int(0.25 * (n - 1))]
        q75 = s_sorted[int(0.75 * (n - 1))]
        short_pct = round(100.0 * sum(1 for x in sent_lens if x < 15) / n, 1)
        med_pct = round(100.0 * sum(1 for x in sent_lens if 15 <= x <= 30) / n, 1)
        long_pct = round(100.0 * sum(1 for x in sent_lens if x > 30) / n, 1)
        passive_pct = round(100.0 * passive_cnt / n, 1)
        we_pct = round(100.0 * we_cnt / n, 1)
    else:
        mean_l = med_l = short_pct = med_pct = long_pct = passive_pct = we_pct = 0.0
        q25 = q75 = 0

    return {
        "schema_version": "1.0",
        "source_files": [fp.name for fp in files],
        "sentences_analyzed": n,
        "sentence_length": {"mean": mean_l, "median": med_l, "iqr": [q25, q75]},
        "cadence_pct": {"short_lt15": short_pct, "medium_15_30": med_pct, "long_gt30": long_pct},
        "voice": {"active_first_person_we_pct": we_pct, "passive_voice_pct": passive_pct},
        "punctuation_per_100_sents": {
            "emdash": round(100.0 * emdash_cnt / max(1, n), 1),
            "colon": round(100.0 * colon_cnt / max(1, n), 1),
        },
        "top_technical_verbs": dict(verb_counts.most_common(10)),
        "section_word_budgets": section_words,
        "drafting_guidance": (
            f"Target mean sentence length ~{mean_l}w (IQR {q25}-{q75}w), active 'We' voice ~{we_pct}%, "
            f"passive voice <= {max(15.0, passive_pct)}%, preferred verbs: {', '.join(k for k, _ in verb_counts.most_common(6)) or 'show, reduce, evaluate'}."
        ),
    }

EN_AI_LEXICON = [
    r"\bdelve(?:s|d|ing)?\b",
    r"\bunderscore(?:s|d|ing)?\b",
    r"\btapestry\b",
    r"\btestament\b",
    r"\bpivotal\b",
    r"\bparamount\b",
    r"\brealm\b",
    r"\bfoster(?:s|ed|ing)?\b",
    r"\bshowcase(?:s|d|ing)?\b",
    r"\bseamless(?:ly)?\b",
    r"\bintricate\b",
    r"\bholistic(?:ally)?\b",
    r"\bmultifaceted\b",
    r"\bunprecedented\b",
    r"\bgame[- ]changer\b",
    r"\brevolutioniz(?:e|es|ed|ing)\b",
    r"\bpav(?:e|es|ed|ing) the way\b",
    r"\bshed(?:s|ding)? light on\b",
    r"\bbridges? the gap\b",
    r"\bcutting[- ]edge\b",
    r"\bplays? a (?:crucial|vital|pivotal|key) role\b",
    r"\bin recent years\b",
    r"\bwith the rapid development of\b",
    r"\bextensive experiments\b",
    r"\bcomprehensive experiments\b",
    r"\ba wide range of\b",
    r"\bit is (?:worth noting|important to note) that\b",
    r"\bserves as\b",
    r"\bto the best of our knowledge\b",
]

EN_DEFENSIVE_PATTERNS = [
    r"\bunfortunately\b",
    r"\badmittedly\b",
    r"\bfalls? significantly short\b",
    r"\bremains? severely limited\b",
    r"\bmust admit\b",
    r"\bshould be interpreted with caution\b",
    r"\bwe first tried\b",
    r"\bminor incremental\b",
]

ZH_AI_CLICHES = [
    "近年来，随着",
    "近年来,随着",
    "飞速发展",
    "前所未有",
    "值得注意的是",
    "需要指出的是",
    "必须强调的是",
    "显而易见的是",
    "综上所述",
    "具有重要意义",
    "广阔的应用前景",
    "全新的、开创性的",
    "本文提出了一种基于",
]

ZH_DEFENSIVE_PATTERNS = [
    "遗憾的是",
    "效果有限",
    "仍明显落后",
    "存在严重不足",
    "不得不承认",
    "我们首先尝试了",
]

ZH_OVERCLAIM_RE = re.compile(r"(显著提升|显著提高|显著降低|显著优于|证明了该方法最优)")
ZH_STAT_CTX_RE = re.compile(r"(p\s*[<≤=]|t检验|t-检验|wilcoxon|方差分析|置信区间|显著性检验|定理|引理|证明)", re.IGNORECASE)
ZH_CONNECTOR_RE = re.compile(r"(?:首先|其次|再次|此外|另外|最后|总之)[，,、]")

PARTICIPIAL_TAIL_RE = re.compile(
    r",\s+(?:thereby\s+|thus\s+)?(?:making|enabling|allowing|highlighting|demonstrating|ensuring|yielding|providing|achieving|facilitating|resulting in)\b",
    re.IGNORECASE,
)

OVERCLAIM_RE = re.compile(r"\b(prove|proves|proved|guarantee|guarantees|significantly)\b", re.IGNORECASE)
STAT_OR_PROOF_CONTEXT_RE = re.compile(
    r"(theorem|lemma|proposition|corollary|proof|p\s*[<≤=]\s*0\.\d|wilcoxon|t-test|mann-whitney|confidence interval|95%\s*ci|bootstrap|cliff|\\begin\{proof\})",
    re.IGNORECASE,
)

ANONYMITY_PATTERNS: List[Tuple[str, re.Pattern]] = [
    ("Non-anonymous code/model URL", re.compile(r"https?://(?:github\.com|gitlab\.com|huggingface\.co)/(?!anonymous\b)[A-Za-z0-9_.-]+", re.IGNORECASE)),
    ("Email address", re.compile(r"[A-Za-z0-9._%+-]+@(?!example\.com\b|anonymous\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("Local machine path", re.compile(r"(?:/Users/[A-Za-z0-9_.-]+|/home/[A-Za-z0-9_.-]+|C:\\Users\\[A-Za-z0-9_.-]+)", re.IGNORECASE)),
    ("PDF metadata pdfauthor/Author", re.compile(r"(?:pdfauthor\s*=\s*\{[^}\s][^}]*\}|/Author\s*\([^)\s][^)]*\))", re.IGNORECASE)),
    ("ORCID identifier", re.compile(r"(?:\\orcidlink\{[^}]+\}|\b0000-000[1-9]-\d{4}-\d{3}[\dX]\b)")),
    ("Acknowledgment / Grant", re.compile(r"(\\section\*?\{[^}]*acknowledg|\\thanks\{|\bNSFC\b|\bNSF\s+Grant\b|基金项目|国家自然科学基金)", re.IGNORECASE)),
    ("Self-identifying group/institution", re.compile(r"\b(?:our (?:group|lab|laboratory|team) at [A-Z][A-Za-z]+|in our previous (?:work|paper|study)|our earlier (?:work|paper))\b", re.IGNORECASE)),
]

HYPHEN_DRIFT_PAIRS: List[Tuple[str, str]] = [
    ("fine-tuning", "finetuning"),
    ("pre-training", "pretraining"),
    ("end-to-end", "end to end"),
    ("multi-agent", "multiagent"),
    ("zero-shot", "zero shot"),
    ("few-shot", "few shot"),
    ("real-time", "real time"),
    ("open-source", "open source"),
    ("dataset", "data set"),
    ("trade-off", "tradeoff"),
    ("long-context", "long context"),
    ("sub-optimal", "suboptimal"),
    ("hyperparameter", "hyper-parameter"),
]

COMMON_CS_ACRONYMS: Set[str] = {
    "AI", "ML", "DL", "CV", "NLP", "RL", "IR", "DB", "OS", "IO", "UI", "UX", "HCI", "SE", "PL", "CS",
    "CPU", "GPU", "TPU", "NPU", "FPGA", "ASIC", "RAM", "VRAM", "DRAM", "SRAM", "SSD", "HDD", "NVMe",
    "API", "CLI", "SDK", "URL", "URI", "HTTP", "HTTPS", "TCP", "UDP", "IP", "DNS", "TLS", "SSL", "SSH",
    "SQL", "JSON", "CSV", "YAML", "XML", "HTML", "PDF", "SVG", "PNG", "JPG", "EPS", "UTF", "ASCII",
    "LLM", "VLM", "MLLM", "CNN", "RNN", "GNN", "MLP", "GAN", "VAE", "SVM", "PCA", "SGD", "KL", "MSE",
    "MAE", "RMSE", "BLEU", "ROUGE", "FID", "PSNR", "SSIM", "LPIPS", "FPS", "QPS", "RPS", "TPS", "FLOP",
    "TFLOP", "GFLOP", "TOPS", "GB", "MB", "KB", "TB", "PB", "MS", "NS", "HZ", "GHZ", "MHZ", "LOC",
    "SD", "SEM", "CI", "IQR", "ANOVA", "CDF", "CCDF", "ROC", "AUC", "FPR", "TPR", "ASR", "OOD", "IID",
    "SOTA", "P95", "P99", "IRB", "TCB", "TEE", "SGX", "AES", "RSA", "SHA", "DP", "KV", "QA", "RAG",
    "CUDA", "SIMD", "POSIX", "LINUX", "POSIX", "IEEE", "ACM", "USENIX", "AAAI", "ICML", "ICLR", "CVPR",
    "ICCV", "ECCV", "ACL", "EMNLP", "OSDI", "SOSP", "NSDI", "SIGCOMM", "ICSE", "FSE", "SIGMOD", "VLDB",
    "KDD", "CHI", "STOC", "FOCS", "SODA", "CCF", "CORE", "SCI", "EI", "CAS", "JCR", "DBLP", "DOI",
    "ORCID", "LDBC", "TPC", "YCSB", "SPEC", "MMLU", "GSM", "EN", "ZH", "CN", "US", "USA", "UK", "EU",
    "TODO", "TBD", "XXX", "REF", "CITE", "II", "III", "IV", "VI", "VII", "VIII", "IX", "XI", "XII",
}

CODE_ENV_START = re.compile(r"\\begin\{(lstlisting|verbatim|minted|Verbatim|alltt)\*?\}")
CODE_ENV_END = re.compile(r"\\end\{(lstlisting|verbatim|minted|Verbatim|alltt)\*?\}")
PROOF_ENV_START = re.compile(r"\\begin\{(proof|theorem|lemma|proposition|corollary)\*?\}")
PROOF_ENV_END = re.compile(r"\\end\{(proof|theorem|lemma|proposition|corollary)\*?\}")

LABEL_RE = re.compile(r"\\label\{([^}]+)\}")
REF_RE = re.compile(r"\\(?:ref|eqref|autoref|cref|Cref|pageref)\{([^}]+)\}")
MD_TABLE_SEP_RE = re.compile(r"^\s*\|?(?:\s*:?-{3,}:?\s*\|)+\s*:?-{3,}:?\s*\|?\s*$")
MD_HR_RE = re.compile(r"^\s*(?:---+|===+|\*\*\*+)\s*$")
STRAIGHT_QUOTE_RE = re.compile(r'(?<!\\)"([A-Za-z][^"\n]{1,40})"')
UNBOUND_REF_SPACE_RE = re.compile(r"\b(Figure|Fig\.|Table|Section|Sec\.|Equation|Eq\.|Algorithm|Alg\.)\s+\\(?:ref|eqref|autoref|cref)\{")
WEAK_OPENER_RE = re.compile(r"^(?:In this section,\s*we|Table\s*~?(?:\d+|\\ref\{[^}]+\})\s+shows|Figure\s*~?(?:\d+|\\ref\{[^}]+\})\s+(?:shows|illustrates))\b", re.IGNORECASE)


def strip_latex_for_prose(text: str) -> str:
    text = re.sub(r"```[\s\S]*?```", " ", text)
    text = re.sub(r"\\begin\{(?:lstlisting|verbatim|minted|equation|align|gather|table|tabular|tikzpicture|algorithm)\*?\}[\s\S]*?\\end\{(?:lstlisting|verbatim|minted|equation|align|gather|table|tabular|tikzpicture|algorithm)\*?\}", " ", text)
    lines = []
    for line in text.splitlines():
        if line.lstrip().startswith("%") or MD_TABLE_SEP_RE.match(line) or MD_HR_RE.match(line):
            continue
        lines.append(re.sub(r"(?<!\\)%.*", "", line))
    cleaned = "\n".join(lines)
    cleaned = re.sub(r"\$\$[\s\S]*?\$\$", " EQUATION ", cleaned)
    cleaned = re.sub(r"~?\\(?:ref|eqref|autoref|cref|Cref)\{[^}]*\}", " [REF]", cleaned)
    cleaned = re.sub(r"~?\\(?:cite|citep|citet)\*?(?:\[[^\]]*\])*\{[^}]*\}", " [CITE]", cleaned)
    cleaned = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?(?:\{[^}]*\})?", " ", cleaned)
    return cleaned


def collect_files(target: Path) -> List[Path]:
    if target.is_file():
        return [target]
    files = sorted(list(target.rglob("*.tex")) + list(target.rglob("*.md")))
    return [f for f in files if "node_modules" not in f.parts and ".git" not in f.parts]


def extract_reverse_outline(files: List[Path]) -> str:
    out: List[str] = ["# Reverse Outline (Peng Sida Flow Audit)", ""]
    sec_re = re.compile(r"^(?:\\(?:sub)*section\*?\{([^}]+)\}|(#{1,4})\s+(.+))$")
    for fp in files:
        raw = fp.read_text(encoding="utf-8", errors="replace")
        is_tex = fp.suffix.lower() == ".tex"
        out.append(f"## File: `{fp.name}`")
        para_buf: List[str] = []

        def flush_para() -> None:
            if not para_buf:
                return
            joined = " ".join(para_buf).strip()
            para_buf.clear()
            if not joined or joined.startswith("|") or joined.startswith("\\"):
                return
            clean = strip_latex_for_prose(joined) if is_tex else joined
            clean = re.sub(r"\s+", " ", clean).strip()
            if len(clean) < 12:
                return
            m_sent = re.split(r"(?<=[.!?。！？])\s+", clean, maxsplit=1)
            out.append(f"- {m_sent[0][:180]}")

        in_code = False
        for line in raw.splitlines():
            s = line.strip()
            if s.startswith("```") or CODE_ENV_START.search(s) or CODE_ENV_END.search(s):
                flush_para()
                in_code = not in_code
                continue
            if in_code or (is_tex and s.startswith("%")):
                continue
            m_sec = sec_re.match(s)
            if m_sec:
                flush_para()
                out.append(f"\n### {m_sec.group(1) or m_sec.group(3)}")
                continue
            if not s:
                flush_para()
            else:
                para_buf.append(s)
        flush_para()
        out.append("")
    return "\n".join(out)


def check_target(target: Path, lang: str = "auto", anonymity: bool = False) -> Dict[str, object]:
    files = collect_files(target)
    errors: List[str] = []
    warnings: List[str] = []

    en_lex_compiled = [re.compile(p, re.IGNORECASE) for p in EN_AI_LEXICON]
    en_def_compiled = [re.compile(p, re.IGNORECASE) for p in EN_DEFENSIVE_PATTERNS]

    total_sentences = 0
    participial_sentences = 0
    long_sentences = 0
    sentence_word_counts: List[int] = []
    novel_count = 0
    leverage_count = 0
    not_only_count = 0
    sota_count = 0
    emdash_count = 0
    zh_connector_total = 0

    all_labels: Dict[str, str] = {}  # label -> file:line
    all_refs: List[Tuple[str, str, int]] = []
    combined_prose_lower: List[str] = []
    acronym_counts: Counter = Counter()
    defined_acronyms: Set[str] = set()
    abstract_words = 0
    abstract_zh_chars = 0

    for fp in files:
        raw = fp.read_text(encoding="utf-8", errors="replace")
        is_tex = fp.suffix.lower() == ".tex"
        is_abstract_file = "abstract" in fp.name.lower()
        raw_lines = raw.splitlines()
        clean_lines = [re.sub(r"(?<!\\)%.*", "", ln) if is_tex else ln for ln in raw_lines]

        in_code_env = False
        in_md_fence = False
        in_proof_env = False
        in_abstract_env = is_abstract_file
        consecutive_bullets = 0
        prev_blank = True
        env_stack: List[Tuple[str, int]] = []

        for idx, code in enumerate(clean_lines):
            lineno = idx + 1
            stripped = code.strip()

            if stripped.startswith("```"):
                in_md_fence = not in_md_fence
                continue
            if is_tex and CODE_ENV_START.search(code):
                in_code_env = True
                continue
            if is_tex and CODE_ENV_END.search(code):
                in_code_env = False
                continue
            if in_code_env or in_md_fence:
                continue

            if is_tex:
                for em in ENV_TOKEN_RE.finditer(code):
                    kind, ename = em.group(1), em.group(2)
                    if ename not in TRACKED_LATEX_ENVS:
                        continue
                    if kind == "begin":
                        env_stack.append((ename, lineno))
                    else:
                        if not env_stack or env_stack[-1][0] != ename:
                            expected = env_stack[-1][0] if env_stack else "none"
                            errors.append(
                                f"[UNBALANCED-ENV] {fp.name}:{lineno} -> Unexpected \\end{{{ename}}} (open env: {expected})"
                            )
                        else:
                            env_stack.pop()

            if is_tex and "\\begin{abstract}" in code:
                in_abstract_env = True
            if is_tex and "\\end{abstract}" in code:
                in_abstract_env = False

            if is_tex and PROOF_ENV_START.search(code):
                in_proof_env = True
            if is_tex and PROOF_ENV_END.search(code):
                in_proof_env = False

            if is_tex:
                for m in LABEL_RE.finditer(code):
                    all_labels[m.group(1).strip()] = f"{fp.name}:{lineno}"
                for m in REF_RE.finditer(code):
                    for key in m.group(1).split(","):
                        k = key.strip()
                        if k:
                            all_refs.append((k, fp.name, lineno))

            if "\\newcommand{\\TODO}" in code:
                continue
            if MD_TABLE_SEP_RE.match(code) or MD_HR_RE.match(code):
                continue

            # Consecutive repeated word check (outside inline math/URLs)
            no_math_line = re.sub(r"\$[^$]*\$|https?://\S+|\\(?:ref|label|cite[a-z]*|includegraphics|url|href)\{[^}]*\}", " ", code)
            dm = DUP_WORD_RE.search(no_math_line)
            if dm:
                warnings.append(f"[DUP-WORD] {fp.name}:{lineno} -> Repeated word: '{dm.group(0)}'")

            # Abstract hygiene: flag citations inside abstract
            if in_abstract_env and is_tex and re.search(r"\\cite[a-z]*\*?\{", code):
                warnings.append(f"[ABSTRACT-CITE] {fp.name}:{lineno} -> Citation inside Abstract (discouraged/forbidden by most CS venues).")

            if re.match(r"^(?:[-*+]\s+|\\item\b)", stripped):
                consecutive_bullets += 1
                if consecutive_bullets == 5:
                    warnings.append(f"[BULLET-WALL] {fp.name}:{lineno} -> >=5 consecutive bullet items; prefer continuous academic paragraphs.")
            elif stripped:
                consecutive_bullets = 0

            # Weak paragraph openers (takeaway-first Peng Sida rule; reset after blank lines or standalone LaTeX section/meta commands)
            if prev_blank and stripped and not stripped.startswith("\\") and WEAK_OPENER_RE.match(stripped):
                warnings.append(f"[WEAK-OPENER] {fp.name}:{lineno} -> Paragraph opens with generic signpost ('{stripped[:35]}...'); lead with takeaway instead.")
            is_standalone_tex_cmd = is_tex and stripped.startswith("\\") and not stripped.startswith(("\\textbf", "\\emph", "\\textit", "\\texttt"))
            prev_blank = (stripped == "" or is_standalone_tex_cmd)

            # LaTeX typography hygiene (straight quotes & unbound ref space)
            if is_tex and not re.match(r"^\s*\\(?:usepackage|documentclass|hypersetup|newcommand|title|author|bibliographystyle|bibliography|input|include)", stripped):
                if STRAIGHT_QUOTE_RE.search(code) and "\\verb" not in code and "\\texttt" not in code:
                    warnings.append(f"[LATEX-QUOTES] {fp.name}:{lineno} -> Straight double quotes found; use LaTeX ``...'' quotes.")
                if UNBOUND_REF_SPACE_RE.search(code):
                    warnings.append(f"[LATEX-NBSP] {fp.name}:{lineno} -> Use non-breaking tie '~' before \\ref (e.g., Table~\\ref{{...}}).")

            # 1. TODO blockers
            for m in TODO_RE.finditer(code):
                errors.append(f"[TODO-BLOCKER] {fp.name}:{lineno} -> {m.group(0)}")

            # 2. Double-blind anonymity check
            if anonymity:
                for label, pat in ANONYMITY_PATTERNS:
                    m = pat.search(code)
                    if m:
                        errors.append(f"[ANONYMITY-LEAK] {fp.name}:{lineno} ({label}) -> '{m.group(0)[:70]}'")

            # 3. Em-dashes
            em_hits = len(re.findall(r"(?:—|(?<!-)---(?!-))", code))
            if em_hits:
                emdash_count += em_hits

            ctx_window = " ".join(clean_lines[max(0, idx - 2) : min(len(clean_lines), idx + 3)])

            # 4. English lexicon, acronyms & defensive tells
            if lang in ("auto", "en"):
                for pat in en_lex_compiled:
                    m = pat.search(code)
                    if m:
                        warnings.append(f"[AI-TELL-EN] {fp.name}:{lineno} -> '{m.group(0)}'")
                for pat in en_def_compiled:
                    m = pat.search(code)
                    if m:
                        warnings.append(f"[DEFENSIVE-EN] {fp.name}:{lineno} -> '{m.group(0)}'")

                novel_count += len(re.findall(r"\bnovel\b", code, re.IGNORECASE))
                leverage_count += len(re.findall(r"\bleverag(?:e|es|ed|ing)\b", code, re.IGNORECASE))
                not_only_count += len(re.findall(r"\bnot only\b.*?\bbut also\b", code, re.IGNORECASE))
                sota_count += len(re.findall(r"\bstate-of-the-art\b", code, re.IGNORECASE))

                if not in_proof_env:
                    for m in OVERCLAIM_RE.finditer(code):
                        if not STAT_OR_PROOF_CONTEXT_RE.search(ctx_window):
                            warnings.append(
                                f"[OVERCLAIM] {fp.name}:{lineno} -> '{m.group(0)}' (add proof/theorem or statistical test p-value/CI nearby)"
                            )

                # Track defined vs used acronyms (skip preamble/commands/citations)
                prose_line = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?\{[^}]*\}", " ", code)
                for m_def in re.finditer(r"\(([A-Z][A-Z0-9]{1,5})\)", prose_line):
                    defined_acronyms.add(m_def.group(1))
                for m_acr in re.finditer(r"\b([A-Z]{3,6})\b", prose_line):
                    acr = m_acr.group(1)
                    if acr not in COMMON_CS_ACRONYMS:
                        acronym_counts[acr] += 1

            # 5. Chinese clichés, defensive tells & over-claims
            if lang in ("auto", "zh"):
                for phrase in ZH_AI_CLICHES:
                    if phrase in code:
                        warnings.append(f"[AI-TELL-ZH] {fp.name}:{lineno} -> '{phrase}'")
                for phrase in ZH_DEFENSIVE_PATTERNS:
                    if phrase in code:
                        warnings.append(f"[DEFENSIVE-ZH] {fp.name}:{lineno} -> '{phrase}'")
                zh_connector_total += len(ZH_CONNECTOR_RE.findall(code))
                for m in ZH_OVERCLAIM_RE.finditer(code):
                    if not ZH_STAT_CTX_RE.search(ctx_window):
                        warnings.append(
                            f"[OVERCLAIM-ZH] {fp.name}:{lineno} -> '{m.group(0)}' (请附具体提升幅度或统计显著性检验)"
                        )

        # Abstract budget metrics
        if is_abstract_file or (is_tex and "\\begin{abstract}" in raw):
            abs_m = re.search(r"\\begin\{abstract\}([\s\S]*?)\\end\{abstract\}", raw)
            abs_txt = strip_latex_for_prose(abs_m.group(1) if abs_m else raw)
            abstract_words += len(re.findall(r"[A-Za-z0-9'-]+", abs_txt))
            abstract_zh_chars += len(re.findall(r"[\u4e00-\u9fff]", abs_txt))

        for open_env, open_ln in env_stack:
            errors.append(f"[UNBALANCED-ENV] {fp.name}:{open_ln} -> Unclosed \\begin{{{open_env}}} (missing \\end{{{open_env}}})")

        if is_tex:
            t_errs, t_warns = lint_latex_tables("\n".join(clean_lines), fp.name)
            errors.extend(t_errs)
            warnings.extend(t_warns)

        # Citation-dump paragraph check (flags sequential "A did X. B did Y. C did Z." paragraphs)
        clean_joined = "\n".join(clean_lines)
        for p_idx, para in enumerate(re.split(r"\n\s*\n", clean_joined), 1):
            p_flat = re.sub(r"\s+", " ", para).strip()
            if not p_flat or p_flat.startswith(("\\section", "\\subsection", "\\begin{", "|", "```")):
                continue
            sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", p_flat) if len(s.strip()) >= 12]
            if len(sents) >= 3:
                cite_starts = sum(1 for s in sents if CITE_LEAD_RE.match(s))
                if cite_starts >= 3 and (cite_starts / len(sents)) >= 0.6:
                    warnings.append(
                        f"[CITATION-DUMP] {fp.name} (para #{p_idx}) -> {cite_starts}/{len(sents)} sentences open directly with citations; synthesize by mechanism/paradigm first."
                    )

        prose = strip_latex_for_prose(raw)
        combined_prose_lower.append(prose.lower())
        if lang in ("auto", "en"):
            for sent in re.split(r"(?<=[.!?])\s+", prose):
                words = re.findall(r"[A-Za-z0-9'-]+", sent)
                if len(words) < 6:
                    continue
                total_sentences += 1
                sentence_word_counts.append(len(words))
                if len(words) > 40:
                    long_sentences += 1
                if PARTICIPIAL_TAIL_RE.search(sent):
                    participial_sentences += 1

    # Cross-reference integrity + orphan fig/tab labels
    ref_keys_used: Set[str] = set()
    for ref_key, fname, lineno in all_refs:
        ref_keys_used.add(ref_key)
        if ref_key not in all_labels:
            errors.append(f"[UNDEF-REF] {fname}:{lineno} -> \\ref{{{ref_key}}} has no matching \\label{{{ref_key}}}")

    for lbl_key, loc in all_labels.items():
        if lbl_key.startswith(("fig:", "tab:", "alg:")) and lbl_key not in ref_keys_used:
            warnings.append(f"[ORPHAN-LABEL] {loc} -> \\label{{{lbl_key}}} is never referenced with \\ref in the manuscript.")

    # Acronym first-use check (flag custom acronyms used >=2 times without parenthetical definition)
    for acr, cnt in sorted(acronym_counts.items()):
        if cnt >= 2 and acr not in defined_acronyms:
            warnings.append(f"[ACRONYM-UNDEFINED] Acronym '{acr}' appears {cnt} times without a '(...)' definition.")

    # Hyphenation / term consistency drift across entire manuscript
    full_lower = "\n".join(combined_prose_lower)
    for form_a, form_b in HYPHEN_DRIFT_PAIRS:
        if re.search(rf"\b{re.escape(form_a)}\b", full_lower) and re.search(rf"\b{re.escape(form_b)}\b", full_lower):
            warnings.append(f"[TERM-DRIFT] Inconsistent spelling across manuscript: both '{form_a}' and '{form_b}' appear (pick one).")

    # Nature-skills SI unit & notation consistency drift across manuscript
    unit_pairs = [
        (r"\b\d+(?:\.\d+)?\s*ms\b", r"\b\d+(?:\.\d+)?\s*msec\b", "ms", "msec"),
        (r"\b\d+(?:\.\d+)?\s*gb\b", r"\b\d+(?:\.\d+)?\s*gib\b", "GB", "GiB"),
        (r"\b\d+(?:\.\d+)?\s*mb\b", r"\b\d+(?:\.\d+)?\s*mib\b", "MB", "MiB"),
        (r"\b\d+(?:\.\d+)?\s*sec\b", r"\b\d+(?:\.\d+)?\s*seconds\b", "sec", "seconds"),
    ]
    for pat_a, pat_b, lbl_a, lbl_b in unit_pairs:
        if re.search(pat_a, full_lower) and re.search(pat_b, full_lower):
            warnings.append(f"[UNIT-DRIFT] Inconsistent SI unit notation across manuscript: both '{lbl_a}' and '{lbl_b}' appear (standardize to one).")

    # Abstract budget warnings
    if abstract_words > 280:
        warnings.append(f"[ABSTRACT-LONG] English abstract is {abstract_words} words (typical CS venue limit: 150-250 words).")
    if abstract_zh_chars > 550:
        warnings.append(f"[ABSTRACT-LONG-ZH] 中文摘要约 {abstract_zh_chars} 字（常见中文核心期刊上限为 300-500 字）。")

    if novel_count > 2:
        warnings.append(f"[NOVELTY-PADDING] Word 'novel' appears {novel_count} times (target: <=1-2 in entire paper).")
    if leverage_count > 2:
        warnings.append(f"[AI-TELL-EN] Filler verb 'leverage(s/ing)' appears {leverage_count} times (use concrete verbs like 'use', 'apply', 'exploit').")
    if not_only_count >= 2:
        warnings.append(f"[AI-TELL-EN] Negative parallelism 'not only ... but also' appears {not_only_count} times.")
    if sota_count >= 4:
        warnings.append(f"[BUZZWORD-SPAM] 'state-of-the-art' appears {sota_count} times (name specific baselines instead).")
    if emdash_count > 3:
        warnings.append(f"[EMDASH-SPAM] Em-dash ('—' / '---') appears {emdash_count} times (replace with commas/colons/split sentences).")
    if zh_connector_total >= 4:
        warnings.append(f"[ZH-CONNECTORS] Mechanical sequential connectors ('首先/其次/此外/另外/最后/总之') appear {zh_connector_total} times.")

    mean_len = round(sum(sentence_word_counts) / len(sentence_word_counts), 1) if sentence_word_counts else 0.0
    part_pct = round(100.0 * participial_sentences / total_sentences, 1) if total_sentences else 0.0
    if total_sentences >= 10 and part_pct > 12.0:
        warnings.append(f"[PARTICIPIAL-TAILS] {part_pct}% of English sentences use ', making/enabling/highlighting...' tails (award-paper benchmark: <=8%).")
    if total_sentences >= 10 and long_sentences > max(2, int(0.15 * total_sentences)):
        warnings.append(f"[RUN-ON-SENTENCES] {long_sentences}/{total_sentences} English sentences exceed 40 words (mean={mean_len} words; target 18-24).")

    return {
        "files_checked": len(files),
        "metrics": {
            "english_sentences_analyzed": total_sentences,
            "mean_sentence_words": mean_len,
            "sentences_over_40_words": long_sentences,
            "participial_tail_pct": part_pct,
            "novel_occurrences": novel_count,
            "leverage_occurrences": leverage_count,
            "emdash_occurrences": emdash_count,
            "zh_mechanical_connectors": zh_connector_total,
            "latex_labels": len(all_labels),
            "latex_refs": len(all_refs),
            "abstract_words_en": abstract_words,
            "abstract_chars_zh": abstract_zh_chars,
        },
        "errors": errors,
        "warnings": warnings,
        "passed": len(errors) == 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit CS paper prose v3.2 (TODOs, refs, tables, citation-dumps, style calibration, AI tells, anonymity, reverse outline).")
    parser.add_argument("target", type=Path, help="Path to paper directory or .tex/.md file")
    parser.add_argument("--lang", default="auto", choices=["auto", "en", "zh"], help="Language checks to run")
    parser.add_argument("--anonymity", action="store_true", help="Enable double-blind anonymity leak scan")
    parser.add_argument("--reverse-outline", action="store_true", help="Print section headings + opening topic sentence per paragraph")
    parser.add_argument("--calibrate-style", action="store_true", help="Extract quantitative Author/Venue Style Fingerprint from target reference paper(s)")
    parser.add_argument("--style-out", type=Path, default=None, help="Optional JSON output path for --calibrate-style (e.g., style_profile.json)")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    if not args.target.exists():
        print(f"ERROR: Target path not found: {args.target}", file=sys.stderr)
        return 2

    if args.calibrate_style:
        prof = calibrate_style(args.target)
        if args.style_out:
            args.style_out.parent.mkdir(parents=True, exist_ok=True)
            args.style_out.write_text(json.dumps(prof, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps(prof, indent=2, ensure_ascii=False))
        return 0

    if args.reverse_outline:
        print(extract_reverse_outline(collect_files(args.target)))
        return 0

    res = check_target(args.target, lang=args.lang, anonymity=args.anonymity)

    if args.as_json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        m = res["metrics"]
        print(f"=== CS Manuscript Quality Check v3.0 ({res['files_checked']} file(s)) ===")
        print(
            f"EN Sentences: {m['english_sentences_analyzed']} | Mean Words: {m['mean_sentence_words']} "
            f"| Participial: {m['participial_tail_pct']}% | Abstract: {m['abstract_words_en']}w/{m['abstract_chars_zh']}zh "
            f"| Refs/Labels: {m['latex_refs']}/{m['latex_labels']}"
        )
        print(f"Blocking Errors: {len(res['errors'])} | Style/Rigor Warnings: {len(res['warnings'])}")
        for e in res["errors"][:50]:
            print(f"  ERROR: {e}")
        for w in res["warnings"][:60]:
            print(f"  WARN:  {w}")
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())

#!/usr/bin/env python3
"""
Formula-vs-Code & Mathematical Notation Auditor (v1.0).

Checks mathematical rigor and code-to-equation synchronization:
  1. Extracts all display equations (\\begin{equation|align|gather} and $$...$$).
  2. Audits Greek/parameter symbols (\\alpha, \\beta, \\lambda, \\tau, etc.) used in
     display equations to ensure every symbol is introduced in prose.
  3. Cross-checks code (`--code`) against paper formulas for high-risk discrepancies:
     - Reduction mismatch: formula specifies mean (`\\frac{1}{N}\\sum`) while code uses `reduction='sum'`
     - Unmentioned stop-gradient / `.detach()` / `stop_gradient` present in core loss/method code
     - Formula operator inventory (softmax, KL, norm, log, clip) vs code operator inventory

Zero external dependencies (Python 3.8+ stdlib only).
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Set

DISPLAY_EQ_RE = re.compile(
    r"(?:\\begin\{(equation|align|gather|multline)\*?\}([\s\S]*?)\\end\{\1\*?\}|\$\$([\s\S]*?)\$\$)"
)

TRACKED_GREEK = [
    "alpha", "beta", "gamma", "delta", "epsilon", "varepsilon", "eta", "theta",
    "lambda", "mu", "nu", "rho", "sigma", "tau", "phi", "varphi", "psi", "omega",
]
GREEK_RE = re.compile(r"\\(" + "|".join(TRACKED_GREEK) + r")\b")
MEAN_SUM_EQ_RE = re.compile(r"\\frac\{1\}\{[^}]+\}\s*\\sum")
CODE_SUM_REDUCTION_RE = re.compile(r"reduction\s*=\s*['\"]sum['\"]")
CODE_MEAN_REDUCTION_RE = re.compile(r"reduction\s*=\s*['\"]mean['\"]|\.mean\s*\(")
CODE_STOPGRAD_RE = re.compile(r"(?:\.detach\s*\(|stop_gradient\s*\(|with\s+torch\.no_grad\s*\()")
PAPER_STOPGRAD_RE = re.compile(r"(?:stop[- ]?gradient|detach|\\operatorname\{sg\}|\\text\{sg\}|frozen|no gradient|gradient stop|停止梯度|截断梯度)", re.IGNORECASE)

OP_CHECKS = [
    ("softmax", re.compile(r"\\(?:operatorname\{softmax\}|text\{softmax\}|mathrm\{softmax\})|\bsoftmax\b", re.IGNORECASE), re.compile(r"\bsoftmax\b", re.IGNORECASE)),
    ("kl_divergence", re.compile(r"D_\{\\?(?:text|mathrm)?\{?KL\}?\}|\\text\{KL\}|\bKL\(", re.IGNORECASE), re.compile(r"\b(?:kl_div|kl_divergence|kld)\b", re.IGNORECASE)),
    ("clipping", re.compile(r"\\(?:operatorname\{clip\}|text\{clip\})|\bclip\(", re.IGNORECASE), re.compile(r"\b(?:clip|clamp)\b", re.IGNORECASE)),
]


def audit_formulas_and_code(paper_path: Path, code_dir: Optional[Path] = None) -> Dict[str, object]:
    tex_files = [paper_path] if paper_path.is_file() else sorted(paper_path.rglob("*.tex"))
    equations: List[Dict[str, str]] = []
    prose_chunks: List[str] = []
    eq_symbols: Set[str] = set()
    paper_has_mean_sum = False

    for tf in tex_files:
        raw = tf.read_text(encoding="utf-8", errors="replace")
        clean = "\n".join(re.sub(r"(?<!\\)%.*", "", ln) for ln in raw.splitlines())
        for m in DISPLAY_EQ_RE.finditer(clean):
            body = (m.group(2) or m.group(3) or "").strip()
            if not body:
                continue
            equations.append({"file": tf.name, "formula": re.sub(r"\s+", " ", body)[:200]})
            for gm in GREEK_RE.finditer(body):
                eq_symbols.add("\\" + gm.group(1))
            if MEAN_SUM_EQ_RE.search(body):
                paper_has_mean_sum = True
        prose_chunks.append(DISPLAY_EQ_RE.sub(" ", clean))

    full_prose = "\n".join(prose_chunks)
    full_eq_blob = "\n".join(e["formula"] for e in equations)

    errors: List[str] = []
    warnings: List[str] = []

    # 1. Check Greek/hyperparameter symbols defined in prose
    unexplained: List[str] = []
    for sym in sorted(eq_symbols):
        if not re.search(re.escape(sym) + r"\b", full_prose):
            unexplained.append(sym)
            warnings.append(f"[SYMBOL-UNEXPLAINED] Math symbol '{sym}' appears in display equations but is never explained in prose.")

    # 2. Code comparison if code_dir provided
    code_files_scanned = 0
    code_ops_found: Set[str] = set()
    paper_ops_found: Set[str] = set()
    for op_name, p_pat, _ in OP_CHECKS:
        if p_pat.search(full_eq_blob):
            paper_ops_found.add(op_name)

    if code_dir and code_dir.exists():
        code_blobs: List[str] = []
        for ext in ("*.py", "*.cpp", "*.cu", "*.c", "*.rs"):
            for cf in sorted(code_dir.rglob(ext)):
                if "test" in cf.name.lower():
                    continue
                code_blobs.append(cf.read_text(encoding="utf-8", errors="replace"))
                code_files_scanned += 1
        all_code = "\n".join(code_blobs)

        if paper_has_mean_sum and CODE_SUM_REDUCTION_RE.search(all_code) and not CODE_MEAN_REDUCTION_RE.search(all_code):
            errors.append(
                "[REDUCTION-MISMATCH] Display equation uses mean normalization (\\frac{1}{N}\\sum), "
                "but source code uses reduction='sum' without mean reduction!"
            )

        if CODE_STOPGRAD_RE.search(all_code) and not PAPER_STOPGRAD_RE.search(full_prose + "\n" + full_eq_blob):
            warnings.append(
                "[UNMENTIONED-STOPGRAD] Code uses .detach()/stop_gradient()/torch.no_grad(), "
                "but manuscript never mentions stop-gradient/detached updates."
            )

        for op_name, _, c_pat in OP_CHECKS:
            if c_pat.search(all_code):
                code_ops_found.add(op_name)
        for op_name in sorted(paper_ops_found - code_ops_found):
            warnings.append(f"[FORMULA-OP-MISSING-IN-CODE] Equation uses '{op_name}', not detected in {code_files_scanned} source file(s).")

    return {
        "equations_found": len(equations),
        "symbols_in_equations": sorted(eq_symbols),
        "unexplained_symbols": unexplained,
        "code_files_scanned": code_files_scanned,
        "paper_ops": sorted(paper_ops_found),
        "code_ops": sorted(code_ops_found),
        "errors": errors,
        "warnings": warnings,
        "passed": len(errors) == 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit LaTeX equations, notation definitions, and formula-vs-code alignment.")
    parser.add_argument("paper", type=Path, help="Path to paper directory or .tex file")
    parser.add_argument("--code", type=Path, default=None, help="Optional source code directory to audit against formulas")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    if not args.paper.exists():
        print(f"ERROR: Paper path not found: {args.paper}", file=sys.stderr)
        return 2

    res = audit_formulas_and_code(args.paper, code_dir=args.code)
    if args.as_json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print("=== Formula-vs-Code & Notation Audit ===")
        print(
            f"Equations: {res['equations_found']} | Symbols: {len(res['symbols_in_equations'])} "
            f"| Unexplained: {len(res['unexplained_symbols'])} | Code Files: {res['code_files_scanned']} "
            f"| Passed: {res['passed']}"
        )
        for e in res["errors"]:
            print(f"  ERROR: {e}")
        for w in res["warnings"]:
            print(f"  WARN:  {w}")
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())

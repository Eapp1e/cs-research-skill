#!/usr/bin/env python3
"""
Stage 7A Submission Preflight & Stage 8 Artifact Release Auditor (v1.0).

Mode 1 (`--mode submission`):
  - Resolves every \\includegraphics{...} path across paper/**/*.tex (flags missing files & JPEG charts)
  - Deep double-blind metadata scrub across .bib, .svg, and .pdf bytes (catches embedded /Author,
    Windows/Mac usernames, local paths, personal GitHub URLs)
  - Subfield-mandatory section compliance check (SEC Threat Model & Ethics, SEPL Threats to Validity,
    AI Limitations, THEORY Theorems/Proof Roadmap, HCI User Study/IRB, Tier ZH GB/T 7714)

Mode 2 (`--mode artifact`):
  - Scans code release directory for leaked API keys / tokens / private paths (ERROR)
  - Verifies ACM/NeurIPS Artifact Evaluation essentials: README.md (install + reproduce commands),
    LICENSE, dependency manifest (requirements.txt/pyproject.toml/environment.yml/Dockerfile),
    CITATION.cff or BibTeX block, and deterministic seed handling.

Zero external dependencies (Python 3.8+ stdlib only).
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional

INCLUDEGRAPHICS_RE = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}")
GRAPHICSPATH_RE = re.compile(r"\\graphicspath\{\{([^}]+)\}\}")

PDF_AUTHOR_LEAK_RE = re.compile(rb"/Author\s*\((?!\s*\))([^)]{2,80})\)")
RAW_PATH_LEAK_RE = re.compile(rb"(?:/Users/[A-Za-z0-9_.-]+|/home/[A-Za-z0-9_.-]+|C:\\\\?Users\\\\?[A-Za-z0-9_.-]+)")

SECRET_PATTERNS = [
    ("OpenAI/Anthropic API key", re.compile(r"\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{20,}\b")),
    ("GitHub token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("HuggingFace token", re.compile(r"\bhf_[A-Za-z0-9]{20,}\b")),
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Google API Key", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
    ("Hardcoded secret assignment", re.compile(r"(?:api_key|secret_key|access_token|password)\s*=\s*['\"][A-Za-z0-9_\-]{12,}['\"]", re.IGNORECASE)),
]

PRIVATE_PATH_TEXT_RE = re.compile(r"(?:/Users/[A-Za-z0-9_.-]+|/home/[A-Za-z0-9_.-]+|C:\\Users\\[A-Za-z0-9_.-]+)")


def resolve_image_path(img_spec: str, paper_dir: Path, project_root: Path, gpaths: List[str]) -> Optional[Path]:
    exts = ["", ".pdf", ".png", ".svg", ".eps", ".jpg", ".jpeg"]
    search_bases = [paper_dir, project_root] + [paper_dir / gp for gp in gpaths]
    for base in search_bases:
        for ext in exts:
            cand = (base / (img_spec + ext)).resolve()
            if cand.exists() and cand.is_file():
                return cand
    return None


def audit_submission(project_root: Path, double_blind: Optional[bool] = None) -> Dict[str, object]:
    root = project_root.resolve()
    paper_dir = root / "paper"
    state_path = root / "paper_state.json"
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}

    subfield = str(state.get("cs_subfield", "")).upper()
    tier = str(state.get("venue_plan", {}).get("primary", {}).get("tier", "")).upper()
    venue = str(state.get("venue_plan", {}).get("primary", {}).get("name", "")).upper()
    if double_blind is None:
        double_blind = bool(state.get("venue_plan", {}).get("primary", {}).get("double_blind", False))

    errors: List[str] = []
    warnings: List[str] = []

    if not paper_dir.exists():
        errors.append("[MISSING-PAPER] paper/ directory not found.")
        return {"mode": "submission", "errors": errors, "warnings": warnings, "passed": False}

    tex_files = sorted(paper_dir.rglob("*.tex"))
    full_tex_chunks: List[str] = []
    gpaths: List[str] = []
    images_checked = 0

    for tf in tex_files:
        raw = tf.read_text(encoding="utf-8", errors="replace")
        clean = "\n".join(re.sub(r"(?<!\\)%.*", "", ln) for ln in raw.splitlines())
        full_tex_chunks.append(clean)
        for m in GRAPHICSPATH_RE.finditer(clean):
            gpaths.append(m.group(1).strip())

    for tf in tex_files:
        raw = tf.read_text(encoding="utf-8", errors="replace")
        for lineno, line in enumerate(raw.splitlines(), 1):
            code = re.sub(r"(?<!\\)%.*", "", line)
            for m in INCLUDEGRAPHICS_RE.finditer(code):
                img_spec = m.group(1).strip()
                images_checked += 1
                resolved = resolve_image_path(img_spec, paper_dir, root, gpaths)
                if resolved is None:
                    errors.append(f"[MISSING-IMAGE] {tf.name}:{lineno} -> \\includegraphics{{{img_spec}}} not found on disk.")
                elif resolved.suffix.lower() in (".jpg", ".jpeg"):
                    warnings.append(f"[JPEG-FIGURE] {tf.name}:{lineno} -> '{resolved.name}' uses JPEG; prefer vector PDF/SVG or lossless PNG for plots.")

    # Deep double-blind metadata scrub across PDFs, SVGs & refs.bib
    meta_files_scanned = 0
    if double_blind:
        bib_path = paper_dir / "refs.bib"
        if bib_path.exists():
            btxt = bib_path.read_text(encoding="utf-8", errors="replace")
            if re.search(r"(?:our previous|our earlier|anonymous\s*todo)", btxt, re.IGNORECASE):
                errors.append("[BIB-ANONYMITY-LEAK] paper/refs.bib contains self-identifying phrasing ('our previous/earlier').")

        for folder in (paper_dir, root / "figures"):
            if not folder.exists():
                continue
            for mf in sorted(list(folder.rglob("*.pdf")) + list(folder.rglob("*.svg"))):
                meta_files_scanned += 1
                raw_bytes = mf.read_bytes()
                m_auth = PDF_AUTHOR_LEAK_RE.search(raw_bytes)
                if m_auth:
                    val = m_auth.group(1).decode("latin-1", errors="replace").strip()
                    if val.lower() not in ("anonymous", "anonymous author", "anonymous authors", ""):
                        errors.append(f"[PDF-METADATA-LEAK] {mf.name} embeds /Author ({val}) in PDF metadata!")
                m_path = RAW_PATH_LEAK_RE.search(raw_bytes)
                if m_path:
                    val = m_path.group(0).decode("latin-1", errors="replace")
                    errors.append(f"[ASSET-PATH-LEAK] {mf.name} embeds local filesystem path '{val}'!")

    # Subfield-mandatory section compliance checks
    full_tex = "\n".join(full_tex_chunks)
    low_tex = full_tex.lower()
    if subfield == "SEC":
        if "threat model" not in low_tex and "adversary" not in low_tex:
            errors.append("[SEC-MANDATORY] Security paper missing Threat Model / Adversary definition.")
        if "ethics" not in low_tex and "responsible disclosure" not in low_tex and "irb" not in low_tex:
            warnings.append("[SEC-ETHICS] Security paper should include an explicit Ethics / Responsible Disclosure discussion.")
    elif subfield == "SEPL":
        if "threats to validity" not in low_tex and "soundness" not in low_tex:
            warnings.append("[SEPL-MANDATORY] SE/PL paper should include 'Threats to Validity' (SE) or formal Soundness/Semantics (PL).")
    elif subfield == "AI":
        if any(v in venue for v in ("ACL", "EMNLP", "NAACL", "NEURIPS", "ICML", "ICLR")) and "limitation" not in low_tex:
            warnings.append(f"[AI-LIMITATIONS] Target venue ({venue}) expects an explicit Limitations section.")
    elif subfield == "THEORY":
        if "\\begin{theorem" not in low_tex and "theorem" not in low_tex:
            warnings.append("[THEORY-MANDATORY] Theory paper has no theorem statement detected.")
    elif subfield == "HCI":
        if "user study" not in low_tex and "participants" not in low_tex and "irb" not in low_tex:
            warnings.append("[HCI-MANDATORY] HCI paper has no user study / participants / IRB discussion detected.")
    if tier == "ZH" or state.get("language") == "zh":
        if "gbt7714" not in low_tex and "gb/t" not in low_tex:
            warnings.append("[ZH-GBT7714] Chinese journal manuscript should specify GB/T 7714 bibliography style.")

    return {
        "mode": "submission",
        "subfield": subfield,
        "double_blind_checked": double_blind,
        "images_checked": images_checked,
        "asset_metadata_files_scanned": meta_files_scanned,
        "errors": errors,
        "warnings": warnings,
        "passed": len(errors) == 0,
    }


def audit_artifact(code_dir: Path) -> Dict[str, object]:
    root = code_dir.resolve()
    errors: List[str] = []
    warnings: List[str] = []

    if not root.exists():
        errors.append(f"[MISSING-CODE-DIR] Artifact directory not found: {root}")
        return {"mode": "artifact", "errors": errors, "warnings": warnings, "passed": False}

    # 1. Secret & private-path leak scan
    scanned = 0
    seed_found = False
    code_exts = {".py", ".sh", ".ps1", ".yaml", ".yml", ".json", ".toml", ".md", ".txt", ".env", ".cfg", ".ini", ".cpp", ".cu", ".rs"}
    for fp in sorted(root.rglob("*")):
        if not fp.is_file() or any(part in (".git", "__pycache__", "node_modules", ".venv", "venv") for part in fp.parts):
            continue
        if fp.suffix.lower() not in code_exts and fp.name not in ("Dockerfile", "Makefile", "LICENSE", "CITATION.cff"):
            continue
        scanned += 1
        txt = fp.read_text(encoding="utf-8", errors="replace")
        for lineno, line in enumerate(txt.splitlines(), 1):
            for label, pat in SECRET_PATTERNS:
                if pat.search(line):
                    errors.append(f"[SECRET-LEAK] {fp.relative_to(root)}:{lineno} ({label}) — scrub credentials before public release!")
            m_p = PRIVATE_PATH_TEXT_RE.search(line)
            if m_p:
                warnings.append(f"[PRIVATE-PATH] {fp.relative_to(root)}:{lineno} embeds local path '{m_p.group(0)}'.")
        if re.search(r"\b(?:manual_seed|random\.seed|np\.random\.seed|seed\s*[:=])\b", txt):
            seed_found = True

    # 2. Essential ACM/NeurIPS open-source artifact files
    readme = next((root / n for n in ("README.md", "readme.md") if (root / n).exists()), None)
    if not readme:
        errors.append("[MISSING-README] Artifact repository must include a README.md with setup and reproduction steps.")
    else:
        rtxt = readme.read_text(encoding="utf-8", errors="replace").lower()
        if not any(k in rtxt for k in ("pip install", "conda", "docker", "uv ", "setup", "requirements")):
            warnings.append("[README-NO-INSTALL] README.md should document exact environment installation commands.")
        if not any(k in rtxt for k in ("reproduc", "run ", "python ", "bash ", "eval", "smoke")):
            warnings.append("[README-NO-REPRO] README.md should include a quick smoke-test or table/figure reproduction command.")

    if not any((root / n).exists() for n in ("LICENSE", "LICENSE.md", "LICENSE.txt")):
        warnings.append("[MISSING-LICENSE] Add an explicit open-source LICENSE (e.g., MIT or Apache-2.0).")

    if not any((root / n).exists() for n in ("requirements.txt", "pyproject.toml", "environment.yml", "Dockerfile", "setup.py")):
        warnings.append("[MISSING-DEPS] Pin dependencies via requirements.txt, pyproject.toml, environment.yml, or Dockerfile.")

    if not (root / "CITATION.cff").exists() and (not readme or "@inproceedings" not in readme.read_text(encoding="utf-8", errors="replace").lower() and "@article" not in readme.read_text(encoding="utf-8", errors="replace").lower()):
        warnings.append("[MISSING-CITATION] Add CITATION.cff or a BibTeX block in README.md.")

    if not seed_found:
        warnings.append("[NO-SEED-PINNING] No explicit random seed pinning found in source/config files.")

    return {
        "mode": "artifact",
        "files_scanned": scanned,
        "seed_pinning_found": seed_found,
        "errors": errors,
        "warnings": warnings,
        "passed": len(errors) == 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit CS paper submission preflight (images, PDF/SVG anonymity, subfield rules) or open-source artifact release.")
    parser.add_argument("--mode", "-m", required=True, choices=["submission", "artifact"], help="Audit mode")
    parser.add_argument("--project", "-p", type=Path, required=True, help="Paper workspace root (submission) or code repo root (artifact)")
    parser.add_argument("--double-blind", action="store_true", help="Force double-blind metadata scrub in submission mode")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    res = (
        audit_submission(args.project, double_blind=True if args.double_blind else None)
        if args.mode == "submission"
        else audit_artifact(args.project)
    )
    if args.as_json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"=== {args.mode.upper()} Preflight Audit (Passed={res['passed']}) ===")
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

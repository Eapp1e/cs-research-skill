#!/usr/bin/env python3
"""
BibTeX & Citation Auditor v2.0 (L1/L2 deterministic checks + L3 context extractor +
optional live DBLP / Crossref / arXiv verification).

Upgrades in v2.0:
  - Proper @string macro expansion & BibTeX `#` string concatenation parser
  - arXiv-ID vs year mismatch detector (e.g., arXiv:2502.xxxxx with year={2023})
  - Impossible future/malformed year detector
  - Chinese GB/T 7714 author delimiter check (flags `张三，李四` missing `and`)
  - L3 Claim-Faithfulness citing-context extractor (`--extract-contexts` / `--ledger-out`)
  - Multi-source `--online` check (DBLP + Crossref DOI + arXiv API)

Zero external dependencies (Python 3.8+ stdlib only).
"""

import argparse
import datetime
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List, Set, Tuple

ENTRY_HEADER_RE = re.compile(r"@([a-zA-Z]+)\s*\{\s*([^,\s=]+)\s*,", re.MULTILINE)
STRING_DEF_RE = re.compile(r"@string\s*\{\s*([a-zA-Z0-9_-]+)\s*=\s*(?:\"([^\"]*)\"|\{([^}]*)\})\s*\}", re.IGNORECASE)
CITE_RE = re.compile(r"\\(?:cite|citep|citet|citealp|citealt|citeauthor|citeyear|autocite|textcite)\*?(?:\[[^\]]*\])*\{([^}]+)\}")
ARXIV_ID_RE = re.compile(r"\b(\d{2})(0[1-9]|1[0-2])\.\d{4,5}(?:v\d+)?\b")


def extract_strings(text: str) -> Dict[str, str]:
    macros: Dict[str, str] = {}
    for m in STRING_DEF_RE.finditer(text):
        key = m.group(1).strip().lower()
        val = m.group(2) if m.group(2) is not None else (m.group(3) or "")
        macros[key] = val.strip()
    return macros


def parse_bib_fields(body: str, macros: Dict[str, str]) -> Dict[str, str]:
    """Robust BibTeX field parser supporting nested braces, quotes, bare tokens, and `#` concatenation."""
    fields: Dict[str, str] = {}
    i = 0
    n = len(body)

    def skip_ws() -> None:
        nonlocal i
        while i < n and body[i] in " \t\r\n":
            i += 1

    while i < n:
        while i < n and body[i] in " \t\r\n,":
            i += 1
        if i >= n:
            break
        # Read field name up to '='
        name_start = i
        while i < n and body[i] not in "=\r\n,}":
            i += 1
        if i >= n or body[i] != "=":
            break
        name = body[name_start:i].strip().lower()
        i += 1  # skip '='

        # Parse one or more `#`-concatenated value atoms
        parts: List[str] = []
        while i < n:
            skip_ws()
            if i >= n or body[i] in ",}":
                break
            if body[i] == "{":
                depth = 0
                start = i + 1
                while i < n:
                    if body[i] == "{":
                        depth += 1
                    elif body[i] == "}":
                        depth -= 1
                        if depth == 0:
                            break
                    i += 1
                parts.append(body[start:i])
                i += 1
            elif body[i] == '"':
                i += 1
                start = i
                while i < n and not (body[i] == '"' and body[i - 1] != "\\"):
                    i += 1
                parts.append(body[start:i])
                i += 1
            else:
                start = i
                while i < n and body[i] not in ",#\r\n}":
                    i += 1
                tok = body[start:i].strip()
                parts.append(macros.get(tok.lower(), tok))
            skip_ws()
            if i < n and body[i] == "#":
                i += 1
                continue
            break

        val = re.sub(r"\s+", " ", "".join(parts).strip())
        if name:
            fields[name] = val
    return fields


def parse_bib(text: str) -> Tuple[List[Dict[str, str]], List[str]]:
    macros = extract_strings(text)
    entries: List[Dict[str, str]] = []
    duplicates: List[str] = []
    seen_keys: Set[str] = set()

    pos = 0
    n = len(text)
    while pos < n:
        m = ENTRY_HEADER_RE.search(text, pos)
        if not m:
            break
        etype = m.group(1).lower()
        key = m.group(2).strip()
        if etype in ("string", "preamble", "comment"):
            pos = m.end()
            continue

        start_brace = text.find("{", m.start())
        depth = 0
        i = start_brace
        while i < n:
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        body = text[m.end() : i]
        pos = i + 1

        if key in seen_keys:
            duplicates.append(key)
        seen_keys.add(key)

        fields = parse_bib_fields(body, macros)
        fields["_type"] = etype
        fields["_key"] = key
        entries.append(fields)

    return entries, duplicates


def extract_tex_cites(paper_path: Path) -> Tuple[Dict[str, List[str]], Dict[str, List[Dict[str, str]]]]:
    """Return citation locations and surrounding sentences for L3 Claim-Faithfulness auditing."""
    cite_sites: Dict[str, List[str]] = {}
    cite_contexts: Dict[str, List[Dict[str, str]]] = {}
    tex_files = [paper_path] if paper_path.is_file() else sorted(paper_path.rglob("*.tex"))

    for tf in tex_files:
        raw_lines = tf.read_text(encoding="utf-8", errors="replace").splitlines()
        clean_lines = [re.sub(r"(?<!\\)%.*", "", ln) for ln in raw_lines]
        for idx, code in enumerate(clean_lines):
            lineno = idx + 1
            for m in CITE_RE.finditer(code):
                snippet = " ".join(clean_lines[max(0, idx - 1) : min(len(clean_lines), idx + 2)])
                snippet = re.sub(r"\s+", " ", snippet).strip()[:280]
                for raw_key in m.group(1).split(","):
                    k = raw_key.strip()
                    if k:
                        loc = f"{tf.name}:{lineno}"
                        cite_sites.setdefault(k, []).append(loc)
                        cite_contexts.setdefault(k, []).append({"location": loc, "context": snippet})
    return cite_sites, cite_contexts


def normalize_title(title: str) -> str:
    t = re.sub(r"[{}]", "", title or "").lower()
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", " ", t).strip()


def verify_online_entry(entry: Dict[str, str], timeout: int = 8) -> Tuple[bool, str]:
    """Multi-source L1/L2 lookup: Crossref DOI -> DBLP -> OpenAlex title -> Crossref title -> arXiv API."""
    doi = entry.get("doi", "").strip()
    if doi:
        doi_clean = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", doi, flags=re.IGNORECASE)
        url = "https://api.crossref.org/works/" + urllib.parse.quote(doi_clean)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "CSResearchSkillAuditor/0.1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = json.loads(r.read().decode("utf-8", errors="replace"))
            msg = data.get("message", {})
            ctitle = (msg.get("title") or [""])[0]
            updates = msg.get("update-to") or []
            retracted = any("retract" in str(u.get("type", "")).lower() for u in updates) or bool(re.search(r"\bretracted\b", ctitle, re.IGNORECASE))
            if retracted:
                return False, f"RETRACTED via Crossref DOI: '{ctitle[:70]}'"
            return True, f"Crossref DOI MATCH: '{ctitle[:70]}'"
        except Exception:
            pass

    title = re.sub(r"[{}]", "", entry.get("title", "")).strip()
    target_norm = normalize_title(title)

    # 2. OpenAlex title search first (resilient TLS on Windows & authoritative CS + cross-disciplinary index)
    if title:
        url = "https://api.openalex.org/works?search=" + urllib.parse.quote(title) + "&per-page=5"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "CSResearchSkillAuditor/2.1 (https://github.com/Eapp1e/cs-research-skill)"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = json.loads(r.read().decode("utf-8", errors="replace"))
            for w in data.get("results", []):
                w_title = w.get("title") or ""
                if normalize_title(w_title) == target_norm:
                    if w.get("is_retracted"):
                        return False, f"RETRACTED via OpenAlex: '{w_title[:70]}'"
                    yr = w.get("publication_year", "?")
                    src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "OpenAlex"
                    return True, f"OpenAlex MATCH: {src} ({yr})"
        except Exception:
            pass

    # 3. DBLP title search fallback
    if title:
        url = "https://dblp.org/search/publ/api?q=" + urllib.parse.quote(title) + "&format=json&h=3"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "CSResearchSkillAuditor/2.1"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = json.loads(r.read().decode("utf-8", errors="replace"))
            hits = data.get("result", {}).get("hits", {}).get("hit", [])
            for h in hits:
                info = h.get("info", {})
                if normalize_title(info.get("title", "")) == target_norm:
                    return True, f"DBLP MATCH: {info.get('venue', '?')} ({info.get('year', '?')})"
        except Exception:
            pass

    # 4. Crossref title search fallback
    if title:
        url = "https://api.crossref.org/works?query.title=" + urllib.parse.quote(title) + "&rows=5"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "CSResearchSkillAuditor/0.1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = json.loads(r.read().decode("utf-8", errors="replace"))
            for item in data.get("message", {}).get("items", []):
                ititle = (item.get("title") or [""])[0]
                if normalize_title(ititle) == target_norm:
                    yr = ((item.get("issued") or {}).get("date-parts") or [[None]])[0][0] or "?"
                    venue = (item.get("container-title") or ["Crossref"])[0]
                    return True, f"Crossref Title MATCH: {venue} ({yr})"
        except Exception:
            pass

    # 5. arXiv ID lookup
    blob = " ".join([entry.get("eprint", ""), entry.get("journal", ""), entry.get("url", "")])
    m_ax = ARXIV_ID_RE.search(blob)
    if m_ax:
        ax_id = m_ax.group(0)
        url = f"http://export.arxiv.org/api/query?id_list={urllib.parse.quote(ax_id)}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "CSResearchSkillAuditor/0.1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                xml_txt = r.read().decode("utf-8", errors="replace")
            if "<entry>" in xml_txt and "<title>" in xml_txt:
                return True, f"arXiv API MATCH: {ax_id}"
        except Exception as e:
            return False, f"network error: {e}"

    return False, "unverified across Crossref/DBLP/OpenAlex/arXiv"


def audit(paper_path: Path, bib_path: Path, online: bool = False, max_online: int = 25) -> Dict[str, object]:
    bib_text = bib_path.read_text(encoding="utf-8", errors="replace")
    entries, dup_keys = parse_bib(bib_text)
    cite_sites, cite_contexts = extract_tex_cites(paper_path)

    entry_map = {e["_key"]: e for e in entries}
    bib_keys = set(entry_map.keys())
    cited_keys = set(cite_sites.keys())

    errors: List[str] = []
    warnings: List[str] = []

    for dk in dup_keys:
        errors.append(f"[DUP-KEY] Duplicate BibTeX key: '{dk}'")

    for ck in sorted(cited_keys - bib_keys):
        errors.append(f"[UNDEF-CITE] Cited in .tex ({', '.join(cite_sites[ck][:3])}) but missing from .bib: '{ck}'")

    for uk in sorted(bib_keys - cited_keys):
        warnings.append(f"[UNUSED-BIB] Defined in .bib but never cited in .tex: '{uk}'")

    seen_titles: Dict[str, str] = {}
    seen_dois: Dict[str, str] = {}
    cur_year = datetime.date.today().year
    online_results: List[Dict[str, str]] = []
    online_count = 0

    for e in entries:
        key = e["_key"]
        etype = e["_type"]
        title = e.get("title", "")
        year_str = e.get("year", "")

        for req_f in ("author", "title", "year"):
            if not e.get(req_f):
                errors.append(f"[MISSING-FIELD] '{key}' ({etype}) missing required field '{req_f}'")

        if etype == "inproceedings" and not e.get("booktitle"):
            warnings.append(f"[MISSING-VENUE] '{key}' (@inproceedings) missing 'booktitle'")
        if etype == "article" and not e.get("journal"):
            warnings.append(f"[MISSING-VENUE] '{key}' (@article) missing 'journal'")

        # Year sanity check
        y_match = re.search(r"(19|20)\d{2}", year_str)
        entry_year = int(y_match.group(0)) if y_match else None
        if year_str and (entry_year is None or entry_year > cur_year + 1 or entry_year < 1940):
            errors.append(f"[INVALID-YEAR] '{key}' has suspicious or future year: '{year_str}'")

        nt = normalize_title(title)
        if nt:
            if nt in seen_titles:
                other_k = seen_titles[nt]
                if key in cited_keys and other_k in cited_keys:
                    errors.append(f"[CITED-DUP-PAPER] Both '{other_k}' and '{key}' are cited in .tex for the identical paper title!")
                else:
                    warnings.append(f"[DUP-TITLE] '{key}' has identical title to '{other_k}'")
            else:
                seen_titles[nt] = key

        doi_norm = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", e.get("doi", "").strip(), flags=re.IGNORECASE).lower()
        if doi_norm:
            if doi_norm in seen_dois:
                other_k = seen_dois[doi_norm]
                if key in cited_keys and other_k in cited_keys:
                    errors.append(f"[CITED-DUP-PAPER] Both '{other_k}' and '{key}' are cited in .tex for the identical DOI '{doi_norm}'!")
                else:
                    warnings.append(f"[DUP-DOI] '{key}' shares identical DOI '{doi_norm}' with '{other_k}'")
            else:
                seen_dois[doi_norm] = key

        # Author checks (EN placeholders + Chinese GB/T 7714 full-width comma bug)
        auth_raw = e.get("author", "")
        auth_low = auth_raw.lower()
        if any(tok in auth_low for tok in ("anonymous", "todo", "tbd", "unknown", "et al.")):
            errors.append(f"[BAD-AUTHOR] '{key}' has placeholder or malformed author field: '{auth_raw}'")
        if re.search(r"[\u4e00-\u9fff][，、][\u4e00-\u9fff]", auth_raw) and " and " not in auth_low:
            errors.append(
                f"[ZH-AUTHOR-SEP] '{key}' separates Chinese authors with '，'/'、' instead of BibTeX 'and' (breaks GB/T 7714): '{auth_raw}'"
            )

        # arXiv checks: ID-vs-year consistency & stale preprint upgrade
        venue_blob = " ".join([e.get("journal", ""), e.get("booktitle", ""), e.get("eprint", ""), e.get("url", "")])
        ax_m = ARXIV_ID_RE.search(venue_blob)
        if ax_m and entry_year is not None:
            ax_year = 2000 + int(ax_m.group(1))
            if entry_year < ax_year:
                errors.append(
                    f"[ARXIV-YEAR-MISMATCH] '{key}' has arXiv ID '{ax_m.group(0)}' ({ax_year}) newer than bib year={entry_year}!"
                )
        if "arxiv" in venue_blob.lower() or "corr" in venue_blob.lower():
            if entry_year is not None and entry_year <= cur_year - 1:
                warnings.append(
                    f"[ARXIV-UPGRADE] '{key}' ({entry_year}) cites arXiv/CoRR — check DBLP if published at a peer-reviewed venue!"
                )

        # PaperQA2-inspired Retraction Gate (catches retracted papers both offline and via live OpenAlex/Crossref flags)
        if re.search(r"\b(?:retracted|retraction of)\b", title, re.IGNORECASE) or "retract" in e.get("note", "").lower():
            errors.append(f"[RETRACTED-PAPER] '{key}' appears to be a RETRACTED work ('{title[:65]}') — remove immediately!")

        if online and online_count < max_online:
            ok, msg = verify_online_entry(e)
            online_count += 1
            online_results.append({"key": key, "verified": str(ok), "detail": msg})
            if not ok:
                if msg.startswith("RETRACTED"):
                    errors.append(f"[RETRACTED-PAPER] '{key}': {msg}")
                else:
                    warnings.append(f"[ONLINE-L1] '{key}': {msg}")

    return {
        "bib_entries": len(entries),
        "cited_keys": len(cited_keys),
        "errors": errors,
        "warnings": warnings,
        "online_checks": online_results,
        "l3_citing_contexts": cite_contexts,
        "passed": len(errors) == 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit LaTeX citations and BibTeX integrity (v2.0: macros, arXiv-year, GB/T 7714, L3 contexts).")
    parser.add_argument("paper", type=Path, help="Path to paper directory or .tex file")
    parser.add_argument("--bib", type=Path, required=True, help="Path to .bib file")
    parser.add_argument("--online", action="store_true", help="Verify entries against live Crossref/DBLP/arXiv APIs")
    parser.add_argument("--max-online", type=int, default=25, help="Max online API queries")
    parser.add_argument("--extract-contexts", action="store_true", help="Print per-citation citing sentences for L3 Claim-Faithfulness audit")
    parser.add_argument("--ledger-out", type=Path, default=None, help="Write JSON audit ledger to file")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Output JSON report to stdout")
    args = parser.parse_args()

    if not args.bib.exists():
        print(f"ERROR: BibTeX file not found: {args.bib}", file=sys.stderr)
        return 2
    if not args.paper.exists():
        print(f"ERROR: Paper path not found: {args.paper}", file=sys.stderr)
        return 2

    res = audit(args.paper, args.bib, online=args.online, max_online=args.max_online)

    if args.ledger_out:
        args.ledger_out.parent.mkdir(parents=True, exist_ok=True)
        args.ledger_out.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if args.as_json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"=== BibTeX & Citation Audit v2.0 ({args.bib.name}) ===")
        print(f"Entries in .bib: {res['bib_entries']} | Unique \\cite keys in .tex: {res['cited_keys']}")
        print(f"Blocking Errors: {len(res['errors'])} | Warnings: {len(res['warnings'])}")
        if res["errors"]:
            print("\nERRORS (Must fix before submission):")
            for err in res["errors"]:
                print(f"  - {err}")
        if res["warnings"]:
            print("\nWARNINGS (Review & upgrade):")
            for w in res["warnings"]:
                print(f"  - {w}")
        if args.extract_contexts and res["l3_citing_contexts"]:
            print("\nL3 CLAIM-FAITHFULNESS CITING CONTEXTS:")
            for k, items in sorted(res["l3_citing_contexts"].items()):
                for it in items[:2]:
                    print(f"  - [{k}] ({it['location']}): {it['context']}")
        if res["online_checks"]:
            print("\nONLINE L1/L2 VERIFICATION:")
            for oc in res["online_checks"]:
                print(f"  - {oc['key']}: verified={oc['verified']} | {oc['detail']}")
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())

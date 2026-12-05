#!/usr/bin/env python3
"""
Stage 2 Literature Evidence Ledger & MECE Positioning Auditor (v1.0).

Audits `literature/evidence_ledger.json` and `literature/positioning.md` against `paper/`:
  1. Verifies L1 (existence), L2 (metadata), and L3 (claim faithfulness + scope caveats) per entry.
  2. Checks Cite-to-Ledger Coverage: flags any `\\cite{key}` missing from `evidence_ledger.json`.
  3. Checks Literature Recency (% of entries published within last 3 years for fast-moving CS fields).
  4. Checks MECE Taxonomy grouping (>=2 distinct clusters).
  5. Checks `literature/positioning.md` has >=3 compared prior works, zero [TODO], and an explicit `Ours` row.
  6. Supports `--sync-stubs` to auto-populate unverified stubs from `paper/refs.bib` into the ledger.

Zero external dependencies (Python 3.8+ stdlib only).
"""

import argparse
import datetime
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Set

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
import bib as bib_citation_auditor

TODO_RE = re.compile(r"\[TODO[^\]]*\]|\bTBD\b", re.IGNORECASE)


def audit_literature(project_root: Path, sync_stubs: bool = False) -> Dict[str, object]:
    root = project_root.resolve()
    ledger_path = root / "literature" / "evidence_ledger.json"
    pos_path = root / "literature" / "positioning.md"
    paper_dir = root / "paper"
    bib_path = paper_dir / "refs.bib"

    errors: List[str] = []
    warnings: List[str] = []

    if not ledger_path.exists():
        errors.append("[MISSING-LEDGER] literature/evidence_ledger.json not found.")
        return {"errors": errors, "warnings": warnings, "passed": False}

    try:
        ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    except Exception as e:
        errors.append(f"[CORRUPT-LEDGER] Invalid JSON in evidence_ledger.json: {e}")
        return {"errors": errors, "warnings": warnings, "passed": False}

    entries: List[Dict[str, object]] = ledger.get("entries", [])
    ledger_map = {str(e.get("bib_key", "")).strip(): e for e in entries if e.get("bib_key")}

    # Sync missing keys from refs.bib if requested
    added_stubs = 0
    if sync_stubs and bib_path.exists():
        bib_entries, _ = bib_citation_auditor.parse_bib(bib_path.read_text(encoding="utf-8", errors="replace"))
        for be in bib_entries:
            k = be["_key"]
            if k not in ledger_map:
                y_m = re.search(r"(19|20)\d{2}", be.get("year", ""))
                stub = {
                    "bib_key": k,
                    "title": re.sub(r"[{}]", "", be.get("title", "")),
                    "authors": [a.strip() for a in re.split(r"\s+and\s+", be.get("author", "")) if a.strip()],
                    "year": int(y_m.group(0)) if y_m else 0,
                    "venue": be.get("booktitle") or be.get("journal") or "[TODO]",
                    "doi_or_arxiv": be.get("doi") or be.get("eprint") or "[TODO]",
                    "l1_exists": False,
                    "l2_metadata_verified": False,
                    "l3_verified_claims": [],
                    "scope_caveats": "[TODO: inspect abstract/paper]",
                    "taxonomy_cluster": "[TODO]",
                }
                entries.append(stub)
                ledger_map[k] = stub
                added_stubs += 1
        if added_stubs:
            ledger["entries"] = entries
            ledger_path.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 1. Audit ledger entries L1 / L2 / L3 & Recency & Clusters
    cur_year = datetime.date.today().year
    l3_verified_keys: Set[str] = set()
    recent_count = 0
    clusters: Counter = Counter()

    if not entries:
        errors.append("[EMPTY-LEDGER] literature/evidence_ledger.json has 0 entries.")

    for e in entries:
        k = str(e.get("bib_key", "<missing-key>"))
        if not e.get("l1_exists"):
            errors.append(f"[L1-UNVERIFIED] '{k}': existence not confirmed (l1_exists=false).")
        if not e.get("l2_metadata_verified"):
            warnings.append(f"[L2-UNVERIFIED] '{k}': metadata not verified against DBLP/Crossref/arXiv.")
        claims = e.get("l3_verified_claims") or []
        if not claims or any(TODO_RE.search(str(c)) for c in claims):
            errors.append(f"[L3-UNVERIFIED] '{k}': missing concrete l3_verified_claims.")
        else:
            l3_verified_keys.add(k)
        caveat = str(e.get("scope_caveats", "")).strip()
        if not caveat or TODO_RE.search(caveat):
            warnings.append(f"[MISSING-CAVEAT] '{k}': scope_caveats missing or [TODO].")
        cluster = str(e.get("taxonomy_cluster", "")).strip()
        if cluster and not TODO_RE.search(cluster):
            clusters[cluster] += 1
        yr = e.get("year")
        if isinstance(yr, int) and yr >= cur_year - 2:
            recent_count += 1

    recency_pct = round(100.0 * recent_count / len(entries), 1) if entries else 0.0
    if entries and recency_pct < 30.0:
        warnings.append(
            f"[STALE-LITERATURE] Only {recency_pct}% ({recent_count}/{len(entries)}) of ledger entries are from {cur_year - 2}-{cur_year} (recommend >=30% recent SOTA)."
        )
    if len(entries) >= 4 and len(clusters) < 2:
        warnings.append(
            f"[UNCLUSTERED-TAXONOMY] Found only {len(clusters)} MECE taxonomy cluster(s) across {len(entries)} papers; organize into 2-4 thematic groups."
        )

    # 2. Cross-check cited keys in paper/**/*.tex against evidence_ledger.json
    cited_keys: Set[str] = set()
    if paper_dir.exists():
        cite_sites, _ = bib_citation_auditor.extract_tex_cites(paper_dir)
        cited_keys = set(cite_sites.keys())
        untracked = sorted(cited_keys - set(ledger_map.keys()))
        for uk in untracked:
            errors.append(f"[CITE-NOT-IN-LEDGER] '\\cite{{{uk}}}' used in paper/ is missing from literature/evidence_ledger.json (L3 audit bypassed!).")

    l3_cov = round(100.0 * len(cited_keys & l3_verified_keys) / len(cited_keys), 1) if cited_keys else (100.0 if entries and len(l3_verified_keys) == len(entries) else 0.0)

    # 3. Audit literature/positioning.md
    prior_rows = 0
    has_ours = False
    if not pos_path.exists():
        errors.append("[MISSING-POSITIONING] literature/positioning.md not found.")
    else:
        ptxt = pos_path.read_text(encoding="utf-8", errors="replace")
        if TODO_RE.search(ptxt):
            errors.append("[POSITIONING-TODO] literature/positioning.md still contains unresolved [TODO] cells.")
        for ln in ptxt.splitlines():
            s = ln.strip()
            if not s.startswith("|") or s.startswith("| :---") or "| Work |" in s or "| Method" in s:
                continue
            if re.search(r"\b(?:Ours|This Work)\b|本文", s, re.IGNORECASE):
                has_ours = True
            else:
                prior_rows += 1
        if prior_rows < 3:
            warnings.append(f"[POSITIONING-THIN] literature/positioning.md compares only {prior_rows} prior work(s) (recommend >=3 closest competitors).")
        if not has_ours:
            errors.append("[POSITIONING-NO-OURS] literature/positioning.md must include an explicit 'Ours / 本文' row contrasting against prior work.")

    return {
        "ledger_entries": len(entries),
        "cited_keys_in_paper": len(cited_keys),
        "l3_coverage_pct": l3_cov,
        "recency_pct": recency_pct,
        "taxonomy_clusters": dict(clusters),
        "positioning_prior_works": prior_rows,
        "positioning_has_ours": has_ours,
        "stubs_added": added_stubs,
        "errors": errors,
        "warnings": warnings,
        "passed": len(errors) == 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Stage 2 literature evidence ledger (L1/L2/L3), recency, MECE clusters & positioning matrix.")
    parser.add_argument("--project", "-p", type=Path, required=True, help="Path to paper project root")
    parser.add_argument("--sync-stubs", action="store_true", help="Auto-add missing refs.bib keys as unverified stubs into evidence_ledger.json")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    if not args.project.exists():
        print(f"ERROR: Project directory not found: {args.project}", file=sys.stderr)
        return 2

    res = audit_literature(args.project, sync_stubs=args.sync_stubs)
    if args.as_json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print("=== Stage 2 Literature & L3 Evidence Ledger Audit ===")
        print(
            f"Ledger Entries: {res.get('ledger_entries', 0)} | Cited Keys: {res.get('cited_keys_in_paper', 0)} "
            f"| L3 Coverage: {res.get('l3_coverage_pct', 0)}% | Recent (<=3y): {res.get('recency_pct', 0)}% "
            f"| Clusters: {len(res.get('taxonomy_clusters', {}))} | Passed: {res['passed']}"
        )
        if res.get("stubs_added"):
            print(f"Auto-synced {res['stubs_added']} stub(s) from paper/refs.bib into evidence_ledger.json.")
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

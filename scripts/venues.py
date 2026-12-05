#!/usr/bin/env python3
"""
CS Venue Advisor (v1.1) — Query, validate, recommend, and build multi-tier submission &
rejection-cascade plans across all 10 CS subfields and Tiers S / A / B / C / ZH / 0.

Features:
  - Filter by subfield, multi-tier (S,A), CCF rank (A,B,C,T1-T3), type, language, keyword
  - Filter by double-blind policy, max turnaround months, and submission deadline month
  - Intelligent profile recommender (`--recommend --strength high|medium|early --pref ...`)
  - Submission ladder + Conference-to-Journal 30%+ extension pairing (`--cascade`)
  - Built-in database schema & consistency validator (`--validate-db`)

Zero external dependencies (Python 3.8+ stdlib only).
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Tuple

TIER_ORDER = {"S": 0, "A": 1, "B": 2, "C": 3, "ZH": 4, "0": 5}
CASCADE_DOWN = {
    "S": ["S", "A", "B", "C"],
    "A": ["S,A", "B", "C", "ZH"],
    "B": ["B", "C", "ZH", "0"],
    "C": ["C", "ZH", "0"],
    "ZH": ["ZH", "C", "0"],
    "0": ["0", "C", "B"],
}
STRENGTH_TO_LADDER = {
    "high": ("S", "S,A", "B"),
    "medium": ("A", "B", "C"),
    "early": ("B", "C", "0"),
}


def load_db(db_path: Path) -> Dict[str, Any]:
    with db_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def validate_db(db: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
    venues = db.get("venues", [])
    subfields = set(db.get("subfields", {}).keys())
    valid_tiers = set(db.get("tiers", {}).keys())
    required = {
        "abbr", "full_name", "subfield", "secondary_subfields", "type", "tier",
        "ccf", "core", "cas_jcr", "lang", "double_blind", "page_limit", "format",
        "typical_months", "turnaround", "turnaround_months_max", "deadline_months", "notes",
    }

    errors: List[str] = []
    warnings: List[str] = []
    seen: Counter = Counter()

    for idx, v in enumerate(venues):
        missing = required - set(v.keys())
        if missing:
            errors.append(f"Row {idx} ({v.get('abbr', '?')}): missing fields {sorted(missing)}")
        abbr = v.get("abbr", "")
        seen[abbr.lower()] += 1
        if v.get("subfield") not in subfields:
            errors.append(f"{abbr}: unknown subfield '{v.get('subfield')}'")
        if v.get("tier") not in valid_tiers:
            errors.append(f"{abbr}: unknown tier '{v.get('tier')}'")
        if v.get("ccf") == "A" and v.get("tier") not in ("S", "A"):
            errors.append(f"{abbr}: CCF=A but tier={v.get('tier')}")
        if v.get("ccf") == "B" and v.get("tier") == "C":
            errors.append(f"{abbr}: CCF=B but tier=C")
        if v.get("lang") == "zh" and v.get("tier") != "ZH":
            errors.append(f"{abbr}: lang=zh but tier={v.get('tier')}")

    for abbr_l, cnt in seen.items():
        if cnt > 1:
            errors.append(f"Duplicate abbreviation: '{abbr_l}' ({cnt} times)")

    for sf in sorted(subfields):
        if sf == "CROSS":
            continue
        for t in ("A", "B", "C"):
            sub = [
                v for v in venues
                if (v["subfield"] == sf or sf in v.get("secondary_subfields", []))
                and (v["tier"] in ("S", "A") if t == "A" else v["tier"] == t)
            ]
            nc = sum(1 for v in sub if v["type"] == "conference")
            nj = sum(1 for v in sub if v["type"] == "journal")
            if nc < 2 or nj < 2:
                warnings.append(f"Sparse coverage for {sf} Tier {t}: conf={nc}, journal={nj}")

    return len(errors) == 0, errors, warnings


def match_venues(
    venues: List[Dict[str, Any]],
    subfield: str = "",
    tier: str = "",
    ccf: str = "",
    vtype: str = "",
    lang: str = "",
    keyword: str = "",
    double_blind_only: bool = False,
    max_turnaround: float = 0.0,
    deadline_month: str = "",
    include_secondary: bool = True,
) -> List[Dict[str, Any]]:
    sf = subfield.upper().strip()
    tiers_wanted = {t.strip().upper() for t in tier.replace("+", ",").split(",") if t.strip()}
    ccf_wanted = {c.strip().upper() for c in ccf.replace("+", ",").split(",") if c.strip()}
    vt = vtype.lower().strip()
    lg = lang.lower().strip()
    kw = keyword.lower().strip()
    dm = deadline_month.strip().lower()[:3] if deadline_month.strip() else ""

    results = []
    for v in venues:
        if sf:
            sec = [s.upper() for s in v.get("secondary_subfields", [])]
            if v["subfield"].upper() != sf and not (include_secondary and sf in sec):
                continue
        if tiers_wanted and v["tier"].upper() not in tiers_wanted:
            continue
        if ccf_wanted and v["ccf"].upper() not in ccf_wanted:
            continue
        if vt and vt != "both" and v["type"].lower() != vt:
            continue
        if lg and v["lang"].lower() != lg:
            continue
        if double_blind_only and not v.get("double_blind", False):
            continue
        if max_turnaround > 0 and float(v.get("turnaround_months_max", 99)) > max_turnaround:
            continue
        if dm:
            d_months = [m.lower() for m in v.get("deadline_months", [])]
            if dm == "rol":
                if "rolling" not in d_months:
                    continue
            else:
                if "rolling" not in d_months and not any(m.startswith(dm) for m in d_months):
                    continue
        if kw:
            hay = " ".join(
                [v["abbr"], v["full_name"], v["ccf"], v["core"], v["cas_jcr"], v["notes"], v["format"]]
            ).lower()
            if kw not in hay:
                continue
        results.append(v)

    results.sort(
        key=lambda x: (
            TIER_ORDER.get(x["tier"], 99),
            0 if (sf and x["subfield"].upper() == sf) else 1,
            float(x.get("turnaround_months_max", 12)),
            x["type"],
            x["abbr"],
        )
    )
    return results


def format_markdown_table(venues: List[Dict[str, Any]], limit: int = 30) -> str:
    if not venues:
        return "_No matching CS venues found. Try broadening `--tier`, `--max-turnaround`, or `--keyword`._"
    lines = [
        "| Abbr | Full Name | Tier | Type | CCF | CORE / Zone | Format & Pages | Typical Sub | Turnaround |",
        "| :--- | :--- | :---: | :--- | :---: | :--- | :--- | :--- | :--- |",
    ]
    for v in venues[:limit]:
        zone = f"{v['core']} / {v['cas_jcr']}" if v["core"] != "N/A" else v["cas_jcr"]
        lines.append(
            f"| **{v['abbr']}** | {v['full_name']} | `{v['tier']}` | {v['type']} "
            f"| `{v['ccf']}` | {zone} | {v['format']} ({v['page_limit']}) "
            f"| {v['typical_months']} | {v['turnaround']} |"
        )
    if len(venues) > limit:
        lines.append(f"\n_... showing {limit} of {len(venues)} matches. Use `--limit {len(venues)}` to view all._")
    return "\n".join(lines)


def build_recommendation(
    venues: List[Dict[str, Any]],
    subfield: str,
    strength: str,
    pref: str,
    max_turnaround: float,
    double_blind_only: bool,
    deadline_month: str,
) -> str:
    sf = subfield.upper().strip() or "AI"
    stretch_t, primary_t, backup_t = STRENGTH_TO_LADDER[strength]
    vtype = pref if pref in ("conference", "journal") else "both"
    lang = "zh" if pref == "zh" else ("en" if pref in ("conference", "journal") else "")

    lines = [
        f"# Personalized CS Venue Recommendation (`{sf}` · Strength=`{strength}` · Pref=`{pref}`)",
        "",
    ]
    if pref == "zh":
        zh_t1 = match_venues(venues, subfield=sf, tier="ZH", ccf="T1", max_turnaround=max_turnaround)
        zh_t2 = match_venues(venues, subfield=sf, tier="ZH", ccf="T2,T3", max_turnaround=max_turnaround)
        if not zh_t1:
            zh_t1 = match_venues(venues, subfield="CROSS", tier="ZH", ccf="T1", max_turnaround=max_turnaround)
        if not zh_t2:
            zh_t2 = match_venues(venues, subfield="CROSS", tier="ZH", ccf="T2,T3", max_turnaround=max_turnaround)
        lines.append("## 1. 冲刺 / 顶刊目标（CCF 中文 T1 / A 类）")
        lines.append(format_markdown_table(zh_t1, limit=8))
        lines.append("\n## 2. 稳健 / 保底目标（CCF 中文 T2 / T3 核心）")
        lines.append(format_markdown_table(zh_t2, limit=8))
        return "\n".join(lines)

    for title, t_spec in [
        ("1. Stretch Target (High Reward)", stretch_t),
        ("2. Primary Target (Best Fit)", primary_t),
        ("3. Fast Safety / Backup Target", backup_t),
    ]:
        cand = match_venues(
            venues,
            subfield=sf,
            tier=t_spec,
            vtype=vtype,
            lang=lang,
            double_blind_only=double_blind_only,
            max_turnaround=max_turnaround,
            deadline_month=deadline_month,
        )
        lines.append(f"## {title} (`Tier {t_spec}`)")
        lines.append(format_markdown_table(cand, limit=6))
        lines.append("")

    # Also suggest journal-extension outlets (relax turnaround limit if needed for archival journals)
    jour_ext = match_venues(venues, subfield=sf, tier=primary_t, vtype="journal", lang="en", max_turnaround=max_turnaround)
    note_relaxed = ""
    if not jour_ext and max_turnaround > 0:
        jour_ext = match_venues(venues, subfield=sf, tier=f"S,A,{primary_t}", vtype="journal", lang="en", max_turnaround=0)
        note_relaxed = " _(turnaround filter relaxed for archival journal extensions)_"
    lines.append(f"## 4. Conference → Journal Extension Targets (>=30% New Technical Content){note_relaxed}")
    lines.append(format_markdown_table(jour_ext, limit=5))
    return "\n".join(lines)


def build_cascade_plan(
    venues: List[Dict[str, Any]], subfield: str, start_tier: str, vtype: str = "", lang: str = ""
) -> str:
    sf = subfield.upper().strip() or "AI"
    tr = start_tier.upper().strip() or "A"
    tiers = CASCADE_DOWN.get(tr, ["S,A", "B", "C", "ZH"])

    lines = [
        f"# Submission Ladder & Rejection Cascade Plan (`{sf}` · Starting Tier `{tr}`)",
        "",
        "> Always verify latest official CCF 7th Ed. (2026) PDF, current-year CFP deadlines/page limits, and institutional lists.",
        "",
    ]

    role_labels = ["Primary / Stretch Target", "Strong Mainstream Pivot", "Safety / Fast Backup", "Domestic / Rapid Entry"]
    for idx, t in enumerate(tiers):
        label = role_labels[idx] if idx < len(role_labels) else f"Option {idx + 1}"
        eff_lang = "" if t == "ZH" else lang
        cand = match_venues(venues, subfield=sf, tier=t, vtype=vtype, lang=eff_lang)
        if not cand and t in ("ZH", "0"):
            cand = match_venues(venues, subfield="CROSS", tier=t, vtype="", lang=eff_lang)
        lines.append(f"## Step {idx + 1}: Tier `{t}` — {label}")
        lines.append(format_markdown_table(cand, limit=8))
        lines.append("")

    lines.extend(
        [
            "## Cascade Rules",
            "1. **Same-Tier Transfer**: If rejection was due to review noise/misunderstanding (scores split, valid core science), sharpen story/experiments and target the next same-tier deadline.",
            "2. **Tier-Down Pivot**: If reviewers cite contribution ceiling or scope fit, step down one tier cleanly rather than burning a year on cosmetic tweaks.",
            "3. **Conference → Journal Extension**: Requires >=30% genuinely new technical content, explicit citation of the conference paper, and an itemized delta summary in the Cover Letter.",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    default_db = Path(__file__).resolve().parent.parent / "data" / "cs_venues_db.json"
    parser = argparse.ArgumentParser(description="Query, validate & recommend from 270+ curated CS venues across all 10 subfields & 6 prestige tiers.")
    parser.add_argument("--db", type=Path, default=default_db, help="Path to cs_venues_db.json")
    parser.add_argument("--subfield", "-s", default="", help="CS subfield: SYS, NET, SEC, SEPL, DBDM, THEORY, GM, AI, HCI, CROSS")
    parser.add_argument("--tier", "-t", default="", help="Prestige tier (supports multi-tier e.g. S,A or B+C): S, A, B, C, ZH, 0")
    parser.add_argument("--ccf", default="", help="Filter by CCF rank (supports multi e.g. A,B): A, B, C, T1, T2, T3")
    parser.add_argument("--type", dest="vtype", default="both", help="conference, journal, workshop, preprint, or both")
    parser.add_argument("--lang", "-l", default="", help="en or zh")
    parser.add_argument("--keyword", "-k", default="", help="Free-text filter (e.g., LLM, security, storage, T1)")
    parser.add_argument("--double-blind", action="store_true", help="Only return double-blind venues")
    parser.add_argument("--max-turnaround", type=float, default=0.0, help="Max typical review turnaround in months (e.g., 4)")
    parser.add_argument("--deadline-month", default="", help="Filter by submission month (Jan..Dec or Rolling)")
    parser.add_argument("--cascade", action="store_true", help="Generate a multi-tier submission & rejection cascade plan")
    parser.add_argument("--recommend", action="store_true", help="Generate personalized Stretch/Primary/Backup recommendations")
    parser.add_argument("--strength", default="medium", choices=["high", "medium", "early"], help="Evidence strength for --recommend")
    parser.add_argument("--pref", default="any", choices=["any", "conference", "journal", "zh"], help="Venue format preference for --recommend")
    parser.add_argument("--summary", action="store_true", help="Print venue counts by subfield and tier")
    parser.add_argument("--validate-db", action="store_true", help="Audit cs_venues_db.json for schema & coverage consistency")
    parser.add_argument("--limit", type=int, default=30, help="Max rows to display")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    if not args.db.exists():
        print(f"ERROR: Venue database not found at {args.db}", file=sys.stderr)
        return 2

    db = load_db(args.db)
    venues = db["venues"]

    if args.validate_db:
        ok, errs, warns = validate_db(db)
        print(f"=== CS Venues DB Audit ({len(venues)} venues, schema v{db.get('schema_version')}) ===")
        print(f"Errors: {len(errs)} | Warnings: {len(warns)} | Passed: {ok}")
        for e in errs:
            print(f"  ERROR: {e}")
        for w in warns:
            print(f"  WARN:  {w}")
        return 0 if ok else 1

    if args.summary:
        by_tier: Dict[str, int] = {}
        by_sf: Dict[str, int] = {}
        for v in venues:
            by_tier[v["tier"]] = by_tier.get(v["tier"], 0) + 1
            by_sf[v["subfield"]] = by_sf.get(v["subfield"], 0) + 1
        print(f"Total curated CS venues: {len(venues)}")
        print("By Tier:", ", ".join(f"{k}={by_tier.get(k, 0)}" for k in ["S", "A", "B", "C", "ZH", "0"]))
        print("By Primary Subfield:", ", ".join(f"{k}={v}" for k, v in sorted(by_sf.items())))
        return 0

    if args.recommend:
        print(
            build_recommendation(
                venues,
                subfield=args.subfield or "AI",
                strength=args.strength,
                pref=args.pref,
                max_turnaround=args.max_turnaround,
                double_blind_only=args.double_blind,
                deadline_month=args.deadline_month,
            )
        )
        return 0

    if args.cascade:
        print(build_cascade_plan(venues, args.subfield or "AI", args.tier or "A", args.vtype, args.lang))
        return 0

    matches = match_venues(
        venues,
        subfield=args.subfield,
        tier=args.tier,
        ccf=args.ccf,
        vtype=args.vtype,
        lang=args.lang,
        keyword=args.keyword,
        double_blind_only=args.double_blind,
        max_turnaround=args.max_turnaround,
        deadline_month=args.deadline_month,
    )

    if args.as_json:
        print(json.dumps(matches[: args.limit], indent=2, ensure_ascii=False))
    else:
        print(f"Matched {len(matches)} CS venue(s):\n")
        print(format_markdown_table(matches, limit=args.limit))
        if matches:
            print(f"\n> Note: {db['catalog_note']}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())

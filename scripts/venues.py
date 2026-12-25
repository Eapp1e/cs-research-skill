#!/usr/bin/env python3
"""
CS Venue Advisor & Submission Lifecycle Engine (v2.0) — Query, validate, recommend, build
multi-tier rejection cascades, and generate complete real-world submission timelines across
all 10 CS subfields and 274 curated venues (Tiers S / A / B / C / ZH / 0).

Features:
  - Filter by subfield, multi-tier (S,A), CCF rank (A,B,C,T1-T3), type, language, keyword
  - Filter by double-blind policy, max turnaround months, and submission deadline month
  - Intelligent profile recommender (`--recommend --strength high|medium|early --pref ...`)
  - Submission ladder + Conference-to-Journal 30%+ extension pairing (`--cascade`)
  - Full Submission Lifecycle & Countdown Planner (`--venue NeurIPS --timeline [--deadline YYYY-MM-DD]`)
    covering 9 real-world CS submission archetypes (OpenReview ML, CV/AAAI, ACL/ARR, HotCRP SYS/SEC/SE/DB,
    Theory, IEEE/ACM Trans, Nature/Science CS, Chinese T1-T3 Journals, arXiv/Workshops)
  - Built-in database schema & consistency validator (`--validate-db`)

Zero external dependencies (Python 3.8+ stdlib only).
"""

import argparse
import datetime
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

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


VENUE_NICKNAMES: Dict[str, str] = {
    "oakland": "IEEE-SP",
    "ieeesp": "IEEE-SP",
    "ieees&p": "IEEE-SP",
    "sp": "IEEE-SP",
    "usenixatc": "ATC",
    "acmsigopsatc": "ATC",
    "sigopsatc": "ATC",
    "usenixsec": "USENIX-Sec",
    "usenixsecurity": "USENIX-Sec",
    "thewebconf": "WWW",
    "pvldb": "VLDB",
    "imwut": "UbiComp",
    "arxiv": "arXiv-CS",
    "nips": "NeurIPS",
    "acmmm": "ACM-MM",
    "mm": "ACM-MM",
    "naturemi": "NMI",
    "natcomm": "NatComm",
    "scirob": "SciRob",
    "计算机学报": "CJC",
    "软件学报": "JOS",
    "计算机研究与发展": "JCRD",
    "中国科学信息科学": "SSI-ZH",
    "自动化学报": "AAS-ZH",
    "电子学报": "AES-ZH",
    "信息安全学报": "JCS-ZH",
    "通信学报": "JOC-ZH",
}

ML_OPENREVIEW_ABBRS = {"NeurIPS", "ICLR", "ICML", "COLM", "CoRL", "MLSys", "AISTATS", "UAI", "COLT", "RSS"}
CV_AAAI_ABBRS = {"CVPR", "ICCV", "ECCV", "AAAI", "IJCAI", "ACM-MM", "WACV", "BMVC", "ACCV", "ICPR", "FG", "ICME"}
ACL_ARR_ABBRS = {"ACL", "EMNLP", "NAACL", "EACL", "ACL-Findings", "AACL-IJCNLP", "CoNLL"}
THEORY_CONF_ABBRS = {"STOC", "FOCS", "SODA", "LICS", "CAV", "ICALP", "CCC", "ESA", "PODC", "ITCS", "SoCG", "STACS"}
NATURE_SCI_ABBRS = {"NMI", "NCS", "NatComm", "SciRob", "Nature", "Science", "SciAdv", "PNAS", "npj-DM"}


def _norm_key(s: str) -> str:
    return re.sub(r"[\s\-_《》()（）\[\]：:·.,/]+", "", (s or "").strip().lower())


def resolve_venue(
    venues: List[Dict[str, Any]],
    query: str,
    fallback_type: str = "conference",
    fallback_lang: str = "en",
) -> Dict[str, Any]:
    """Resolve an abbreviation, English/Chinese title, or nickname to a curated venue record."""
    q = (query or "").strip()
    qn = _norm_key(q)
    if not qn:
        raise ValueError("Venue name cannot be empty.")

    target_abbr = VENUE_NICKNAMES.get(qn, "")
    if target_abbr:
        for v in venues:
            if v["abbr"].lower() == target_abbr.lower():
                return {**v, "_in_db": True}

    for v in venues:
        if _norm_key(v["abbr"]) == qn:
            return {**v, "_in_db": True}

    for v in venues:
        fn = _norm_key(v["full_name"])
        if qn == fn or (len(qn) >= 3 and qn in fn):
            return {**v, "_in_db": True}

    q_tokens = {t for t in re.findall(r"[a-z0-9]{2,}|[\u4e00-\u9fff]{2,}", q.lower())}
    best_v: Optional[Dict[str, Any]] = None
    best_score = 0
    for v in venues:
        hay = (v["abbr"] + " " + v["full_name"]).lower()
        score = sum(1 for tok in q_tokens if tok in hay)
        if score > best_score:
            best_score = score
            best_v = v
    if best_v and best_score >= max(1, len(q_tokens) // 2 + 1):
        return {**best_v, "_in_db": True}

    is_zh = fallback_lang == "zh" or bool(re.search(r"[\u4e00-\u9fff]", q))
    is_jour = fallback_type == "journal" or any(k in q.lower() for k in ("journal", "transactions", "trans.", "letters", "学报", "期刊"))
    return {
        "abbr": q[:24],
        "full_name": q,
        "subfield": "CROSS",
        "secondary_subfields": [],
        "type": "journal" if is_jour else "conference",
        "tier": "ZH" if is_zh else "B",
        "ccf": "TBD",
        "core": "N/A",
        "cas_jcr": "Verify latest catalog",
        "lang": "zh" if is_zh else "en",
        "double_blind": not is_jour and not is_zh,
        "page_limit": "Verify current CFP",
        "format": "Chinese LaTeX/Word" if is_zh else "Official Venue Template",
        "typical_months": "Rolling" if is_jour else "Verify Official CFP",
        "turnaround": "4-8 mo" if is_jour else "3-4 mo",
        "turnaround_months_max": 8.0 if is_jour else 4.0,
        "accept_rate": "Verify CFP",
        "deadline_months": ["Rolling"] if is_jour else ["TBD"],
        "notes": "Custom venue outside 274-venue catalog; verify current-year official CFP rules.",
        "_in_db": False,
    }


def classify_submission_archetype(venue: Dict[str, Any]) -> str:
    abbr = str(venue.get("abbr", ""))
    vtype = str(venue.get("type", "conference")).lower()
    fmt = str(venue.get("format", ""))
    tier = str(venue.get("tier", ""))
    sf = str(venue.get("subfield", "")).upper()
    months = str(venue.get("typical_months", ""))

    if vtype == "preprint" or "arxiv" in abbr.lower():
        return "PREPRINT_ARXIV"
    if venue.get("lang") == "zh" or tier == "ZH":
        return "ZH_JOURNAL"
    if vtype == "journal":
        if abbr in NATURE_SCI_ABBRS or fmt in ("Nature", "Science"):
            return "NATURE_SCIENCE_JOURNAL"
        return "ARCHIVAL_JOURNAL"
    if vtype == "workshop":
        return "WORKSHOP_SHORT"
    if abbr in ACL_ARR_ABBRS or "ARR" in months or "ARR" in fmt:
        return "CONF_ACL_ARR"
    if abbr in ML_OPENREVIEW_ABBRS:
        return "CONF_ML_OPENREVIEW"
    if abbr in CV_AAAI_ABBRS:
        return "CONF_CV_AAAI"
    if sf == "THEORY" or abbr in THEORY_CONF_ABBRS:
        return "CONF_THEORY"
    return "CONF_SYS_SEC_SE_DB"


def _fmt_offset_label(anchor: Optional[datetime.date], offset_days: int, lang: str) -> str:
    if offset_days == 0:
        rel = "T-0d (截稿日)" if lang == "zh" else "T-0d (DDL)"
    elif offset_days < 0:
        d = abs(offset_days)
        rel = f"T-{d // 7}w" if (d >= 14 and d % 7 == 0) else f"T-{d}d"
    else:
        rel = f"T+{offset_days // 7}w" if (offset_days >= 14 and offset_days % 7 == 0) else f"T+{offset_days}d"

    if anchor is None:
        return rel
    dt = anchor + datetime.timedelta(days=offset_days)
    wds_zh = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    wds_en = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    wd = wds_zh[dt.weekday()] if lang == "zh" else wds_en[dt.weekday()]
    return f"{dt.isoformat()} ({wd}) · `{rel}`"


def build_submission_timeline_data(
    venue: Dict[str, Any],
    deadline_str: str = "",
    lang: str = "zh",
) -> Dict[str, Any]:
    """Build complete real-world submission lifecycle milestones, policies & desk-reject checklist."""
    arch = classify_submission_archetype(venue)
    abbr = venue["abbr"]
    sf = venue.get("subfield", "AI")
    plim = venue.get("page_limit", "Verify CFP")
    fmt = venue.get("format", "Official Template")
    is_zh = lang == "zh"

    def L(zh: str, en: str) -> str:
        return zh if is_zh else en

    anchor: Optional[datetime.date] = None
    if deadline_str.strip():
        anchor = datetime.date.fromisoformat(deadline_str.strip())

    if arch == "CONF_ML_OPENREVIEW":
        portal = "OpenReview (`openreview.net`)"
        tz_note = L(
            "AoE (UTC-12, Anywhere on Earth) = 北京时间次日 19:59（建议至少提前 6 小时上传防高峰拥堵）。",
            "AoE (UTC-12, Anywhere on Earth); upload >=6 hours early to avoid OpenReview traffic spikes.",
        )
        arxiv_policy = L(
            "通常允许审稿期挂非匿名 arXiv（严禁在匿名稿中自曝身份或引导审稿人检索作者）；以当年 CFP 为准。",
            "Non-anonymous arXiv is typically permitted (verify current CFP), with zero identifying links inside the blind PDF.",
        )
        rebuttal_policy = L(
            "OpenReview 线上 Rebuttal / 实时讨论（ICLR 通常允许上传修订 PDF；NeurIPS/ICML 通常限字数/1 页且不可改正文 PDF）。",
            "OpenReview rebuttal & discussion window (ICLR allows PDF updates; NeurIPS/ICML typically cap text length with frozen PDF).",
        )
        milestones_raw = [
            (-84, L("备稿期", "Prep"), L("S0–S1 定题与立项", "S0-S1 Ideation & Setup"),
             L(f"锁定核心假设与 48h 证伪实验，初始化项目：`workspace.py --venue {abbr}` + `audit.py --stage S1`", f"Lock hypothesis & 48h kill test; scaffold via `workspace.py --venue {abbr}` + `audit.py --stage S1`"),
             L("核查当年 CFP 官网最新截稿日、页数上限及 Checklist/Impact Statement 要求。", "Verify official current-year CFP dates, page limits, and mandatory checklists.")),
            (-63, L("备稿期", "Prep"), L("S2 广深度文献调研", "S2 Broad+Deep Survey"),
             L("运行 `survey.py --snowball` 抓取近 3 年顶会基线并过滤撤稿，产出 `deep_survey_report.md` 与干净 `refs.bib`", "Run `survey.py --snowball` to map 3-year baselines, screen retractions, and build clean `refs.bib`"),
             L("覆盖近 6–12 个月同期 arXiv 与顶会强基线，防审稿人以 missing recent baselines 拒稿。", "Include recent 6-12 mo arXiv & top-venue baselines to avoid missing-baseline rejections.")),
            (-35, L("备稿期", "Prep"), L("S3 主实验冻结与统计检验", "S3 Experiments & Stats Freeze"),
             L("完成主表+消融+效率实验（≥3 随机种子），用 `stats.py --delta` 生成均值/方差/CI/Wilcoxon+Holm-Bonferroni 表格", "Finish main/ablation/cost runs (>=3 seeds); build CI & Wilcoxon+Holm-Bonferroni tables via `stats.py --delta`"),
             L("切忌截稿前一周才启动主实验；留足 2 周补齐消融、失败案例与计算开销统计。", "Never start primary runs 1 week before DDL; reserve 2 weeks for ablations & failure analysis.")),
            (-21, L("备稿期", "Prep"), L("S4–S5 矢量图与全文定稿", "S4-S5 Figures & Full Draft"),
             L("制作色盲友好矢量图（`figures.py` + Draw.io 架构图），完成全文写作、风格校准与 6 层去 AI 腔（`audit.py --stage S5`）", "Build colorblind-safe vector figures (`figures.py`), draft full sections & run `audit.py --stage S5`"),
             L("严格套用当年官方 `.sty` 模板；严禁篡改页边距、行距或缩小正文字体（高频 Desk-Reject）。", "Use exact current-year `.sty`; never tweak margins, spacing, or font sizes (desk-reject risk).")),
            (-14, L("备稿期", "Prep"), L("OpenReview 账号与审稿义务锁定", "OpenReview Profile & Reviewer Pool"),
             L("全员注册/核验 OpenReview Profile（非机构邮箱人工审核常需 1–2 周！），声明 COI 并确认共同作者审稿配额", "Verify ALL authors' OpenReview profiles (non-institutional emails take 1-2 weeks!), declare COI & reviewer obligations"),
             L("NeurIPS/ICLR/ICML 规定作者未按要求完成档案或拒绝强制审稿配额可能被直接 Desk-Reject！", "Unverified OpenReview profiles or unfulfilled mandatory reviewer quotas can trigger desk-rejection!")),
            (-7, L("硬截稿", "Hard DDL"), L("Abstract 摘要注册截稿（硬门槛！）", "Abstract Registration DDL (Hard Gate!)"),
             L("在 OpenReview 提交最终标题、摘要、完整作者名单、Subject Areas 与利益冲突声明", "Submit title, abstract, final author list, subject areas, and conflicts on OpenReview"),
             L("错过 Abstract DDL 绝对无法交全文！多数顶会摘要截止后严禁增删或调换作者顺序。", "Missing Abstract DDL blocks full submission! Author list is typically frozen after this cutoff.")),
            (-3, L("冲刺期", "Sprint"), L("S6 全量审计与模拟盲审", "S6 Multi-Gate Audit & Mock Review"),
             L("运行 `audit.py --project . --stage S6 --anonymity`，完成 5 席独立模拟审稿与 Paper Checklist/Limitations/Impact Statement", "Run `audit.py --project . --stage S6 --anonymity`, complete 5-seat blind panel & mandatory checklist"),
             L("清零全部 ERROR：匿名泄密、撤稿引用、表列数错位、PDF `/Author` 元数据与 `.log` 页数超限。", "Resolve all ERRORs: blind leaks, retracted citations, table column mismatches, PDF metadata & page limits.")),
            (0, L("硬截稿", "Hard DDL"), L("S7A 全文 PDF 截稿日（AoE）", "S7A Full Paper PDF Deadline (AoE)"),
             L(f"上传双盲正文 PDF（严守 {plim}），逐页核查浏览器渲染无缺字/越界，留存提交确认回执", f"Upload blind PDF ({plim}), inspect rendered pages in browser, and archive confirmation receipt"),
             L("若支持 Supplementary Material（如 NeurIPS 常在 T+7d），将匿名代码包/长附录/视频拆出按时上传。", "If separate Supplementary DDL exists (e.g., T+7d at NeurIPS), upload clean anonymized ZIP separately.")),
            (7, L("审稿期", "Review"), L("补充材料截止 & Desk-Reject 审查期", "Supplementary DDL & Desk-Reject Window"),
             L("提交匿名代码与附录 ZIP；密切关注 OpenReview 邮件防格式/页数/匿名性 Desk-Reject 申诉窗口关闭", "Upload anonymized code/appendix ZIP; watch OpenReview inbox for desk-reject notices"),
             L("匿名代码包必须清除 `.git` 提交者姓名、本地绝对路径与 API Key（先跑 `audit.py --stage S8`）。", "Scrub `.git` author history, local paths, and API keys before uploading anonymous code.")),
            (56, L("审稿期", "Review"), L("S7B 审稿意见发布 → Rebuttal（7–14 天）", "S7B Reviews Release -> Rebuttal (7-14d)"),
             L("将全部意见导入 `rebuttal.py --reviews reviews_raw.md --out rebuttal/rebuttal_matrix.md`，诊断 X1–X5 心态与 AC 摘要", "Parse all reviews with `rebuttal.py`, diagnose X1-X5 mindsets, build AC brief & run targeted ablations"),
             L("优先跑提分杠杆最高的消融/基线实验；用 `rebuttal.py --draft` 检查 100% 覆盖、字符上限与零空头承诺。", "Lead with hard new numbers; audit coverage, char limit, and zero `[VAGUE-PROMISE]` via `rebuttal.py --draft`.")),
            (105, L("决策期", "Decision"), L("录用结果公布（Accept / Reject）", "Acceptance Notification"),
             L("录用则启动终稿；若拒稿，48h 内复盘并运行 `venues.py --cascade` 规划下一跳（NeurIPS→ICLR→ICML）", "If accepted, start camera-ready; if rejected, run 48h triage & `venues.py --cascade` for next target"),
             L("Borderline 拒稿且核心方法扎实，趁热补齐短板转投同级下个会议，切忌久拖失掉时效。", "For borderline noise rejects, fix concrete gaps quickly and transfer to the next same-tier cycle.")),
            (133, L("终稿期", "Camera-Ready"), L("S8 Camera-Ready 终稿与开源发布", "S8 Camera-Ready & Open-Source Release"),
             L("恢复作者/单位/基金/开源链接，落实 Rebuttal 承诺，运行 `audit.py --stage S8` 并提交最终 PDF 与版权表", "De-anonymize, apply promised revisions, audit open repo (`audit.py --stage S8`) & upload final PDF"),
             L("立刻启动签证申请（国际会议提前 2–3 个月！）、早鸟注册与机酒预订。", "Start visa application immediately (2-3 months ahead!), complete early-bird registration & travel.")),
            (168, L("宣讲期", "Present"), L("会议口头报告 / Poster 展示", "Conference Talk / Poster Presentation"),
             L("运行 `workspace.py --dir . --disseminate --minutes 12` 生成 16:9 Beamer、A0 海报规范与计时讲稿", "Run `workspace.py --dir . --disseminate --minutes 12` for 16:9 Beamer, A0 poster spec & timed script"),
             L("海报/PPT 放论文与开源仓库二维码，提前做 2 轮计时演练并备好 Q&A 备用页。", "Include QR codes for paper & code; rehearse timing twice with backup Q&A slides.")),
        ]
        checklist = [
            L("所有作者均已在 OpenReview 完成 Profile 审核、机构邮箱绑定与 COI 利益冲突申报", "All authors have verified OpenReview profiles, institutional emails, and COI declarations"),
            L("严格在 Abstract DDL（约 T-7d）前完成摘要与完整作者名单注册（防锁死）", "Registered abstract & locked complete author list before Abstract DDL (~T-7d)"),
            L(f"正文页数严格符合当年 CFP 上限（{plim}），未篡改官方 `.sty` 边距/字号", f"Strict compliance with page limit ({plim}) and unmodified official `.sty` layout"),
            L("已完整填写真实 Paper Checklist / Broader Impact / Limitations（若当年 CFP 强制要求）", "Completed mandatory Paper Checklist / Impact Statement / Limitations honestly"),
            L("`audit.py --project . --stage S6 --anonymity` 返回 `READY`（0 匿名泄密、0 撤稿引用、0 编译越界）", "`audit.py --stage S6 --anonymity` returns READY (0 blind leaks, 0 retracted cites, 0 log errors)"),
            L("PDF 元数据 `/Author` 已清空，匿名代码包已剔除 `.git` 历史与私密路径", "Scrubbed PDF `/Author` metadata and removed `.git` history & local paths from code ZIP"),
            L("已核对共同作者强制审稿池（Reviewer Pool）义务，避免连坐 Desk-Reject", "Verified mandatory co-author reviewer-pool obligations to prevent desk-rejection"),
        ]

    elif arch == "CONF_CV_AAAI":
        portal = L("OpenReview / CMT3（以当年 CFP 为准）", "OpenReview / CMT3 (verify current CFP)")
        tz_note = L(
            "CVPR/ICCV/ECCV 常见为 PST/UTC 或 AoE，AAAI 常见为 AoE；务必精确换算北京时间并提前 12 小时交稿。",
            "CVPR/ICCV/ECCV often use PST/UTC or AoE (AAAI uses AoE); convert carefully and upload 12h early.",
        )
        arxiv_policy = L(
            "CVPR/ICCV/ECCV/AAAI 均严禁审稿期间通过社交媒体/新闻稿炒作匿名投稿；摘要截稿后作者名单极严格锁定。",
            "Strict ban on media/social publicity during review; author list is strictly locked after registration.",
        )
        rebuttal_policy = L(
            "CVPR/ICCV/ECCV 为严格 1 页 PDF Rebuttal（部分年份禁用新图或外链）；AAAI 为两阶段初筛（Phase-1 淘汰约 30–40%）+ 简短 Rebuttal。",
            "Strict 1-page PDF rebuttal (CVPR/ICCV/ECCV) or 2-phase screening (~30-40% Phase-1 cut) + short rebuttal (AAAI).",
        )
        milestones_raw = [
            (-84, L("备稿期", "Prep"), L("S0–S2 定题、调研与强基线锁定", "S0-S2 Ideation & SOTA Baselines"),
             L(f"运行 `workspace.py --venue {abbr}` 与 `survey.py --snowball`，锁定最新视觉/多模态/AI 强基线与公开评测集", f"Run `workspace.py --venue {abbr}` & `survey.py --snowball` to lock recent CV/AI SOTA baselines"),
             L("视觉顶会极看重与最近 6 个月 CVPR/ICCV/ECCV/NeurIPS SOTA 的公平同算力对比。", "Include fair compute-matched comparisons against recent 6-month top-venue baselines.")),
            (-35, L("备稿期", "Prep"), L("S3 全面实验、细节放大对比与消融", "S3 Experiments, Zoom-Ins & Ablations"),
             L("完成主指标表、消融、推理 FPS/显存开销及高分辨率局部放大对比图（Zoom-in Insets / Error Maps）", "Finish main metrics, ablations, FPS/VRAM profiling, and high-res zoom-in / error-map comparisons"),
             L("预留时间录制高质量 MP4 对比视频（视觉顶会补充材料极加分）。", "Reserve time for clean MP4 comparison videos in supplementary materials.")),
            (-21, L("备稿期", "Prep"), L("S4–S5 Page-1 Teaser 图与全文定稿", "S4-S5 Page-1 Teaser & Full Draft"),
             L(f"首页放入高信息密度 Teaser 图，完成严格 {plim} 排版与去 AI 腔审计（`audit.py --stage S5`）", f"Place crisp Page-1 Teaser figure, draft within {plim}, and run `audit.py --stage S5`"),
             L("严守官方匿名模板（含 Paper ID、行号开启），切忌压缩图注字号低于规定。", "Keep anonymous review mode, line numbers, and Paper ID intact; never shrink caption fonts.")),
            (-7, L("硬截稿", "Hard DDL"), L("Abstract / Paper Registration 截稿（锁作者！）", "Abstract / Paper Registration (Author Lock!)"),
             L("注册 Paper ID、标题、摘要、全体作者与 COI（摘要后即锁死作者列表，严禁新增/排序变动）", "Register Paper ID, title, abstract, complete author list (frozen thereafter!) & COI"),
             L("所有作者须在 CMT3/OpenReview 确认机构与 COI，漏填易触发 Desk-Reject。", "All authors must confirm affiliations & COI on CMT3/OpenReview to avoid desk-reject.")),
            (-2, L("冲刺期", "Sprint"), L("S6 全套门禁与编译日志检查", "S6 Audit, DPI & Compile-Log Gate"),
             L("运行 `audit.py --project . --stage S6 --anonymity`，核查全部图片 DPI（≥300）与编译 `.log` 零超页", "Run `audit.py --stage S6 --anonymity`; verify >=300 DPI images and zero compile-log overflow"),
             L("确认 Paper ID 正确填入模板且视频/图件无作者实验室水印泄密。", "Ensure Paper ID matches registration and zero lab watermarks leak in figures/videos.")),
            (0, L("硬截稿", "Hard DDL"), L("S7A 正文 PDF 截稿", "S7A Main Paper PDF Deadline"),
             L(f"提交匿名正文 PDF（严守 {plim}，核对参考文献是否计入页数）", f"Submit blind main PDF ({plim}; verify whether references count toward limit)"),
             L("AAAI 须同步提交必填 Reproducibility Checklist（缺填即 Desk-Reject）。", "AAAI requires the mandatory Reproducibility Checklist at submission time.")),
            (7, L("审稿期", "Review"), L("Supplementary Material 补充材料截止", "Supplementary Material Deadline"),
             L("上传匿名附录 PDF、演示视频与匿名代码包（严控体积上限如 50MB/100MB）", "Upload blind appendix PDF, demo videos & anonymized code within size cap (e.g., 50/100MB)"),
             L("补充视频与 PDF 均需清除作者片头、Logo 与文件元数据。", "Strip author intros, lab logos, and metadata from supplementary videos and PDFs.")),
            (56, L("审稿期", "Review"), L("S7B 审稿意见发布 → 1 页极限 Rebuttal（5–7 天）", "S7B Reviews -> 1-Page Rebuttal (5-7d)"),
             L("用 `rebuttal.py` 拆解 R1–R3 共性问题与 AC 要点，在严格 1 页 PDF/字数内直给新实验数据表", "Use `rebuttal.py` to build shared responses & AC brief with compact new tables within 1-page cap"),
             L("严禁在 Rebuttal 中放禁用外链或超页；AAAI 须先通过 Phase-1 初筛。", "Respect zero-external-link & strict 1-page rules; AAAI requires passing Phase-1 screening.")),
            (105, L("决策期", "Decision"), L("录用通知（Oral / Highlight / Poster / Reject）", "Decision Notification"),
             L("录用则转终稿；拒稿则按 CVPR→ICCV/ECCV→AAAI/ACM MM/TCSVT 级联转投（`venues.py --cascade`）", "Accepted -> camera-ready; rejected -> cascade via `venues.py --cascade`"),
             L("针对视觉质量、泛化性与消融共性意见定向补强后再转投。", "Fix shared visual/generalization weaknesses before cascading.")),
            (133, L("终稿期", "Camera-Ready"), L("S8 Camera-Ready、IEEE PDF eXpress 与开源", "S8 Camera-Ready, IEEE PDF eXpress & Code"),
             L("取消匿名与行号，通过 IEEE PDF eXpress / 官方系统校验字体嵌入与版权表，完成开源审计（`audit.py --stage S8`）", "De-anonymize, pass IEEE PDF eXpress font checks, sign copyright & audit repo (`audit.py --stage S8`)"),
             L("尽早办理签证与作者注册（每篇录用论文通常强制至少 1 名全额作者注册）。", "Start visa early and complete mandatory full author registration.")),
            (175, L("宣讲期", "Present"), L("主会 Oral / Poster 展示", "Conference Presentation & Poster"),
             L("运行 `workspace.py --dir . --disseminate` 生成演示 Beamer、A0 海报布局与计时讲稿", "Run `workspace.py --dir . --disseminate` for slides, A0 poster layout & timed talk script"),
             L("视觉 Poster 务必突出高清对比大图与可扫码 Demo。", "Lead visual posters with crisp high-res comparison figures and QR demo links.")),
        ]
        checklist = [
            L("已在 Abstract DDL 前锁定完整作者名单与顺序（后续严禁增删）", "Locked complete author list & order before Abstract Registration DDL"),
            L("官方模板已开启匿名评审模式与行号，且正确填写 Paper ID", "Anonymous review mode, line numbers, and Paper ID enabled in official template"),
            L(f"正文页数严格符合 {plim}，无字体缩小或违规负 `\\vspace`", f"Strict compliance with {plim}; no font shrinking or aggressive negative `\\vspace`"),
            L("AAAI Reproducibility Checklist / 伦理声明已完整填写（若适用）", "Completed mandatory Reproducibility Checklist / Ethics statement (if applicable)"),
            L("补充材料 ZIP/MP4 未超体积上限且零作者元数据/实验室 Logo", "Supplementary ZIP/MP4 within size limit with zero metadata/logo leaks"),
            L("`audit.py --stage S6 --anonymity` 通过（0 匿名泄密、0 低分辨率图、0 撤稿引用）", "`audit.py --stage S6 --anonymity` passed (0 blind leaks, 0 low-DPI warnings, 0 retracted cites)"),
        ]

    elif arch == "CONF_ACL_ARR":
        portal = "OpenReview — ACL Rolling Review (ARR)"
        tz_note = L(
            "AoE (UTC-12) = 北京时间次日 19:59；ARR 每两月一期固定周期（以 aclrollingreview.org 官网为准）。",
            "AoE (UTC-12); ARR operates fixed bi-monthly cycles (verify exact dates at aclrollingreview.org).",
        )
        arxiv_policy = L(
            "⚠️ 高危红线：ACL/ARR 历史上对匿名期（通常为投稿前 1 个月至录用承诺）的非匿名公开宣传有严格限制，务必在 T-35d 核查当期 ARR Anonymity Policy！",
            "HIGH RISK: Verify exact current ARR anonymity-period rules BEFORE posting non-anonymous arXiv/social posts!",
        )
        rebuttal_policy = L(
            "ARR 审稿后提供约 7 天 OpenReview Author Response → Meta-Review → 作者必须手动 **Commit** 到 ACL/EMNLP/NAACL 主会或 Findings！",
            "~7-day OpenReview Author Response -> Meta-Review -> explicit manual **Commitment** to ACL/EMNLP/NAACL/Findings!",
        )
        milestones_raw = [
            (-84, L("备稿期", "Prep"), L("S0–S2 定题与 NLP 文献调研", "S0-S2 Ideation & NLP Survey"),
             L(f"运行 `workspace.py --venue {abbr}` 与 `survey.py --snowball`，锁定最新 LLM/NLP 强基线与防数据污染评测", f"Run `workspace.py --venue {abbr}` & `survey.py --snowball`; design contamination-checked NLP evals"),
             L("先查清目标主会（ACL/EMNLP/NAACL）对应的具体 ARR 截稿周期与 Commitment 日期！", "Verify which exact ARR cycle maps to your target ACL/EMNLP/NAACL Commitment window!")),
            (-35, L("红线期", "Policy Gate"), L("核查 ARR 匿名期（Anonymity Period）", "ARR Anonymity Period Check"),
             L("核对当期 ARR 匿名期起始日，暂停非匿名 arXiv 上传与社媒推广；冻结主实验与统计检验（`stats.py`）", "Check ARR anonymity cutoff, pause non-anonymous publicity & freeze main experiments (`stats.py`)"),
             L("违反 ARR 匿名期规范将直接导致 Desk-Reject！", "Violating ARR anonymity-period rules triggers direct desk-rejection!")),
            (-14, L("备稿期", "Prep"), L("S4–S5 全文、必写 Limitations 与 Checklist", "S4-S5 Full Draft, Mandatory Limitations & Checklist"),
             L("用当年 `acl_latex` 模板完成 8 页长文/4 页短文 + **必填 Limitations 章节** + Responsible NLP Checklist", "Draft 8p long / 4p short paper in official `acl_latex` + **Mandatory Limitations** + Responsible NLP Checklist"),
             L("缺少独立 `Limitations` 章节在 ACL/EMNLP/ARR 属于高频直接 Desk-Reject 原因！", "Omitting the dedicated `Limitations` section is a top desk-reject trigger at ACL/EMNLP/ARR!")),
            (-3, L("冲刺期", "Sprint"), L("S6 审计 + 匿名化与格式核验", "S6 Multi-Gate Audit & Anonymity Scrub"),
             L("运行 `audit.py --project . --stage S6 --anonymity`，核验模型版本/成本/统计、双盲脱敏与无撤稿引用", "Run `audit.py --stage S6 --anonymity` to verify models/costs, blind scrubbing, and zero retracted citations"),
             L("检查附录是否泄露 API 账号、本地路径或非匿名 HuggingFace/GitHub 链接。", "Scrub API credentials, local paths, and non-anonymous HuggingFace/GitHub links from appendices.")),
            (0, L("硬截稿", "Hard DDL"), L("S7A ARR 论文提交截稿（AoE）", "S7A ARR Submission Deadline (AoE)"),
             L("在 OpenReview ARR 提交匿名 PDF、Responsible NLP Checklist、匿名代码附件与全体作者 COI", "Submit blind PDF, Responsible NLP Checklist, anonymous code/data & full COI on OpenReview ARR"),
             L("所有作者须提前完成 OpenReview Profile 验证与强制审稿人登记。", "All authors must verify OpenReview profiles and reviewer-pool registration beforehand.")),
            (35, L("审稿期", "Review"), L("S7B ARR 审稿意见 → Author Response（~7 天）", "S7B ARR Reviews -> Author Response (~7d)"),
             L("用 `rebuttal.py` 逐条回应并准备 AC 决策摘要，重点回应基线公平性、数据污染与局限性追问", "Use `rebuttal.py` for itemized responses & AC brief addressing baselines, contamination & limitations"),
             L("ARR 响应期一般不可替换主 PDF，务必在文本回复中提供详实新数据表。", "ARR rebuttal typically does not allow PDF swaps—supply crisp quantitative tables directly in text.")),
            (56, L("决策期", "Meta-Review"), L("ARR Meta-Review 发布", "ARR Meta-Review Released"),
             L("评估 Meta-Review 分数与意见，决定直接 Commit 主会还是补强修改后投下一期 ARR", "Inspect Meta-Review scores to decide: Commit directly or revise & resubmit to next ARR cycle"),
             L("若 Meta-Review 分数偏低（如 <3.0/5），先补实验再重投下期 ARR 胜率更高。", "If Meta-Review is weak (<3.0/5), strengthening and resubmitting to the next ARR cycle often pays off.")),
            (63, L("硬截稿", "Hard DDL"), L("⚠️ Venue Commitment DDL（极易遗忘！）", "Venue Commitment DDL (Do NOT Miss!)"),
             L("在 OpenReview 将已评审 ARR 稿件手动 Commit 至 ACL/EMNLP/NAACL（勾选 Main + Findings 偏好）", "Manually Commit your reviewed ARR paper to ACL/EMNLP/NAACL (select Main + Findings preferences)"),
             L("忘记手动点击 Commitment 将彻底错过当届主会，即便 ARR 得分极高也无法录用！", "Forgetting the manual Commitment click forfeits the conference cycle regardless of ARR scores!")),
            (84, L("决策期", "Decision"), L("主会 / Findings 录用通知", "Main Conference / Findings Decision"),
             L("确认录用轨道（Oral / Poster / Findings），启动 Camera-Ready 修订与开源审计", "Confirm track (Oral/Poster/Findings) and kick off camera-ready revisions & repo audit"),
             L("Findings 属 ACL Anthology 正式出版，也可按意愿放弃 Findings 转冲下届主会。", "Findings is archival in ACL Anthology; verify institutional recognition before committing.")),
            (105, L("终稿期", "Camera-Ready"), L("S8 Camera-Ready（允许 +1 页正文）与 aclpubcheck", "S8 Camera-Ready (+1 Page) & aclpubcheck"),
             L("恢复作者信息、整合修改意见（长文扩至 9 页/短文 5 页），跑通 `aclpubcheck` 与 `audit.py --stage S8`", "De-anonymize, expand to 9p long / 5p short, pass `aclpubcheck` & `audit.py --stage S8`"),
             L("确保全部字体嵌入、页码/页眉符合 Anthology 规范并公开复现仓库。", "Confirm embedded fonts, Anthology header rules, and open reproducibility repo.")),
            (147, L("宣讲期", "Present"), L("主会演讲 / Poster 展示", "Conference Oral / Poster Presentation"),
             L("运行 `workspace.py --dir . --disseminate` 生成演示 Beamer、A0 Poster 规范与计时讲稿", "Run `workspace.py --dir . --disseminate` for slides, A0 poster layout & timed narration"),
             L("提前 2–3 个月办签证并完成作者早鸟注册。", "Apply for visa 2-3 months early and complete early-bird author registration.")),
        ]
        checklist = [
            L("已核对当期 ARR 周期对应的目标主会（ACL/EMNLP/NAACL）Commitment 日期", "Verified exact ARR cycle <-> target venue Commitment deadline mapping"),
            L("包含独立 `Limitations` 章节（不计入 8/4 页上限，缺失即 Desk-Reject！）", "Included dedicated `Limitations` section (missing = desk-reject!)"),
            L("完整填写 Responsible NLP Research Checklist（含算力、数据许可与伦理声明）", "Completed Responsible NLP Checklist (compute, licenses, ethics)"),
            L("严格遵守当期 ARR 匿名期规则，全文及附录零作者/机构/非匿名链接泄露", "Complied with ARR anonymity period; zero identifying leaks across paper & appendix"),
            L("`audit.py --stage S6 --anonymity` 通过（0 超页、0 撤稿引用、0 未定义标签）", "`audit.py --stage S6 --anonymity` passed with 0 errors"),
            L("已设日历强提醒 **Venue Commitment DDL**（ARR 审完后必须手动 Commit！）", "Calendar alarm set for manual **Venue Commitment DDL**"),
        ]

    elif arch == "CONF_THEORY":
        portal = "HotCRP / EasyChair"
        tz_note = L(
            "STOC/FOCS/SODA 常使用美东时间（ET, 如 17:00/23:59 EST/EDT）而非 AoE，务必精确换算北京时间！",
            "STOC/FOCS/SODA often use US Eastern Time (ET) rather than AoE—verify exact cutoff clock!",
        )
        arxiv_policy = L(
            "理论顶会普遍允许/鼓励同步挂 arXiv；STOC/FOCS/SODA 双盲审稿版 PDF 仍须隐藏作者与致谢。",
            "arXiv posting is standard in TCS; submitted PDFs for STOC/FOCS/SODA remain strictly double-blind.",
        )
        rebuttal_policy = L(
            "⚠️ STOC/FOCS/SODA 等多数理论顶会 **无 Rebuttal 环节**——提交版即终局，前 10 页直觉与附录完整证明必须一次 100% 自洽！",
            "Most flagship TCS conferences (STOC/FOCS/SODA) have NO rebuttal—submitted PDF & full proof appendix must be 100% airtight!",
        )
        milestones_raw = [
            (-84, L("备稿期", "Prep"), L("S0–S2 定题与最优上下界对比表", "S0-S2 Problem & Prior Bounds Table"),
             L(f"初始化 `workspace.py --venue {abbr} --subfield THEORY --archetype L6`，梳理历史上下界表（含 $n,m,d,\\varepsilon,\\delta$）", f"Init `workspace.py --venue {abbr} --subfield THEORY --archetype L6`; tabulate all prior bounds"),
             L("清晰界定技术障碍（Barrier），避免证明被隐含多对数因子或退化边界击穿。", "Pinpoint prior barriers and check hidden polylog factors early.")),
            (-42, L("备稿期", "Prep"), L("S3 完整证明逐行核验与边界反例测试", "S3 Line-by-Line Proof Verification"),
             L("逐条核验全部 Lemma/Theorem 的假设、常数依赖与退化边界（$n=1$、边缘分布、高概率 vs 期望）", "Audit every Lemma/Theorem assumption, constant dependence, and degenerate edge case"),
             L("理论顶会最忌 `it is easy to see` 跳步；务必请合作者逐行盲审完整证明！", "Never skip steps with 'it is easy to see'; have a co-author cold-check every proof!")),
            (-21, L("备稿期", "Prep"), L("S4–S5 前 10 页 Extended Abstract + 完整附录", "S4-S5 10-Page Abstract + Full Proof Appendix"),
             L("前 10 页写出清晰非正式主定理、对比表与 Technical Overview（证明路线图），完整严格证明放入自洽附录", "Write crisp informal theorems, comparison table & Technical Overview in 10p + complete proofs in appendix"),
             L("核查理论界惯例：**终稿作者按姓氏字母序排列**（Alphabetical Order）；审稿版隐藏作者。", "Follow TCS convention: alphabetical author order for camera-ready; fully blind for submission.")),
            (-3, L("冲刺期", "Sprint"), L("S6 符号一致性与形式化自审", "S6 Notation Sync & Compile Audit"),
             L("运行 `audit.py --project . --stage S6 --anonymity`，核对正文主定理陈述与附录正式定理每个符号 100% 一致", "Run `audit.py --stage S6 --anonymity`; sync informal intro theorems 1-to-1 with formal appendix theorems"),
             L("核查 `\\ref{}`/`\\eqref{}` 零断链，编译 `.log` 零 `Undefined` 与零格式越界。", "Verify zero broken `\\eqref{}` and zero LaTeX compile-log errors.")),
            (0, L("硬截稿", "Hard DDL"), L("S7A 完整 PDF 截稿（核对美东时间/AoE！）", "S7A Full PDF Deadline (Verify ET vs AoE!)"),
             L(f"提交 {plim}（核对 1-inch 边距、11pt 字体等 CFP 规范）", f"Submit {plim} (verify 1-inch margins, 11pt font & CFP rules)"),
             L("无 Rebuttal 补救机会：提交前独立重读前 3 页 Technical Overview 确保 15 分钟内读懂核心突破！", "No rebuttal safety net: verify the first 3 pages convey the core breakthrough cleanly in 15 minutes.")),
            (70, L("决策期", "Decision"), L("录用结果公布（~2.5–3 个月）", "Decision Notification (~2.5-3 mo)"),
             L("录用则转终稿；拒稿则据 PC 意见打磨证明可读性并按 STOC→FOCS→SODA→ICALP/ESA 级联", "Accepted -> camera-ready; rejected -> polish Technical Overview & cascade (STOC->FOCS->SODA->ICALP)"),
             L("若审稿人指出证明难懂，优先重写 Technical Overview 与关键引理直觉图解。", "When reviewers cite readability, rewrite the Technical Overview and add intuitive diagrams.")),
            (105, L("终稿期", "Camera-Ready"), L("S8 Camera-Ready（ACM/IEEE/LIPIcs）与 arXiv 完整版", "S8 Camera-Ready & Full arXiv Sync"),
             L("按出版社模板排版 10 页会议版，同步更新完整证明长版至 arXiv 并互链，恢复字母序作者与致谢", "Format 10p proceedings version (ACM/IEEE/LIPIcs), post full proof version on arXiv & restore alphabetical authors"),
             L("核对版权协议与机构资助致谢。", "Verify copyright form and funding acknowledgments.")),
            (154, L("宣讲期", "Present"), L("会议理论报告（20–25 分钟）", "Conference Talk (20-25 min)"),
             L("运行 `workspace.py --dir . --disseminate --minutes 20` 准备高直觉证明路线 Beamer 讲稿", "Run `workspace.py --dir . --disseminate --minutes 20` for an intuitive proof-roadmap Beamer deck"),
             L("理论报告重核心障碍与几何/组合直觉，切忌整页贴满长公式。", "Focus on core barriers and visual intuition rather than dense equation walls.")),
        ]
        checklist = [
            L("已核对精确截稿时区（STOC/FOCS 常为美东时间 ET 而非 AoE！）", "Verified exact timezone (ET vs AoE) on official CFP"),
            L("前 10 页包含清晰的非正式主定理、上下界对比表与 Technical Overview 路线图", "First 10 pages include informal theorems, prior-bounds table & Technical Overview"),
            L("附录包含 100% 完整自洽证明（零 `omitted due to space` 缺证洞）", "Appendix contains 100% self-contained proofs (zero omitted proof holes)"),
            L("正文与附录中定理条件、参数依赖及数学符号 100% 一致", "100% symbol & assumption parity between intro theorems and formal appendix"),
            L("符合 1-inch 边距/11pt 字体等双盲版式规范且零身份泄密", "Compliant with 1-inch margin/11pt blind rules with zero identity leaks"),
            L("已确认终稿采用 TCS 姓氏字母序作者规范", "Prepared alphabetical author order for camera-ready"),
        ]

    elif arch == "CONF_SYS_SEC_SE_DB":
        portal = L("HotCRP（系统/安全/网络/软工/PL 主流）或 PCS (CHI) / CMT3", "HotCRP (SYS/NET/SEC/SE/PL) or PCS (CHI) / CMT3")
        tz_note = L(
            "AoE (UTC-12) 或美东/美西时间（OSDI/SOSP/USENIX/IEEE S&P/VLDB 务必逐年核对官网时区！）。",
            "Check exact HotCRP/PCS timezone (AoE vs EST/PST) on the current official CFP.",
        )
        arxiv_policy = L(
            "多数系统/安全/软工顶会允许 arXiv，但匿名稿与审稿期 Artifact 严禁暴露作者或机构信息。",
            "arXiv generally permitted, but blind PDF & review artifacts must never de-anonymize authors.",
        )
        rebuttal_policy = L(
            "HotCRP 常见 **48–72 小时极限短字数 Rebuttal**（500–1000 词），且系统/安全/数据库顶会高频出现 **Major Revision（30–90 天）**、**Shepherding（条件录用督导）** 与 **Artifact Evaluation (AE)**！",
            "Often tight 48-72h short HotCRP rebuttal (500-1000 words), plus frequent Major Revision (30-90d), Shepherding & Artifact Evaluation (AE)!",
        )
        milestones_raw = [
            (-84, L("备稿期", "Prep"), L("S0–S2 原型设计、威胁模型与调研", "S0-S2 Architecture, Threat Model & Survey"),
             L(f"初始化 `workspace.py --venue {abbr} --subfield {sf}` 与 `survey.py --snowball`，锁定真实 Trace/负载/基准", f"Run `workspace.py --venue {abbr} --subfield {sf}` & `survey.py --snowball`; lock real traces/benchmarks"),
             L("核查多轮年度周期（IEEE S&P/CCS/USENIX/ICSE 每年 2 轮、SIGMOD 4 轮、VLDB 每月 1 日！）。", "Check multi-cycle schedule (IEEE S&P/CCS/USENIX/ICSE: 2/yr; SIGMOD: 4/yr; VLDB: monthly!).")),
            (-42, L("备稿期", "Prep"), L("S3 真实系统评测、尾延迟/安全对抗与消融", "S3 Prototype Eval, Tail Latency / Adaptive Security"),
             L("完成原型评测（P95/P99 尾延迟、可扩展性、内存/CPU 开销或自适应攻击评估），用 `stats.py` 做统计检验", "Run real prototype benchmarks (P95/P99, scalability, overhead, or adaptive attacks) + `stats.py`"),
             L("安全/HCI 方向务必在此阶段完成 **伦理/IRB 审批与负责任漏洞披露（90 天窗口）**！", "Complete IRB / Ethics approval & responsible disclosure (90-day standard) early for SEC/HCI!")),
            (-21, L("备稿期", "Prep"), L("S4–S5 系统架构图、设计权衡与全文定稿", "S4-S5 Architecture, Trade-offs & Full Draft"),
             L("绘制清晰架构图与实验曲线（`figures.py`），补齐方向必写章节（SEC 威胁模型+伦理 / SE Threats to Validity / SYS Design Alternatives）", "Create architecture & eval plots (`figures.py`); include mandatory subfield sections (Threat Model / Threats to Validity / Design Alternatives)"),
             L(f"严守 {plim}；系统/安全顶会极看重设计替代方案（Alternatives Considered）与开销诚实度。", f"Stay within {plim}; explicitly discuss design alternatives and honest system overhead.")),
            (-7, L("硬截稿", "Hard DDL"), L("Abstract 摘要注册与 COI 利益冲突锁定", "Abstract Registration & COI Lock"),
             L("在 HotCRP 注册标题、摘要、全体作者及近 2–5 年合作者/同机构 COI 名单（漏报/虚报 COI 极易 Desk-Reject！）", "Register title, abstract, authors & 2-5 year institutional/collaborator COI on HotCRP"),
             L("全员核对 PC 委员名单中的利益冲突。", "Every co-author must cross-check the full PC list for conflicts of interest.")),
            (-2, L("冲刺期", "Sprint"), L("S6 全量审计与双盲/元数据清扫", "S6 Multi-Gate Audit & Metadata Scrub"),
             L("运行 `audit.py --project . --stage S6 --anonymity`，核查 PDF/SVG 路径泄露、撤稿引用与编译 `.log` 页数", "Run `audit.py --stage S6 --anonymity` to scrub PDF/SVG metadata, retracted cites & `.log` overflow"),
             L("提前脚本化留存实验环境，为 48–72 小时极限 Rebuttal 补跑微基准抢时间！", "Keep benchmark scripts warm so you can run fast microbenchmarks during a 48-72h rebuttal!")),
            (0, L("硬截稿", "Hard DDL"), L("S7A 全文 PDF 截稿", "S7A Full Paper PDF Deadline"),
             L(f"在 HotCRP/PCS 上传双盲 PDF（严守 {plim}），确认无越界/缺字并保存确认回执", f"Upload blind PDF ({plim}) on HotCRP/PCS, verify rendering & archive confirmation"),
             L("如实勾选 Artifact Evaluation（AE）意愿与伦理声明选项。", "Accurately complete Ethics & Artifact Evaluation intent fields.")),
            (35, L("审稿期", "Review"), L("PC 第一轮初筛（Early Reject 窗口）", "PC Round-1 Screening (Early Reject)"),
             L("大型系统/安全顶会常在 T+4~6w 执行 R1 初筛，通过后进入 R2 完整 4–5 位 PC 深度评审", "Heavy-PC venues filter in R1 (~T+4-6w) before full R2 discussion"),
             L("保持测试集群/代码可一键复现，随时应对 R2 后的闪电 Rebuttal。", "Keep testbed scripts reproducible for sudden post-R2 rebuttal requests.")),
            (56, L("审稿期", "Review"), L("S7B 审稿意见发布 → 极限 Rebuttal（48–72h！）", "S7B Reviews -> Tight Rebuttal (48-72h!)"),
             L("立即用 `rebuttal.py --max-words 800` 诊断审稿人心态、压缩字数并置顶新数据表与明确修改承诺", "Run `rebuttal.py --max-words 800` immediately; lead with hard microbenchmark tables & concrete edits"),
             L("切忌情绪化辩解或空头承诺；针对系统/安全尖锐质疑直给实测开销或安全边界。", "Stay terse and factual—never make vague promises during a 48-72h HotCRP window.")),
            (84, L("决策期", "Decision"), L("录用 / Shepherding / Major Revision", "Accept / Shepherding / Major Revision"),
             L("若获 Major Revision（30–90 天），按 `rebuttal_matrix.md` + `latexdiff` 逐条返修；若获 Shepherding，按 Shepherd 要求逐项签字", "Execute 30-90d Major Revision (`latexdiff`) or address all mandatory Shepherd edits cleanly"),
             L("Shepherding 期间高频透明沟通，直到 Shepherd 正式签字放行最终录用。", "Communicate proactively with your Shepherd until formal sign-off is granted.")),
            (105, L("认证期", "Artifact"), L("Artifact Evaluation (AE) 复现认证", "Artifact Evaluation (AE) Badges"),
             L("打包 Docker/VM/Zenodo 复现脚本 + 5 分钟 Smoke Test，跑 `audit.py --stage S8` 清理密钥后提交 AE", "Package Docker/VM/Zenodo + 5-min smoke test; pass `audit.py --stage S8` before AE submission"),
             L("拿下 ACM *Available / Functional / Reusable* 或 USENIX AE 徽章大幅提升影响力。", "Earning ACM/USENIX AE badges strongly boosts credibility and citations.")),
            (126, L("终稿期", "Camera-Ready"), L("S8 Camera-Ready（ACM TAPS / IEEE PDF eXpress）", "S8 Camera-Ready (ACM TAPS / IEEE PDF eXpress)"),
             L("恢复作者/基金/开源链接，通过 ACM TAPS（纯净单栏源码编译）或 IEEE PDF eXpress 校验并签版权协议", "De-anonymize, pass ACM TAPS / IEEE PDF eXpress compilation checks & sign copyright"),
             L("提前办理签证、早鸟作者注册与差旅安排。", "Start visa application, early-bird author registration & travel planning early.")),
            (168, L("宣讲期", "Present"), L("会议主旨演讲与海报交流", "Conference Talk & Poster"),
             L("运行 `workspace.py --dir . --disseminate --minutes 15` 生成 Beamer、A0 Poster 规范与计时讲稿", "Run `workspace.py --dir . --disseminate --minutes 15` for Beamer, A0 poster & talk script"),
             L("备好 Demo/Artifact 二维码与 Q&A 性能拆解备用页。", "Include artifact QR codes and backup performance-breakdown Q&A slides.")),
        ]
        checklist = [
            L("已核查本轮多周期截稿时间（IEEE S&P/CCS/USENIX/ICSE/SIGMOD/VLDB 为多轮或月度滚动！）", "Verified exact multi-cycle / monthly submission cutoff"),
            L("已在 Abstract DDL 前完整申报全体作者与 PC 的 2–5 年 COI 冲突", "Declared complete 2-5 year PC conflicts of interest before Abstract DDL"),
            L("已包含方向必写章节（SEC 威胁模型+伦理 / SE Threats to Validity / SYS 设计权衡 / HCI IRB）", "Included subfield-mandatory sections (Threat Model / Threats to Validity / Design Alternatives / IRB)"),
            L("`audit.py --stage S6 --anonymity` 通过（0 匿名泄密、0 PDF/SVG 路径泄露、0 编译超页）", "`audit.py --stage S6 --anonymity` passed (0 blind leaks, 0 metadata leaks, 0 page overflow)"),
            L("实验脚本热备，可随时在 48–72 小时极限 Rebuttal 内补跑微基准", "Benchmark scripts ready for rapid 48-72h HotCRP rebuttal runs"),
            L("已为录用后的 Artifact Evaluation (Docker/Zenodo) 与 ACM TAPS / IEEE PDF eXpress 留足工期", "Budgeted post-acceptance time for Artifact Evaluation & ACM TAPS / IEEE PDF eXpress"),
        ]

    elif arch == "NATURE_SCIENCE_JOURNAL":
        portal = "Springer Nature (Snapp) / Science Manuscript Central"
        tz_note = L(
            "全年滚动投稿（Rolling）；关注大修截止日（通常 3–6 个月，可提前书面申请合理延期）。",
            "Rolling submission; track Major Revision windows (3-6 months, extendable on polite request).",
        )
        arxiv_policy = L(
            "Nature/Science 系列允许投稿前挂 arXiv/bioRxiv，但录用后见刊前必须严守 **Press Embargo（新闻禁运期）**，严禁提前接受媒体报道！",
            "Preprints permitted, but strict **Press Embargo** applies from acceptance until official publication!",
        )
        rebuttal_policy = L(
            "全职专业编辑初筛（Editorial Triage 淘汰 ~60–75%）→ 2–4 位跨领域专家深度外审 → 1–2 轮 Major Revision（含 Response Letter + `latexdiff` + Reporting Summary）→ Acceptance in Principle (AIP)。",
            "Editorial Triage (~60-75% desk-reject) -> 2-4 cross-disciplinary reviews -> Major R&R (`latexdiff` + Reporting Summary) -> Acceptance in Principle (AIP).",
        )
        milestones_raw = [
            (-90, L("备稿期", "Prep"), L("S0–S3 跨学科重大发现与多域验证", "S0-S3 Broad Scientific Validation"),
             L(f"用 `workspace.py --venue {abbr} --subfield CROSS --tier S` 初始化，按 **Results-before-Methods** 结构完成多域验证与负对照", f"Init `workspace.py --venue {abbr} --subfield CROSS --tier S`; follow **Results-before-Methods** with multi-domain controls"),
             L("Nature/Science 子刊看重超越单点刷榜的跨领域科学洞察、真实世界影响与统计严谨性。", "Prioritize broad scientific significance, negative controls, and real-world impact over benchmark chasing.")),
            (-30, L("备稿期", "Prep"), L("S4–S5 出版级图表、Source Data 与 Cover Letter", "S4-S5 Publication Figures, Source Data & Cover Letter"),
             L("备齐出版级矢量图（每张主图配套 **Source Data Excel**）、详尽 Methods、1 页高冲击力 Cover Letter 及 4–6 位无冲突推荐审稿人", "Prepare publication vectors + **Source Data** per main figure, detailed Methods, 1-page Cover Letter & 4-6 unbiased referees"),
             L("Cover Letter 直接决定能否跨过 60–75% 的全职编辑 Triage 桌面拒稿！", "Your Cover Letter is decisive for surviving the ~60-75% Editorial Triage desk-reject gate!")),
            (-7, L("冲刺期", "Sprint"), L("S6 审计 + Reporting Summary & 开源冻结", "S6 Audit, Reporting Summary & Code Lock"),
             L("运行 `audit.py --project . --stage S6` 与 `audit.py --stage S8` 审计代码仓库，填写官方 Reporting Summary 与数据/代码可用性声明", "Run `audit.py --stage S6` & `--stage S8`; complete official Reporting Summary and Data/Code Availability"),
             L("Code & Data Availability 声明必须真实可访问（审稿期提供可访问通道并筹备 Zenodo DOI）。", "Code & Data Availability must be live for referees with a Zenodo DOI plan ready for AIP.")),
            (0, L("投稿日", "Submit"), L("S7A 正式投稿（单盲或可选双盲）", "S7A Submission"),
             L("在 Snapp/Science 平台上传稿件、独立高清图、Source Data、Reporting Summary、Cover Letter 与全员 ORCID", "Upload manuscript, standalone figures, Source Data, Reporting Summary, Cover Letter & all ORCIDs"),
             L("若投主刊，亦可先发 1 页 Pre-Submission Inquiry 探测编辑兴趣以节省数月时间。", "For flagship Nature/Science, consider a 1-page Pre-Submission Inquiry first.")),
            (14, L("初筛期", "Triage"), L("Editorial Triage（全职编辑初审，1–3 周）", "Editorial Triage (1-3 weeks)"),
             L("专业编辑评估创新高度与契合度，决定送外审（Under Review）或 Desk-Reject / 建议 Transfer 至姐妹刊", "Professional editor decides: Under Review vs Desk-Reject / Transfer offer to sister journal"),
             L("若获 Transfer 建议（如 NMI → NatComm），权衡编辑意见决定直转或先大改。", "Evaluate Transfer offers carefully before accepting or revising.")),
            (77, L("审稿期", "Review"), L("第一轮外审意见（~8–14 周）", "Round-1 Peer Reviews (~8-14 weeks)"),
             L("收到 2–4 位专家详尽意见，常见结果为 Major Revision（含大量跨领域泛化与机制补实验）", "Receive 2-4 detailed reports (typically Major Revision requesting broader validation)"),
             L("用 `rebuttal.py` 全量拆解意见并排期 1–3 个月补实验；工期紧可提前礼貌申请延期。", "Decompose all comments via `rebuttal.py`; politely request an extension early if runs need extra time.")),
            (154, L("返修期", "Revision"), L("S7B 提交 R1 大修（Response + Tracked Changes）", "S7B Submit R1 Revision Package"),
             L("提交逐条回应信、修订追踪版（`latexdiff`）、洁净版、更新的 Source Data 与 Reporting Summary", "Submit Point-by-Point Response, `latexdiff` marked PDF, clean PDF, updated Source Data & Reporting Summary"),
             L("每条回复必须以新实验/统计检验支撑，切忌回避核心质疑或情绪化反驳。", "Ground every response in verified new data/statistics without defensive phrasing.")),
            (210, L("决策期", "AIP"), L("Acceptance in Principle (AIP, 原则性录用)", "Acceptance in Principle (AIP)"),
             L("按 AIP 清单铸造 Zenodo 永久 DOI、定稿高清矢量图、最终确认 Reporting Summary 并签开源/OA 协议", "Complete AIP checklist: mint Zenodo DOI, finalize vector figures, sign Reporting Summary & OA/license"),
             L("切记此时仍在 **Press Embargo** 期内，严禁提前对外媒体宣传！", "Strict **Press Embargo** remains active until official online publication!")),
            (245, L("出版期", "Publish"), L("S8 校样（Galley Proofs，48h）→ 正式见刊", "S8 Galley Proofs (48h) -> Online Publication"),
             L("48 小时内逐字核对作者/单位/通信作者/公式/图表编号，确认上线 DOI 并同步发布宣讲材料（`workspace.py --disseminate`）", "Check galley proofs within 48h (authors, affiliations, math, figures), then publish dissemination assets"),
             L("校样阶段严禁增删作者或修改核心科学结论。", "Do not add/remove authors or alter scientific conclusions at proof stage.")),
        ]
        checklist = [
            L("结构符合 Nature/Science 规范（Results 在前、Methods 在后、Data & Code Availability 齐全）", "Results-before-Methods structure with explicit Data & Code Availability"),
            L("已撰写高冲击力 1 页 Cover Letter（攻克 60–75% Editorial Triage！）", "Compelling 1-page Cover Letter tailored to survive ~60-75% Editorial Triage"),
            L("每张主图已备齐原始数值 **Source Data** 表格，且与统计检验 100% 一致", "**Source Data** tables prepared for every main figure, 100% synced with text"),
            L("完整填写官方 **Reporting Summary / Editorial Policy Checklist**", "Completed official **Reporting Summary / Editorial Policy Checklist**"),
            L("代码仓库已通过 `audit.py --stage S8` 审计并备好 Zenodo 永久 DOI 方案", "Code repo passed `audit.py --stage S8` with Zenodo permanent DOI planned"),
            L("全员 ORCID、Author Contributions 与 Competing Interests 声明完备", "All ORCIDs, Author Contributions & Competing Interests verified"),
        ]

    elif arch == "ARCHIVAL_JOURNAL":
        is_ieee = "ieee" in fmt.lower() or "IEEE" in venue.get("full_name", "")
        is_tmlr = abbr == "TMLR"
        portal = (
            "OpenReview (`openreview.net`, TMLR rolling open review)"
            if is_tmlr else ("IEEE Author Portal / ScholarOne (`mc.manuscriptcentral.com`)" if is_ieee else "ScholarOne / Editorial Manager")
        )
        tz_note = L(
            "全年滚动投稿（Rolling）；返修倒计时（通常 30–90 天）按期刊投稿系统时区严格计算。",
            "Rolling submission; revision deadlines (typically 30-90 days) follow the editorial portal's timezone.",
        )
        arxiv_policy = L(
            "绝大多数 IEEE/ACM/Elsevier/Springer CS 期刊允许投稿前/审稿期挂 arXiv（须如实声明预印本状态，严禁一稿多投）。",
            "Preprints (arXiv) are generally allowed; disclose cleanly in the Cover Letter and never dual-submit.",
        )
        rebuttal_policy = L(
            "多轮 R&R（Major Revision → Minor Revision → Accept）：须同时提交 **Point-by-Point Response Letter**、**`latexdiff` 标色修订版**与**洁净版 PDF**。",
            "Multi-round R&R (Major -> Minor -> Accept): submit Point-by-Point Response Letter + `latexdiff` marked PDF + clean PDF.",
        )
        milestones_raw = [
            (-70, L("备稿期", "Prep"), L("S0–S2 定题/会议扩写规划与全面调研", "S0-S2 Framing / >=30% Extension & Survey"),
             L(f"运行 `workspace.py --venue {abbr}` 与 `survey.py --snowball`；若为会议论文扩展，必须规划 **≥30% 全新实质技术内容**", f"Run `workspace.py --venue {abbr}` & `survey.py --snowball`; ensure **>=30% new technical content** if extending a conference paper"),
             L("会议转期刊必须明确引用原会议版并在 Intro + Cover Letter 逐条列明 ≥30% 增量！", "Conference extensions MUST cite the prior version and itemize >=30% new content in Cover Letter!")),
            (-35, L("备稿期", "Prep"), L("S3 深度实验、多域泛化与统计完备性", "S3 Deep Multi-Domain Eval & Stats"),
             L("期刊审稿极重全面性：补齐多数据集/长尾评测、超参敏感性、复杂度分析与 `stats.py --delta` 统计显著性", "Ensure journal-grade thoroughness: multi-domain eval, sensitivity, complexity & `stats.py --delta`"),
             L("IEEE Trans 需核对超页费阈值（Overlength Page Charge，常在 10–12 页以上按页收费！）。", "Check IEEE Trans overlength page fees (typically charged above 10-12 pages!).")),
            (-14, L("备稿期", "Prep"), L("S4–S5 官方模板排版与作者简介", "S4-S5 Journal Template & Author Bios"),
             L(f"套用官方模板（{fmt}），备齐作者学术简介（Biography）与高清照片（IEEE Trans）、ORCID 与基金致谢", f"Format in `{fmt}`, prepare author bios & photos (IEEE Trans), ORCIDs & funding statements"),
             L("单盲期刊无须匿名，但须自检 iThenticate/CrossCheck 相似率（总相似率建议 <15%，单源 <3%）。", "Verify similarity via iThenticate/CrossCheck (<15% overall, <3% per source).")),
            (-3, L("冲刺期", "Sprint"), L("S6 全量审计与 Cover Letter 定稿", "S6 Multi-Gate Audit & Cover Letter"),
             L("运行 `audit.py --project . --stage S6` 核查公式-代码-日志一致性与撤稿引用；写好 1 页 Cover Letter 及 3–5 位推荐审稿人", "Run `audit.py --stage S6`; finalize 1-page Cover Letter & 3-5 unbiased suggested reviewers"),
             L("推荐审稿人须选近 3 年在该刊发过相关工作且无近 5 年合作/同机构冲突的学者。", "Suggest active journal authors with zero 5-year collaboration/institutional conflicts.")),
            (0, L("投稿日", "Submit"), L("S7A 系统提交（Submitted → ADM Check）", "S7A Portal Submission (Approve & Submit)"),
             L("上传主 PDF、LaTeX 源码、Cover Letter、全员 ORCID 与合规声明，审阅系统合成 PDF 后点击最终 Approve", "Upload PDF, LaTeX source, Cover Letter & ORCIDs; inspect compiled proof and click Approve & Submit"),
             L("切记完成最后一步 `Approve & Submit`，否则稿件会一直滞留草稿箱！", "Do not stop at Draft—always click final `Approve & Submit`!")),
            (14, L("初审期", "Admin/AE"), L("Admin Check → EIC / AE 分配（1–3 周）", "Admin Check -> EIC / AE Assignment (1-3w)"),
             L("编辑部核查查重、模板、页数与主题匹配度后指派 AE 邀请 2–4 位审稿人", "Editorial office checks similarity/formatting and assigns AE to invite 2-4 reviewers"),
             L("若卡在 `Awaiting Admin Processing` 超 3 周，可礼貌发信给 ADM 咨询。", "If stuck in Admin Processing >3 weeks, send a polite inquiry to the editorial office.")),
            (77, L("审稿期", "Review R1"), L("Round 1 外审结果（通常 8–14 周）", "Round-1 Decision (~8-14 weeks)"),
             L("收到 R1 决定：`Minor` / `Major Revision`（最常见录用通道！）/ `Reject & Resubmit` / `Reject`", "Receive R1 decision: Minor / Major Revision (standard path to acceptance!) / R&R / Reject"),
             L("若 `Under Review` 超过 14–16 周无进展，可向 ADM/AE 发 1 封简短礼貌进度询问。", "Send one concise polite status inquiry if `Under Review` exceeds 14-16 weeks.")),
            (126, L("返修期", "Revision"), L("S7B 提交 R1 返修包（通常给 30–90 天）", "S7B Submit R1 Revision (30-90d window)"),
             L("用 `rebuttal.py` 拆解意见、补完新实验，提交 `Response_Letter.pdf` + `latexdiff` 标色版 + 洁净修订版", "Use `rebuttal.py`, run requested runs, upload Response Letter + `latexdiff` PDF + clean PDF"),
             L("若补实验工期不足，务必在到期前至少 7 天向 AE 礼貌申请延期 2–4 周！", "Request a 2-4 week extension politely >=7 days before expiry if experiments need more time.")),
            (175, L("复审期", "Review R2"), L("Round 2 复审 → Minor Revision / Accept", "Round-2 Review -> Final Accept"),
             L("审稿人验证修改项后给出二审决定（多数期刊经 1 次大修 + 1 次小修录用）", "Referees verify edits (typical archival path: 1 Major + 1 Minor -> Accept)"),
             L("二审切忌无故大幅删改一审已获认可的核心内容。", "Avoid unrequested structural rewrites of already-approved sections in R2.")),
            (196, L("出版期", "Production"), L("S8 终稿源码、版权/OA 协议与 Early Access", "S8 Final Files, eCopyright & Early Access"),
             L("上传最终 LaTeX 源码+矢量图+作者照/简介，签 eCopyright，缴超页费/可选 OA，1–2 周上线 **Early Access (DOI)**", "Upload final source + EPS/PDF figures + bios, sign eCopyright, settle fees -> **Early Access (DOI)**"),
             L("核实基金号与通信作者标识，通过 `audit.py --stage S8` 同步开源代码。", "Verify grant IDs & corresponding author; release clean code via `audit.py --stage S8`.")),
            (217, L("出版期", "Proofs"), L("Galley Proofs 校样（48–72h）→ 正式见刊", "Galley Proofs (48-72h) -> Issue Assignment"),
             L("48–72 小时内逐行核对公式、作者拼写、单位与图表引用（最后纠错机会），随后等待卷期号与 SCI/EI 检索", "Audit galley proofs within 48-72h (last chance to fix typos/math), then await issue & SCI/EI indexing"),
             L("校样阶段严禁增删作者或改动核心实验数据。", "Never add/remove authors or alter empirical results at galley proof stage.")),
        ]
        checklist = [
            L("已备齐 1 页 Cover Letter（会议扩写版已逐条列明 ≥30% 新技术内容并引用原会议版）", "1-page Cover Letter ready (with >=30% delta itemized if extending a conference paper)"),
            L("全员已绑定 ORCID，按模板备好作者简介/照片（IEEE Trans）及准确基金号", "All ORCIDs linked; author bios/photos (IEEE Trans) & exact grant IDs prepared"),
            L("查重预检总相似率 <15%，0 撤稿文献引用", "Similarity pre-check <15% overall; 0 retracted citations"),
            L(f"已核查期刊页数政策与超页费标准（{plim}）", f"Checked journal length policy & overlength page charges ({plim})"),
            L("`audit.py --stage S6` 零阻断错误，且已在投稿系统点击最终 `Approve & Submit`", "`audit.py --stage S6` passed with 0 errors and clicked final `Approve & Submit`"),
            L("返修阶段须打包提交 `Response Letter` + `latexdiff` 标色修订版 + 洁净版", "Prepared R&R package workflow: Response Letter + `latexdiff` PDF + clean PDF"),
        ]

    elif arch == "ZH_JOURNAL":
        portal = L(
            "期刊官方采编系统（玛格泰克 / 勤云 / 腾云系统 — ⚠️ 务必核对官网域名防钓鱼山寨网站！）",
            "Official Chinese Journal Editorial System (verify exact official domain against phishing sites!)",
        )
        tz_note = L(
            "全年滚动投稿（Rolling）；按北京时间计算外审与退修期限（退修通常给 15–45 天）。",
            "Rolling submission (Beijing Time, UTC+8); revision windows typically 15-45 days.",
        )
        arxiv_policy = L(
            "⚠️ 注意：部分中文核心期刊对已公开预印本（arXiv/ChinaXiv）的查重较敏感，投稿前务必核查官网《投稿须知》，严禁一稿多投！",
            "Caution: Check journal rules on arXiv/ChinaXiv before posting (CNKI similarity checks may flag preprints).",
        )
        rebuttal_policy = L(
            "标准流程：编辑部初审（+查重）→ 缴审稿费（部分期刊）→ 2–3 位专家外审 → 主编退修（大修/小修）→《逐条修改说明》+正文标红稿 → 复审 → 终审 → 正式录用函。",
            "Editorial check -> Review fee (some journals) -> 2-3 external reviewers -> Revision (`Response Letter` + red-highlighted edits) -> Final Acceptance Letter.",
        )
        milestones_raw = [
            (-60, L("备稿期", "Prep"), L("S0–S2 定题与中英文深调研", "S0-S2 Topic Framing & Bilingual Survey"),
             L(f"初始化 `workspace.py --venue {abbr} --lang zh --tier ZH`，跑 `survey.py --lang zh --snowball` 兼顾国际顶会与国内 T1 文献", f"Init `workspace.py --venue {abbr} --lang zh --tier ZH` & run `survey.py --lang zh --snowball`"),
             L("中文 T1 期刊（如《计算机学报》《软件学报》）极重数学形式化定义、复杂度/正确性证明与严谨学术中文。", "Chinese T1 journals emphasize formal definitions, complexity/correctness proofs & rigorous academic Chinese.")),
            (-30, L("备稿期", "Prep"), L("S3–S4 实验对比、统计检验与双语高清图", "S3-S4 Experiments & Bilingual Vector Figures"),
             L("完成主流基线与消融实验（`stats.py`），用 `figures.py --lang zh` 生成中英文双语标注矢量图（灰度打印可辨识）", "Complete baselines/ablations (`stats.py`) and grayscale-safe bilingual figures (`figures.py --lang zh`)"),
             L("核对官网 Word/LaTeX 模板：宋体+Times New Roman、**图题与表题均须中英文双语对照**！", "Use official template: SimSun + Times New Roman with **bilingual figure & table captions**!")),
            (-10, L("冲刺期", "Sprint"), L("S5–S6 规范核验、查重预检与保密审查", "S5-S6 GB/T 7714, Similarity & Clearance"),
             L("跑 `audit.py --project . --stage S6` 核查 GB/T 7714-2015 引用（`[J]/[C]`、中文作者 `and` 分隔）与中文去 AI 腔；做知网/维普查重（建议 <10%–12%）", "Run `audit.py --stage S6` for GB/T 7714-2015 & prose checks; pre-check CNKI similarity (<10-12%)"),
             L("备齐：**中图分类号（CLC）**、300–500 字中文摘要 + 英文长摘要、准确基金号、单位《论文保密审查证明》盖章。", "Prepare CLC code, 300-500 char ZH abstract + EN abstract, grant IDs & institutional confidentiality clearance.")),
            (0, L("投稿日", "Submit"), L("S7A 官方采编系统正式投稿", "S7A Submit on Official Editorial Portal"),
             L("在期刊**唯一官方采编系统**上传匿名/实名稿件（按双盲/单盲要求）、保密证明与版权声明，留存稿号", "Upload manuscript, clearance & declarations on the **verified official portal** and record manuscript ID"),
             L("⚠️ 切勿通过搜索引擎广告进入山寨/代投钓鱼网站！", "Never click search-ad lookalike sites—verify the exact official journal domain!")),
            (14, L("初审期", "Pre-Check"), L("编辑部初审 + 学术不端检测（+ 审稿费）", "Editorial Check + Similarity (+ Review Fee)"),
             L("编辑部核查格式、主题与复制比；若需缴审稿费（约 100–300 元），收到通知后须及时缴费才送外审", "Editorial format/plagiarism screen; pay review fee promptly (if required) to trigger external review"),
             L("未按时缴审稿费会导致稿件自动退稿或长期停滞。", "Delayed review-fee payment stalls or auto-rejects the manuscript.")),
            (75, L("外审期", "Peer Review"), L("同行专家外审（通常 1.5–4 个月）", "External Peer Review (1.5-4 months)"),
             L("2–3 位国内同行专家评审（T1 期刊常需 2–4 个月），可在系统跟踪“外审中 / 外审已回”状态", "2-3 domestic expert reviewers evaluate technical rigor (T1 typically 2-4 months)"),
             L("超 3 个月无动静先看官网审稿周期说明，再通过站内信/办公电话礼貌咨询责编。", "If >3 months without updates, politely contact the managing editor via portal message.")),
            (105, L("返修期", "Revision"), L("S7B 主编退修 → 返修攻坚（15–45 天）", "S7B Revision Window (15-45 days)"),
             L("用 `rebuttal.py` 拆解意见，逐条撰写《修改说明》（附新实验表与修改前后对照），正文修订处**标红/蓝**并上传", "Use `rebuttal.py` to write itemized Chinese Response Letter + red-highlighted revised manuscript"),
             L("国内期刊极重修改态度与细节规范：每一条哪怕微小的符号/文献意见都须逐一明确回应！", "Address every single minor notation/citation remark explicitly with before/after quotes!")),
            (145, L("终审期", "Final Accept"), L("复审 → 主编终审 → 正式录用通知函", "Re-Review -> Final Acceptance Letter"),
             L("通过复审与编委终审后获发《正式录用通知书》（可用于硕博毕业、奖学金与基金结题证明）", "Receive official Acceptance Letter (valid for graduation & grant milestones)"),
             L("核对全部作者姓名、排序、单位与基金号——录用后原则上**严禁增删或调换作者**！", "Verify all authors, order, affiliations & grant IDs—changes are forbidden after acceptance!")),
            (175, L("出版期", "Proofs/APC"), L("S8 版权转让协议、版面费与清样校对", "S8 Copyright, Page Charge & Galley Proofs"),
             L("寄回/上传全体作者签字盖章《版权转让协议》，按发票缴版面费，认真完成 1–2 次 **PDF 清样校对**", "Submit signed Copyright Agreement, settle page charges & carefully audit 1-2 rounds of PDF galley proofs"),
             L("清样重点核查：公式上下标、标点、图表清晰度、中英文拼音、基金号与通信作者邮箱。", "Inspect math subscripts, figure crispness, author pinyin, grant IDs & corresponding email.")),
            (215, L("见刊期", "Publish"), L("知网（CNKI）网络首发 → 正式排期见刊", "CNKI Online-First (DOI) -> Print Issue"),
             L("终校后通常 1–3 个月内实现 **CNKI 网络首发（优先出版，带正式 DOI，等同见刊）**，随后进入纸质卷期排期（3–12 个月）", "CNKI Online-First with official DOI (~1-3 mo post-proofs), followed by print issue assignment (3-12 mo)"),
             L("可运行 `workspace.py --dir . --disseminate` 同步输出中文学术汇报与技术解读。", "Generate Chinese talk slides & dissemination summaries via `workspace.py --disseminate`.")),
        ]
        checklist = [
            L("已确认访问的是该期刊**唯一官方采编系统**（非广告/代理/钓鱼网站）", "Verified the exact official journal editorial domain (zero phishing risk)"),
            L("参考文献严格遵循 **GB/T 7714-2015** 顺序编码制（含 `[J]/[C]/[EB/OL]`，BibTeX 中文作者用 `and` 分隔）", "References follow **GB/T 7714-2015** (with `[J]/[C]` codes and `and` author separators)"),
            L("已配齐**中英文双语**标题、摘要（中文 300–500 字）、关键词、全部图题与表题及中图分类号（CLC）", "Complete bilingual title, abstract, keywords, figure/table captions & CLC code"),
            L("已完成查重预检（总文字复制比建议 <10%–12%），0 撤稿引用，0 敏感涉密内容", "CNKI/VIP similarity pre-check <10-12%; 0 retracted cites; 0 confidential leaks"),
            L("已按所在单位要求提前办妥《论文保密审查证明》或作者授权签字", "Obtained institutional confidentiality clearance / signed author forms"),
            L("已确认单/双盲要求与审稿费/版面费流程，且锁定作者名单（录用后不可增删）", "Confirmed blind policy, review/page fee workflow & final locked author list"),
        ]

    elif arch == "PREPRINT_ARXIV":
        portal = "arXiv (`arxiv.org/submit`)"
        tz_note = L(
            "工作日 14:00 美东时间（ET）前提交，通常当日 20:00 ET 公告（北京时间次日 08:00/09:00）；周五 14:00 ET 后顺延至周一晚公告。",
            "Submit before 14:00 US ET (Mon-Fri) for announcement at 20:00 ET; post-Fri 14:00 ET announces Monday night.",
        )
        arxiv_policy = L(
            "⚠️ 挂 arXiv 前务必先核对目标投稿会议/期刊的匿名期规则（尤其是 ACL/ARR 与部分中文核心期刊！）",
            "Check your target venue's anonymity policy (especially ACL/ARR) BEFORE posting to arXiv!",
        )
        rebuttal_policy = L(
            "非同行评审预印本，经学科 Moderator 审核；随时可发 `v2/v3` 修订版更新实验或同步录用信息。",
            "Moderated preprint (no formal peer review); update anytime via v2/v3 revisions.",
        )
        milestones_raw = [
            (-14, L("准备期", "Prep"), L("Endorsement 背书资格检查", "arXiv Endorsement Check"),
             L("首次向 `cs.*` 提交须具备资格学者背书（提前 1–2 周申请以免延误发布）", "First-time `cs.*` submitters need an endorser—request 1-2 weeks ahead"),
             L("先核对目标顶会匿名期规则（如 ACL/ARR）再决定是否公开挂网！", "Confirm target venue anonymity rules before releasing publicly!")),
            (-3, L("冲刺期", "Sprint"), L("S6 完整性审计与源码清洗", "S6 Audit & Source Cleaning"),
             L("运行 `audit.py --project . --stage S6` 清理全部 `[TODO]`、撤稿引用与敏感 `%` 注释，打包纯净 `.tex + .bbl + figures/`", "Run `audit.py --stage S6`, strip all private `%` comments & bundle clean `.tex + .bbl + figures/`"),
             L("⚠️ **务必删光 `.tex` 中的吐槽/私密 `%` 注释**——arXiv 会向全世界公开你的原始 LaTeX 源码！", "Strip ALL private `%` comments—arXiv publicly exposes your raw LaTeX source bundle!")),
            (-1, L("验证期", "Verify"), L("TeX Live 编译打包核验", "TeX Live Bundle Verification"),
             L("压缩包必须包含编译好的 `.bbl` 文件（arXiv 默认不跑 BibTeX！），删除无用大文件与临时缓存", "Include precompiled `.bbl` (arXiv does not run BibTeX!) and drop unused caches"),
             L("中文/XeLaTeX 稿件须核查 `00README.XXX` 与当前编译器支持。", "Verify `00README.XXX` compiler directives if using XeLaTeX.")),
            (0, L("发布日", "Submit"), L("提交 arXiv（卡准 14:00 ET 截点）", "Submit to arXiv (14:00 ET Cutoff)"),
             L("选定主类（如 `cs.LG`/`cs.CL`/`cs.CR`/`cs.OS`）与许可（CC BY 4.0 等），确认在线编译 PDF 预览无误后提交", "Choose primary `cs.*` category & license, inspect online compiled PDF & finalize"),
             L("想获周一黄金浏览曝光，通常选周五 14:00 ET 后至周一 14:00 ET 前提交。", "Submitting between Fri >14:00 ET and Mon <14:00 ET targets Monday's announcement wave.")),
            (2, L("传播期", "Announce"), L("分配 arXiv ID 与社区同步", "arXiv ID Live & Sync"),
             L("获取 `arXiv:26XX.XXXXX` 编号并关联 GitHub/HuggingFace；后续顶会录用后更新 `v2` 与 `Comments`", "Link `arXiv` ID to code repos; update `v2` and `Comments` upon venue acceptance"),
             L("若发现严重笔误，可在公告截点前替换（不涨版本号）或发 `v2` 修正。", "Fix critical typos before the cutoff to avoid bumping version numbers.")),
        ]
        checklist = [
            L("已确认目标会议/期刊匿名期政策，挂 arXiv 不会引发违规 Desk-Reject", "Confirmed target venue anonymity policy allows arXiv"),
            L("首次提交者已提前获批 `cs.*` Endorsement 背书", "Obtained `cs.*` endorsement (if first-time submitter)"),
            L("已彻底清除 `.tex` 源码中全部私密/吐槽 `%` 注释（arXiv 公开源码！）", "Stripped all private `%` comments from `.tex` source"),
            L("上传包已含预编译 `.bbl` 且所有图片均为相对路径", "Included compiled `.bbl` and relative figure paths"),
            L("`audit.py --stage S6` 零 `[TODO]` 与零撤稿引用", "`audit.py --stage S6` passed with 0 `[TODO]` & 0 retracted cites"),
        ]

    else:  # WORKSHOP_SHORT
        portal = L("OpenReview / HotCRP（依附主会 Workshop 官网）", "OpenReview / HotCRP (via parent conference workshop site)")
        tz_note = L(
            "AoE (UTC-12) = 北京时间次日 19:59；Workshop 通常晚于主会 2–3 个月截稿。",
            "AoE (UTC-12); workshops typically fall 2-3 months after the parent conference deadline.",
        )
        arxiv_policy = L(
            "绝大多数 Workshop 属 Non-Archival（不占正式出版名额），允许挂 arXiv 且录用后仍可扩展为完整顶会/顶刊论文！",
            "Most workshops are non-archival—accepted work can still be extended for main conferences/journals!",
        )
        rebuttal_policy = L(
            "通常无 Rebuttal、3–5 周快审直出结果，极适合早期想法验证、负结果或主会落选快速曝光。",
            "Fast 3-5 week turnaround with no/minimal rebuttal; ideal for early validation & community feedback.",
        )
        milestones_raw = [
            (-42, L("备稿期", "Prep"), L("S0–S3 聚焦核心洞见与决定性试点实验", "S0-S3 Core Insight & Pilot Eval"),
             L(f"用 `workspace.py --venue {abbr} --tier 0` 初始化，聚焦 1 个锋利假设与决定性实验图/表", f"Init `workspace.py --venue {abbr} --tier 0`; focus on 1 sharp hypothesis & decisive plot"),
             L("核实该 Workshop 是否为 **Non-Archival**（保护未来投主会完整版的资格！）。", "Confirm **Non-Archival** status so you preserve main-conference submission rights!")),
            (-14, L("备稿期", "Prep"), L("S4–S5 精炼 4 页短文排版", "S4-S5 Tight 4-Page Draft"),
             L("套用主会 Workshop 模板（常见 4 页正文 + 无限文献/附录），提炼高密度核心图表", "Draft tight 4-page paper in official template with high-density core visuals"),
             L("4 页短文忌长篇背景铺垫：第 1 页直奔痛点、核心机制与主结果！", "Skip long background—put tension, mechanism, and headline result on Page 1!")),
            (-2, L("冲刺期", "Sprint"), L("S6 快速门禁与匿名性核验", "S6 Fast Audit & Blind Check"),
             L("运行 `audit.py --project . --stage S6 --anonymity`，确保零超页、零断链与双盲干净", "Run `audit.py --stage S6 --anonymity` for 0 overflow & 0 blind leaks"),
             L("核查简短伦理或复现说明要求。", "Check short ethics/reproducibility notes.")),
            (0, L("硬截稿", "Hard DDL"), L("S7A Workshop 论文提交（AoE）", "S7A Workshop Submission (AoE)"),
             L("上传双盲短文 PDF（及可选匿名代码链接）", "Upload blind short PDF (and optional anonymous repo)"),
             L("虽多无 Abstract DDL，仍建议提前 6 小时上传防网络波动。", "Upload >=6h early to avoid portal timeouts.")),
            (28, L("决策期", "Decision"), L("录用结果公布（~3–5 周）", "Decision (~3-5 weeks)"),
             L("收到录用通知后准备终稿与 Poster/Spotlight；收集专家意见规划主会完整版扩写", "Prepare camera-ready & spotlight; fold workshop feedback into full Tier-A/S roadmap"),
             L("善用 Workshop 小圈子深度讨论，打磨下一篇顶会长文！", "Leverage focused workshop Q&A to sharpen your follow-up full conference paper.")),
            (49, L("终稿期", "Camera-Ready"), L("S8 Camera-Ready 与现场海报", "S8 Camera-Ready & Spotlight"),
             L("上传去匿名终稿，运行 `workspace.py --dir . --disseminate --minutes 5` 生成 5 分钟讲稿与海报规范", "Upload camera-ready & run `workspace.py --dir . --disseminate --minutes 5`"),
             L("提前确认 Workshop 单日注册与签证。", "Confirm workshop-day registration & visa early.")),
        ]
        checklist = [
            L("已确认 Workshop 的 **Archival vs. Non-Archival** 属性（保护后续投主会权利）", "Confirmed **Archival vs. Non-Archival** policy"),
            L("正文页数严格符合 4 页（或官网指定）上限，无版式篡改", "Strict compliance with 4-page (or official CFP) limit"),
            L("`audit.py --stage S6 --anonymity` 通过（0 `[TODO]`、0 匿名泄密、0 撤稿引用）", "`audit.py --stage S6 --anonymity` passed with 0 errors"),
            L("已规划好 Workshop 反馈后向主会/顶刊升级的实验路线", "Planned follow-up expansion path to a full main-venue paper"),
        ]

    milestones: List[Dict[str, Any]] = []
    for off, phase, stage, deliv, pitfall in milestones_raw:
        dt_iso = (anchor + datetime.timedelta(days=off)).isoformat() if anchor else None
        milestones.append(
            {
                "offset_days": off,
                "date": dt_iso,
                "time_label": _fmt_offset_label(anchor, off, lang),
                "phase": phase,
                "stage": stage,
                "deliverables": deliv,
                "pitfalls": pitfall,
            }
        )

    sprint_warning = ""
    if anchor is not None:
        days_left = (anchor - datetime.date.today()).days
        if days_left < 0:
            sprint_warning = L(
                f"所输入截稿日 `{anchor.isoformat()}` 已早于当前日期（过去 {abs(days_left)} 天），请核对最新一届官方 CFP 日期。",
                f"Provided deadline `{anchor.isoformat()}` is {abs(days_left)} day(s) in the past; verify the next cycle's official CFP.",
            )
        elif days_left < 28:
            sprint_warning = L(
                f"距目标截稿日仅剩 **{days_left} 天**（极限冲刺窗口）：建议立刻冻结主实验，优先锁定核心主表+消融并提前 48h 过 `audit.py --anonymity`。",
                f"Only **{days_left} day(s)** left (sprint window): freeze primary runs now and pass `audit.py --anonymity` 48h early.",
            )

    return {
        "venue": {k: v for k, v in venue.items() if not k.startswith("_")},
        "in_curated_db": bool(venue.get("_in_db", True)),
        "archetype": arch,
        "deadline": anchor.isoformat() if anchor else None,
        "sprint_warning": sprint_warning,
        "portal": portal,
        "timezone_note": tz_note,
        "arxiv_policy": arxiv_policy,
        "rebuttal_policy": rebuttal_policy,
        "milestones": milestones,
        "preflight_checklist": checklist,
    }


def render_submission_timeline_md(data: Dict[str, Any], lang: str = "zh") -> str:
    v = data["venue"]
    is_zh = lang == "zh"
    abbr = v["abbr"]
    sf = v.get("subfield", "AI")
    tier = v.get("tier", "A")
    ddl = data.get("deadline")
    ddl_arg = f" --deadline {ddl}" if ddl else ""
    anon_arg = " --anonymity" if v.get("double_blind") else ""

    if is_zh:
        lines = [
            f"# 全周期投稿作战图：{v['full_name']} (`{abbr}`)",
            "",
            "> **官方 CFP 实时核验规则**：本表基于 274 会刊库（核验至 2026-12）与真实 CS 投稿制度生成完整周期倒排与避坑清单；正式立项前请务必联网核对 **当年官方 CFP 网页** 的精确截稿时刻、模板更新、Checklist 及所在单位认定目录。",
            "",
        ]
        if data.get("sprint_warning"):
            lines.extend([f"> ⚠️ **工期预警**：{data['sprint_warning']}", ""])
        lines.extend(
            [
                "## 1. 会刊核心档案与真实投稿制度",
                f"- **会刊名称与梯队**：{v['full_name']} (`{abbr}`) · `Tier {tier}` · CCF `{v['ccf']}` · CORE `{v['core']}` · 分区 `{v['cas_jcr']}`",
                f"- **类型与评审制**：`{v['type']}` · `{'双盲评审 (Double-Blind)' if v.get('double_blind') else '单盲/非匿名 (Single-Blind)'}` · 参考录用率 `{v.get('accept_rate', 'N/A')}`",
                f"- **版式与页数**：`{v['format']}` · `{v['page_limit']}` · 常年截稿/周期 `{v['typical_months']}` · 审稿周期 `{v['turnaround']}`",
                f"- **目标截稿基准**：`{ddl}`（已按精确日历倒排）" if ddl else "- **目标截稿基准**：相对倒排（传入 `--deadline YYYY-MM-DD` 即可自动换算全部精确日期）",
                f"- **投稿系统（Portal）**：{data['portal']}",
                f"- **时区换算提醒**：{data['timezone_note']}",
                f"- **arXiv 与匿名期政策**：{data['arxiv_policy']}",
                f"- **审稿 / Rebuttal / 返修机制**：{data['rebuttal_policy']}",
                f"- **专属备注**：{v.get('notes', '')}",
                "",
                "## 2. 从零到一至见刊全流程时间轴（`S0 → S8`）",
                "| 时间节点 | 周期阶段 | 阶段与里程碑 | 核心完成事项与 Skill 命令 | 关键注意事项与避坑提醒 |",
                "| :--- | :---: | :--- | :--- | :--- |",
            ]
        )
        for m in data["milestones"]:
            lines.append(f"| {m['time_label']} | `{m['phase']}` | **{m['stage']}** | {m['deliverables']} | {m['pitfalls']} |")
        lines.extend(["", "## 3. 投稿前「零 Desk-Reject」硬核核对清单"])
        for item in data["preflight_checklist"]:
            lines.append(f"- [ ] {item}")
        lang_arg = " --lang zh" if v.get("lang") == "zh" else ""
        lines.extend(
            [
                "",
                "## 4. 一键启动从 0 到 1 全流程命令",
                "```bash",
                "# 1. 初始化该会刊专属工作区（自动写入 work_plan.md + submission_timeline.md + 模板骨架）",
                f"python scripts/workspace.py --dir ./paper-{abbr.lower()} --title \"Your Paper Title\" --subfield {sf} --tier {tier} --venue {abbr}{ddl_arg}{lang_arg}",
                "# 2. 广度+深度文献调研与 2-Hop 引文追踪",
                f"python scripts/survey.py --topic \"Your Topic\" --subfield {sf} --snowball --lang zh --out-dir ./paper-{abbr.lower()}/literature",
                "# 3. 投稿前全量硬核门禁审计（双盲+撤稿+表格+图片几何+LaTeX日志页数）",
                f"python scripts/audit.py --project ./paper-{abbr.lower()} --stage S6{anon_arg}",
                "# 4. 查看同方向拒稿转投级联与期刊扩写清单",
                f"python scripts/venues.py --subfield {sf} --tier {tier} --cascade",
                "```",
            ]
        )
        return "\n".join(lines)

    lines = [
        f"# Complete Submission Lifecycle & Countdown: {v['full_name']} (`{abbr}`)",
        "",
        "> **Live Official CFP Verification Rule**: Always verify the exact current-year CFP dates, page limits, checklists, and institutional lists on the official venue website before locking final deadlines.",
        "",
    ]
    if data.get("sprint_warning"):
        lines.extend([f"> ⚠️ **Schedule Alert**: {data['sprint_warning']}", ""])
    lines.extend(
        [
            "## 1. Venue Profile & Real-World Submission Policies",
            f"- **Venue & Prestige**: {v['full_name']} (`{abbr}`) · `Tier {tier}` · CCF `{v['ccf']}` · CORE `{v['core']}` · `{v['cas_jcr']}`",
            f"- **Type & Review**: `{v['type']}` · `{'Double-Blind' if v.get('double_blind') else 'Single-Blind'}` · Typical Accept Rate `{v.get('accept_rate', 'N/A')}`",
            f"- **Format & Limits**: `{v['format']}` · `{v['page_limit']}` · Typical Window `{v['typical_months']}` · Turnaround `{v['turnaround']}`",
            f"- **Anchor Deadline**: `{ddl}` (exact calendar dates computed)" if ddl else "- **Anchor Deadline**: Relative (`T-12w -> T+24w`; pass `--deadline YYYY-MM-DD` for exact dates)",
            f"- **Submission Portal**: {data['portal']}",
            f"- **Timezone Guardrail**: {data['timezone_note']}",
            f"- **arXiv & Anonymity Policy**: {data['arxiv_policy']}",
            f"- **Review / Rebuttal / R&R Flow**: {data['rebuttal_policy']}",
            f"- **Venue Notes**: {v.get('notes', '')}",
            "",
            "## 2. End-to-End Chronological Roadmap (`S0 -> S8`)",
            "| Timeline | Phase | Stage & Milestone | Core Deliverables & Skill Commands | Critical Pitfalls & Reminders |",
            "| :--- | :---: | :--- | :--- | :--- |",
        ]
    )
    for m in data["milestones"]:
        lines.append(f"| {m['time_label']} | `{m['phase']}` | **{m['stage']}** | {m['deliverables']} | {m['pitfalls']} |")
    lines.extend(["", "## 3. Zero-Desk-Reject Pre-Flight Checklist"])
    for item in data["preflight_checklist"]:
        lines.append(f"- [ ] {item}")
    lines.extend(
        [
            "",
            "## 4. One-Click Zero-to-One Launch Commands",
            "```bash",
            f"python scripts/workspace.py --dir ./paper-{abbr.lower()} --title \"Your Paper Title\" --subfield {sf} --tier {tier} --venue {abbr}{ddl_arg}",
            f"python scripts/survey.py --topic \"Your Topic\" --subfield {sf} --snowball --lang en --out-dir ./paper-{abbr.lower()}/literature",
            f"python scripts/audit.py --project ./paper-{abbr.lower()} --stage S6{anon_arg}",
            f"python scripts/venues.py --subfield {sf} --tier {tier} --cascade",
            "```",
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
    parser.add_argument("--venue", default="", help="Target venue abbr or name (e.g., NeurIPS, OSDI, TPAMI, 计算机学报) for --timeline")
    parser.add_argument("--timeline", action="store_true", help="Generate complete end-to-end submission lifecycle, milestones, pitfalls & checklist")
    parser.add_argument("--deadline", default="", help="Optional exact submission deadline YYYY-MM-DD for calendar countdown in --timeline")
    parser.add_argument("--out", "-o", type=Path, default=None, help="Optional output markdown/json file path for --timeline")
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

    if args.timeline or args.venue:
        q = args.venue or args.keyword
        if not q:
            print("ERROR: --venue <name> is required with --timeline (e.g., --venue NeurIPS --timeline).", file=sys.stderr)
            return 2
        v_rec = resolve_venue(venues, q, fallback_type=args.vtype if args.vtype != "both" else "conference", fallback_lang=args.lang or "en")
        eff_lang = args.lang or ("zh" if (v_rec.get("lang") == "zh" or re.search(r"[\u4e00-\u9fff]", q)) else "en")
        try:
            tl_data = build_submission_timeline_data(v_rec, deadline_str=args.deadline, lang=eff_lang)
        except ValueError as e:
            print(f"ERROR: Invalid --deadline date '{args.deadline}' (expected YYYY-MM-DD): {e}", file=sys.stderr)
            return 2
        output_text = json.dumps(tl_data, indent=2, ensure_ascii=False) if args.as_json else render_submission_timeline_md(tl_data, lang=eff_lang)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(output_text + "\n", encoding="utf-8")
        print(output_text)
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

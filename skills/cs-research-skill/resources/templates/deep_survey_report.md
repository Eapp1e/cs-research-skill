# Broad & Deep CS Literature Survey Report Template

> Produced by combining `scripts/deep_paper_survey.py` (real-API multi-source harvest + 272-venue CCF/Tier tagging + 2-hop snowballing) with Agent Deep-Read Synthesis (`references/09-broad-deep-paper-survey.md`). Every citation carries explicit provenance (`[VERIFIED-ABSTRACT]` / `[VERIFIED-FULLTEXT]`).

## 1. Executive Summary & PRISMA Search Protocol
- **Research Direction / Topic (Verbatim)**: `...`
- **CS Subfield & Scope**: `[SYS | NET | SEC | SEPL | DBDM | THEORY | GM | AI | HCI | CROSS]`
- **Sources & Date Cutoff**: OpenAlex + arXiv (`cs.*`) + Crossref (+ Semantic Scholar / CNKI if applicable) · Cutoff: `YYYY-MM-DD`
- **PRISMA Funnel**: Raw `N` → Deduplicated `N` → Screened Out `N` → Included Broad Pool `N` (+ `N` via 2-Hop Snowballing) → Deep Dossiers `K`

## 2. Quantitative Field Landscape
- Publication Timeline (yearly growth velocity)
- Venue Prestige Breakdown (`Tier S / A / B / C / ZH / 0` matched against `cs_venues_db.json`)
- Dominant Benchmarks, Datasets & Evaluation Metrics

## 3. Broad Literature Catalog (Ranked by Impact, Velocity & Venue Prestige)
| # | Bib Key | Year | Venue (Tier/CCF) | Cites | Role | MECE Cluster | Title |
| ---: | :--- | :---: | :--- | ---: | :--- | :--- | :--- |

## 4. Deep Paper Dossiers (Top 10–15 Pivotal Works)
For each pivotal work (Seminal Pillars + 2024–2026 Frontier SOTA + Surveys):
- **Metadata & Provenance**: Authors, Year, Venue/Tier, Citations, DOI/arXiv ID, `[VERIFIED-ABSTRACT | VERIFIED-FULLTEXT]`
- **Research Tension & Core Insight**
- **Technical Mechanism & Differentiation**
- **Verified Evaluation Regime & Headline Metrics**
- **Assumptions, Failure Modes & Evolutionary Lineage**

## 5. MECE Taxonomy, Evolutionary Tree & Positioning Comparison Matrix
- 3–5 Mutually Exclusive, Collectively Exhaustive technical paradigms
- Cross-paper structured comparison matrix (Mechanism × Assumption × Trade-off × Unresolved Gap)
- **Open Contradictions & Debates** across the literature

## 6. Actionable Research Gaps & Publishable CS Paper Directions
For each of 3–5 prioritized directions:
1. **Concrete Gap & Supporting Citations**
2. **Core Idea Sketch & 48-Hour Falsification Kill Test (`H1` vs `H0`)**
3. **5-Dim Evaluation & Recommended Archetype (`L1–L8`)**
4. **Calibrated Venue Ladder** (`Stretch Tier S/A` → `Target Tier A/B` → `Backup Tier C/ZH`)

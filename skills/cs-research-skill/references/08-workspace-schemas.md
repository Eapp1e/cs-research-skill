# 08 · Persistent Workspace Layout & Handoff Schemas

Adopted from `OpenNSWM-Lab/FAROS`, `WUBING2023/PaperSpine`, `WenyuChiou/ai-research-skills`, and `jin-s13/ai-research-writing-skill`. Storing all artifacts on disk ensures zero context loss across multi-week research sessions and lets deterministic Python validators audit every stage.

---

## 1. Standard Paper Project Directory Tree

Initialize cleanly with:
```bash
python scripts/init_paper_workspace.py --dir ./my-cs-paper --title "Paper Title" --subfield AI --tier A --archetype L1 --lang en
```

Produces:
```text
<paper-project>/
├── paper_state.json                 # Single source of truth for stage, venue, gates & revision history
├── research_contract.md             # Human-signed problem, claims, falsification pilot & target venues (GATE 1)
├── idea_card.md                     # Verbatim user query + 5-dim score + novelty delta + kill test
├── paper_story.md                   # 1-sentence claim, tension, handle, headline numbers
├── claim_evidence_map.md            # 1-to-1 Claim <-> Evidence traceability matrix
├── literature/
│   ├── search_protocol.md           # Databases queried, query strings, cutoff date, inclusion rules
│   ├── evidence_ledger.json         # Verified papers with L1/L2/L3 audit status & exact claim anchors
│   └── positioning.md               # MECE taxonomy & structured competitor comparison table
├── experiments/
│   ├── protocol.md                  # Baselines, datasets, ablations, resource units, statistical tests
│   ├── audit_report.md              # 4-layer experiment integrity audit report (GATE 2)
│   └── results/                     # Immutable raw JSON/CSV experiment logs (never hand-edited)
├── figures/
│   ├── figure_plan.md               # Strategic role, chart type, physical dimensions & caption drafts
│   ├── plot_*.py                    # Reproducible plotting scripts reading experiments/results/
│   └── out/                         # Vector PDF/SVG + 300-600 DPI PNG + grayscale QA previews
├── paper/
│   ├── main.tex                     # Master LaTeX entry (or manuscript.md for Word/Typst workflows)
│   ├── sections/                    # Modular section files (01_intro.tex .. 06_conclusion.tex)
│   ├── tables/                      # Generated LaTeX booktabs tables
│   └── refs.bib                     # DBLP/Crossref-verified BibTeX bibliography
├── reviews/
│   ├── audit_bundle.md              # Output of deterministic checker scripts + 7-mode & 7-check audits
│   ├── panel_review.md              # 5-seat adversarial peer review + AC Meta-Review + P0/P1/P2 roadmap
│   └── citation_audit.json          # Per-key L1/L2/L3 citation verification ledger
├── submission/
│   ├── cover_letter.md              # Journal/Nature cover letter (if applicable)
│   ├── anonymity_check.md           # Double-blind verification receipt
│   └── build_notes.md               # Exact LaTeX compile command, font check & page count
└── rebuttal/
    ├── reviews_raw.md               # Verbatim external reviewer comments
    └── rebuttal_matrix.md           # Mindset X -> Strategy Y -> Per-concern responses & diff log
```

---

## 2. Core JSON Schemas

### `paper_state.json`
```json
{
  "schema_version": "1.0",
  "project_title": "Working Paper Title",
  "created_at": "2026-12-05",
  "cs_subfield": "AI",
  "paper_archetype": "L1",
  "language": "en",
  "venue_plan": {
    "primary": {"name": "ICLR", "tier": "A", "type": "conference", "double_blind": true},
    "stretch": {"name": "NeurIPS", "tier": "S", "type": "conference", "double_blind": true},
    "backup": {"name": "EMNLP", "tier": "B", "type": "conference", "double_blind": true}
  },
  "current_stage": "S0",
  "gates_approved": {
    "gate_1_research_contract": false,
    "gate_2_experiment_integrity": false,
    "gate_3_draft_complete": false,
    "gate_4_pre_submission_audit": false,
    "gate_5_submission_or_rebuttal": false
  },
  "review_rounds_completed": 0,
  "history": []
}
```

### `literature/evidence_ledger.json`
```json
{
  "schema_version": "1.0",
  "search_cutoff": "2026-12-05",
  "entries": [
    {
      "bib_key": "vaswani2017attention",
      "title": "Attention Is All You Need",
      "authors": ["Ashish Vaswani", "..."],
      "year": 2017,
      "venue": "NeurIPS",
      "doi_or_arxiv": "1706.03762",
      "l1_exists": true,
      "l2_metadata_verified": true,
      "l3_verified_claims": [
        "Introduces scaled dot-product self-attention replacing recurrence in seq2seq translation."
      ],
      "scope_caveats": "Evaluated on WMT 2014 EN-DE and EN-FR translation benchmarks.",
      "taxonomy_cluster": "Core Architecture"
    }
  ]
}
```

# 06 · Stage 6: Multi-Gate Integrity Audit & 5-Seat Adversarial Peer Review

Distilled from `Imbad0202/academic-research-skills` (7-Mode Failure Gate, L3 Citation Audit, 5-Seat Panel), `wanshuiyin/Auto-claude-code-research-in-sleep` (ARIS Bottom-Up Audit & Stop Conditions), `fcakyon/labrat` (7-Check Paper Audit), and `Ar9av/PaperOrchestra`.

---

## 1. Gate A — Deterministic Automated Script Suite (Run First!)

Before spending LLM judgment, run the unified gate runner (or invoke the 3 specialized validators individually) and record outputs into `reviews/audit_bundle.md`:

```bash
# One-command unified readiness gate (runs prose/refs/anonymity + BibTeX + claim/log/code sync)
python scripts/paper_gate_runner.py --project . --anonymity

# Or run specialized tools individually:
python scripts/draft_quality_checker.py paper/ --lang auto --anonymity
python scripts/draft_quality_checker.py paper/ --reverse-outline
python scripts/bib_citation_auditor.py paper/ --bib paper/refs.bib --extract-contexts --online
python scripts/claim_evidence_validator.py --map claim_evidence_map.md --paper paper/ --results experiments/results/ --code code/
```

Any **ERROR-level** finding (leftover `[TODO]`/`\TODO{}`, undefined `\cite{}`, untraced number mismatch, double-blind identity leak) is a **hard submission blocker**.

---

## 2. Gate B — The 7-Mode AI Research Failure Gate

Based on Lu et al. (2026, *Nature* 651) and `academic-research-skills` integrity standards. Audit every paper explicitly against all 7 modes:

| Mode | Failure Pattern | Concrete Verification Question | Pass / Block |
| :--- | :--- | :--- | :--- |
| **F1. Implementation Bug** | Silent bug in training/eval loop invalidating headline gain | Did we inspect core loss, metric calculation, train/test split, and data loader directly? | Blocking |
| **F2. Hallucinated / Stale Results** | Numbers in text/tables don't match final log files | Do 100% of main-table cells and text claims match `experiments/results/`? | Blocking |
| **F3. Shortcut Reliance** | Gain comes from dataset artifact, prompt hack, or unfair compute | Are compute, data, and tuning budgets matched against baselines? | Blocking |
| **F4. Bug-as-Insight Reframing** | Rationalizing anomalous/broken behavior as a "discovery" | Have surprising observations been verified with negative controls & code checks? | Blocking |
| **F5. Methodology Fabrication** | Paper describes idealized math/steps absent from actual code | Do equations, algorithm boxes, and hyperparameters match actual code 1-to-1? | Blocking |
| **F6. Frame-Lock** | Clinging to original hypothesis after evidence contradicts it | Does the paper story honestly reflect what the experiments actually proved? | Blocking |
| **F7. Citation Hallucination (L1–L3)** | Fake citation, outdated arXiv record, or wrong-context claim | Did every `\cite{}` pass Existence + Metadata + Claim Faithfulness? | Blocking |

---

## 3. Gate C — The 7-Check Paper-vs-Code Audit (`labrat` Standard)

Execute independently across the full manuscript and codebase:
1. **Numbers Audit**: Trace every number (dataset counts, metrics, speedups, percentages, table cells, rounding consistency across Abstract / Text / Tables / Figures) to its raw file. Watch for `%` vs percentage-point (`pp`) confusion!
2. **Terminology & Notation Audit**: Extract all defined terms and math symbols from §Method; verify zero synonym drift, zero undefined symbols, and zero symbol overloading ($N$ meaning two things).
3. **Code vs. Paper Audit**: Compare algorithm steps, architecture layers, loss terms, hyperparameters, API model versions/dates, and edge-case handling against actual source files.
4. **Formulas vs. Code Audit**: Map every equation line-by-line to code—check summation bounds, normalization denominators ($1/N$ vs $1/(N-1)$), `mean` vs `sum` reductions, gradient stops (`detach`/`no_grad`), and numerical stability epsilons.
5. **3-Layer Citation Verification**:
   - **L1 Existence**: Verify DOI / arXiv ID / DBLP record actually resolves.
   - **L2 Metadata Currency**: Catch arXiv preprints that were later accepted to CVPR/ICML/NeurIPS/ICSE/etc.; check exact author order, title drift (v1 vs v3), and year consistency.
   - **L3 Claim Faithfulness**: Inspect the cited paper's actual abstract/text to verify it *actually supports* the citing sentence (e.g., do not cite a paper to claim limitation $X$ when it argued the opposite!).
6. **Anonymity / Double-Blind Audit** (for double-blind venues): Scan `.tex`, `.bib`, figure metadata, GitHub URLs, local usernames/paths (`/Users/alice/...`), funding grants, acknowledgments, and self-citation phrasing (*"In our previous work [5]"* → *"Prior work [5]"*).
7. **Reproducibility & Ethics Check**: Verify hardware/OS specs, random seeds, dataset licenses, IRB/responsible disclosure (if SEC/HCI), and venue-mandated checklists (NeurIPS/AAAI/ACL/ACM Artifact).

---

## 4. Gate D — 5-Seat Role-Separated CS Peer Review Panel

Run in a **fresh, skeptical mindset** (never grade your own prose leniently; when subagents are available, dispatch reviewers with raw paper + code paths rather than self-serving summaries!). Calibrate strictness strictly to the **Target Venue Tier (`Tier S / A / B / C / ZH / 0`)** and **CS Subfield Blueprint (`02-cs-subfield-blueprints.md`)**.

### The 5 Review Seats
1. **Seat 1 — Venue-Fit & Scope Editor (AC / AE)**: Does the paper match the target venue's scope, formatting, page limit, ethical policy, and significance bar? Would it survive desk-reject?
2. **Seat 2 — Subfield Domain Expert**: Are the latest 2024–2026 baselines and related works included? Is the novelty genuinely differentiated from the closest concurrent works?
3. **Seat 3 — Methodology & Rigor Reviewer**: Are experiments fair, statistically grounded, ablations decisive, compute/cost boundaries honest, and claims proportional to evidence?
4. **Seat 4 — Subfield Specialist** (auto-selected by CS subfield):
   - `SYS/NET` → Systems Engineer (tail latency, scalability, overhead, failure recovery, design alternatives)
   - `SEC` → Adversarial Security Breaker (threat model loopholes, adaptive bypass, ethics/disclosure)
   - `SEPL` → Empirical SE / PL Formalist (RQs, Threats to Validity, soundness/proofs, artifact reusability)
   - `THEORY` → Theoretical Computer Scientist (tightness of bounds, hidden factors, edge cases in proofs)
   - `AI/GM/DBDM` → Experimental & Reproducibility Auditor (leakage, decontamination, visual fidelity, cost parity)
   - `HCI/CROSS` → User-Study & Broader-Impact Critic (IRB, statistical power, thematic rigor, real-world validity)
5. **Seat 5 — Devil's Advocate (Fixed Adversarial Seat)**: Assume the paper should be **rejected**. Construct the single sharpest, hardest-to-refute rejection argument, identify logical leaps, hidden assumptions, and missing negative controls.

### Editorial Synthesizer (Area Chair Meta-Review)
Aggregate all 5 reviews into `reviews/panel_review.md`:
- **Per-Seat Scores** (1–10 scale mapped to venue standard: e.g., ICLR/NeurIPS 1–10, CCF-A Accept threshold ≥ 6.5–7; Tier B ≥ 6.0; Tier C/ZH-T2 ≥ 5.5) + Confidence (1–5).
- **Consolidated Decision**: `Strong Accept` / `Weak Accept (ready)` / `Borderline (minor_polish)` / `Weak Reject (major_revision)` / `Reject / Desk-Reject Risk (not_ready)`.
- **Prioritized Revision Roadmap**:
  - **P0 — Blocking Defects** (integrity, fatal baseline/proof gap, desk-reject violation)
  - **P1 — Major Substantive Improvements** (missing ablation, unclear mechanism, weak positioning)
  - **P2 — Polish & Presentation** (figure clarity, prose tightness, typos)

---

## 5. Multi-Round Improvement Loop & Strict Stop Condition

Run **Review → Structured Fix → Re-Review** up to `MAX_ROUNDS = 3` (pausing at **Human Gate 4** before any major experimental pivot or claim reduction):

- **Hard `AND` Stop Condition** (adopted from ARIS to prevent premature self-acquittal):
  Stop ONLY when **ALL THREE** hold simultaneously:
  1. `meta_score >= target_tier_threshold` (Tier S: ≥ 7.5; Tier A: ≥ 6.5; Tier B: ≥ 6.0; Tier C/ZH: ≥ 5.5; Tier 0: ≥ 5.0)
  2. `verdict in {"ready", "minor_polish"}`
  3. `P0_blocking_defects == 0` AND all automated scripts pass with 0 errors.
- If `MAX_ROUNDS` is reached with unresolved `P0` defects (e.g., missing experiments that cannot finish before the deadline), do **NOT** fake readiness—explicitly recommend either **(a) running the missing experiment**, **(b) narrowing the claims honestly**, or **(c) cascading to a better-matched venue tier** (`01-cs-venues-matrix.md`).

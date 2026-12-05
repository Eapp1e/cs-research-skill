# Claim–Evidence Traceability Matrix

> Every major claim in Title, Abstract, Introduction, Method, Experiments, and Conclusion MUST map 1-to-1 to a verified artifact (`experiments/results/*`, `code/*`, proof theorem, or L3-verified citation). Any row without verified evidence MUST keep status `TODO` and remain marked `[TODO]` / `\TODO{}` in the manuscript.

| Claim ID | Section | Exact Manuscript Claim | Headline Number(s) | Evidence Artifact / Source Path | Metric Scope & Conditions | Audit Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `C1` | Abstract / §1 | `[TODO: state primary claim]` | `[TODO]` | `experiments/results/main.json` | `[e.g., 3 seeds, dataset X, equal FLOPs]` | `TODO` |
| `C2` | §3 / §4.2 | `[TODO: ablation mechanism claim]` | `[TODO]` | `experiments/results/ablation.json` | `[component removed, identical setup]` | `TODO` |
| `C3` | §4.3 | `[TODO: efficiency / cost claim]` | `[TODO]` | `experiments/results/profile.json` | `[exact GPU model, batch size, P99]` | `TODO` |

## Unresolved `[TODO]` & Risk Ledger
- `[TODO]` List any missing baseline, unverified citation, or pending statistical test here before submission.

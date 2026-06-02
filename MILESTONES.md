# Reproduction Milestones

**Current: core_claim_plus**

## Progress Log

### [2026-06-02 10:49] - method_runs
- Packaged the official FLORA implementation under `method/FLORA`.
- Submitted a CPU compute job that ran the fuzzy fixed-point entity and relation alignment pipeline end-to-end on compact KG pairs.

### [2026-06-02 11:05] - core_claim
- The completed compute job ran FLORA's iterative entity alignment and subrelation recomputation until convergence.
- On `structural_alignment`, FLORA reached entity F1 1.0 and relation F1 1.0, while the exact-literal baseline had relation F1 0.0.
- On `restaurant_alignment`, FLORA reached entity F1 1.0 and relation F1 1.0, while the exact-literal baseline had entity F1 0.375 and relation F1 0.0.
- `python validate.py --compare` passes, including import-separation and evaluator-output checks.

### [2026-06-02 11:20] - core_claim_plus
- Audited the continuation workspace after the milestone reset.
- Confirmed `method/FLORA` contains the actual FLORA fuzzy-logic algorithm: literal initialization, functionality and relation-list functionality, entity rule propagation, subrelation recomputation with benefit-of-doubt aggregation, bilateral max assignment, and convergence checking.
- Confirmed `eval/` is method-independent and reads saved alignment files from `checkpoints/` rather than importing or rerunning method code.
- The existing completed compute job supports the core claim on two compact settings, so this workspace exceeds the single-setting minimum for `core_claim`.

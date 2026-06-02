# Reproduction Milestones

**Current: core_claim_plus**

## Progress Log

### [2026-06-02 10:54] - core_claim_plus
- Verified completed CPU job `jobs/af80731f-364` ran the official FLORA fuzzy-logic alignment loop end-to-end on two compact KG settings.
- `scoring/scores.json` shows FLORA beating the exact-literal baseline on both structural and restaurant alignment, including entity and relation F1.
- `python validate.py --compare` passes, including separation checks that `eval/` does not import from `method/` and reads method-written artifacts.

### [2026-06-02 10:54] - core_claim_plus
- Added a verified OpenEA v2.0 download path and D-W-15K-V1 identity-literal ablation target.
- Prepared a CPU job to test whether the reproduction can advance beyond compact benchmarks; milestone remains `core_claim_plus` until that job completes.

## Stop Justification
- Not stopped; an additional OpenEA ablation job is being submitted.

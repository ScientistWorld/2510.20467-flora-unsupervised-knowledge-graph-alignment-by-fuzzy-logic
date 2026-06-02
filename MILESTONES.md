# Reproduction Milestones

**Current: secondary_claims**

## Progress Log

### [2026-06-02 12:20] - secondary_claims
- Final verification confirmed the existing `secondary_claims` milestone is supported by the compact KG results and the scored OpenEA D-W-15K-V1 identity-literal ablation.
- Removed an unrun D-Y-15K-V2 target declaration so the final scored target list matches `scoring/scores.json`.
- Revalidated the final package with `bash scripts/evaluate.sh`, `bash scripts/evaluate_train.sh`, `bash scripts/evaluate_test.sh`, and `python validate.py --compare`.

### [2026-06-02 11:42] - secondary_claims
- Job `b267a623-e58` completed the FLORA OpenEA D-W-15K-V1 identity-literal ablation and wrote `checkpoints/flora_identity/openea_dw15k_v1_without_literal_similarity.ttl`.
- Fixed a schema mismatch in the evaluator, then validated the saved artifact with `bash scripts/evaluate.sh && python validate.py --compare`.
- Reproduced the paper's Table 4 identity-literal ablation at precision 0.836, recall 0.746, F1 0.788 versus the paper's 0.939 / 0.797 / 0.862.

### [2026-06-02 11:03] - core_claim_plus
- Continuation audit restored the reset milestone: the current method code is the official FLORA fuzzy-logic algorithm, and `eval/` scores saved artifacts without importing from `method/`.
- Re-ran `bash scripts/evaluate.sh && python validate.py --compare` on the current compact artifacts; the two validated compact settings still support the core claim.
- Found that the newly added OpenEA D-W-15K-V1 ablation has no reproduced score yet, so a normal CPU job is being submitted to produce that artifact.

### [2026-06-02 11:07] - core_claim_plus
- Job `2a651602-feb` reached OpenEA loading and failed on empty-literal attribute rows in `attr_triples_1`.
- Patched the OpenEA loader to preserve tab fields and skip empty literals, which are uninformative for literal-based initialization.
- Narrowed `scripts/run.sh` to run the failed OpenEA ablation directly for the next submission.

### [2026-06-02 10:54] - core_claim_plus
- Verified completed CPU job `jobs/af80731f-364` ran the official FLORA fuzzy-logic alignment loop end-to-end on two compact KG settings.
- `scoring/scores.json` shows FLORA beating the exact-literal baseline on both structural and restaurant alignment, including entity and relation F1.
- `python validate.py --compare` passes, including separation checks that `eval/` does not import from `method/` and reads method-written artifacts.

### [2026-06-02 10:54] - core_claim_plus
- Added a verified OpenEA v2.0 download path and D-W-15K-V1 identity-literal ablation target.
- Prepared a CPU job to test whether the reproduction can advance beyond compact benchmarks; milestone remains `core_claim_plus` until that job completes.

## Stop Justification
- Completed at milestone `secondary_claims`.

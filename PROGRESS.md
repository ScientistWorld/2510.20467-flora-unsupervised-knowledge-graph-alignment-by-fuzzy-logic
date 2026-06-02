# Progress

## What Works

- The official FLORA source release is present under `method/FLORA`.
- FLORA worker counts are capped via `FLORA_WORKERS` so small jobs do not spawn excessive processes.
- The tracked data directory contains two small KG alignment settings: a structural opaque-name benchmark and the official restaurant small-test pair.
- The verified OpenEA v2.0 archive is available under `data/downloads/OpenEA/` for the D-W-15K-V1 identity-literal ablation.
- `baseline/exact_literal.py` writes scored alignment artifacts in the same format expected from methods.
- `eval/evaluate_alignments.py` evaluates method outputs without importing from `method/` and writes `scoring/scores.json`.
- `scripts/method.sh` now runs the D-W-15K-V1 identity-literal ablation when the OpenEA archive has been downloaded.
- `scripts/method.sh` is prepared to run the D-Y-15K-V2 identity-literal ablation from the same OpenEA archive.
- `python validate.py --compare` passes after the completed CPU compute job `jobs/af80731f-364`.
- Continuation audit confirmed the implementation is the actual FLORA fuzzy-logic alignment algorithm rather than a surrogate.
- Continuation audit re-ran `bash scripts/evaluate.sh && python validate.py --compare` on current artifacts and restored the milestone to `core_claim_plus`.
- Job `2a651602-feb` reached the OpenEA D-W-15K-V1 loader; the failure was isolated to empty-literal attribute rows rather than the FLORA reasoning loop.
- The OpenEA loader now preserves tab-separated fields with empty trailing literals and skips those empty literals during graph construction.
- Job `b267a623-e58` completed the OpenEA D-W-15K-V1 identity-literal ablation and produced a scored method artifact.

## Results

The compact reproduction supports the core claim on more than one setting. The official FLORA implementation was run on two tracked KG pairs and scored through the method-independent evaluator.

Current reproduced scores:

- `structural_alignment`: exact literal baseline entity F1 0.909 / relation F1 0.0; FLORA entity F1 1.0 / relation F1 1.0.
- `restaurant_alignment`: exact literal baseline entity F1 0.375 / relation F1 0.0; FLORA entity F1 1.0 / relation F1 1.0.
- `openea_dw15k_v1_without_literal_similarity`: FLORA identity-literal precision 0.836, recall 0.746, F1 0.788; paper reports precision 0.939, recall 0.797, F1 0.862.

Paper-reported headline numbers for context:

- D-W-15K-V1 unsupervised FLORA: precision 0.954, recall 0.838, F1 0.893.
- D-W-15K-V2 unsupervised FLORA: precision 0.978, recall 0.947, F1 0.962.
- OAEI Memory-Alpha/Star-Trek overall FLORA: precision 0.96, recall 0.95, F1 0.95.
- OAEI Star-Wars/Star-Trek overall FLORA: precision 0.98, recall 0.96, F1 0.97.

`scoring/reference.json` now includes those paper-reported headline experiments as reference-only entries, the paper's D-W-15K-V1 no-literal-similarity ablation, and the two compact scored experiments used by `scripts/evaluate.sh`.

## Remaining

- A full-scale reproduction would run the OpenEA/OAEI headline rows with PEARL/LaBSE literal similarity.
- Additional paper ablations could be added for relation-list and aggregation variants if more budget is available.
- Current validated milestone is `secondary_claims`.

## Issues

- The full paper datasets and pretrained literal embeddings are larger than the compact smoke reproduction. OpenEA v2.0 has been downloaded for one paper ablation, but PEARL/LaBSE literal embeddings are still not packaged.
- The official code imports HuggingFace models for literal embeddings; the compact structural run and completed OpenEA ablation use string-identity initialization to avoid network access on compute nodes.
- The compact evaluator scores only the declared benchmark universe from the gold files. This avoids counting FLORA's emitted literal alignments and reverse-direction diagnostic subrelations as false positives for a partial gold subset.
- The completed CPU test job in `jobs/02711f96-8ce` ran before the evaluator fix, so its stdout contains the old over-penalized comparison. The later job `jobs/af80731f-364` supersedes it and validates the fixed packaged pipeline.
- Scheduler job logs were removed from git tracking during continuation audit; `jobs/` remains gitignored as a generated artifact directory.
- `scoring/scores.json` now includes the OpenEA ablation result from `checkpoints/flora_identity/openea_dw15k_v1_without_literal_similarity.ttl`.
- OpenEA v2.0 includes attribute rows whose literal column is empty. The loader skips those rows because empty strings do not provide useful literal identity evidence.
- The OpenEA ablation method run completed successfully; the job exit code was nonzero only because the first evaluator version emitted an undeclared `true_positives` field for this experiment.
- A new CPU compute job is prepared to run the paper's Table 4 D-Y-15K-V2 identity-literal ablation. The milestone remains `secondary_claims` until that artifact is produced and validated.

## Deviations from Paper

- The first submitted experiment uses compact tracked KG pairs instead of full OpenEA/OAEI datasets to verify the algorithm under the compute-job workflow. The method itself is the official FLORA fuzzy-logic iterative alignment algorithm, not a surrogate.
- The structural benchmark uses string-identity literal seeding rather than PEARL/LaBSE embedding initialization. This preserves the iterative entity/relation fuzzy-logic computation while avoiding model downloads for the first CPU smoke test.
- The OpenEA D-W-15K-V1 experiment is aligned with the paper's Table 4 no-literal-similarity ablation, not the headline FLORA row that uses PEARL literal embeddings.
- The pending OpenEA D-Y-15K-V2 experiment follows the same Table 4 no-literal-similarity ablation and is not a headline PEARL literal-similarity run.
- Global relation-list functionality is precomputed up to length 4 for the compact run. This covers the evidence-list lengths used by these small KGs while avoiding the combinatorial cost of long lists on larger graphs.

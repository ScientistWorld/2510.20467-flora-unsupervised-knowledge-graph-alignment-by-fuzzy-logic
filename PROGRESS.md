# Progress

## What Works

- The official FLORA source release is present under `method/FLORA`.
- FLORA worker counts are capped via `FLORA_WORKERS` so small jobs do not spawn excessive processes.
- The tracked data directory contains two small KG alignment settings: a structural opaque-name benchmark and the official restaurant small-test pair.
- `baseline/exact_literal.py` writes scored alignment artifacts in the same format expected from methods.
- `eval/evaluate_alignments.py` evaluates method outputs without importing from `method/` and writes `scoring/scores.json`.
- `python validate.py --compare` passes after the completed CPU compute job `jobs/af80731f-364`.
- Continuation audit confirmed the implementation is the actual FLORA fuzzy-logic alignment algorithm rather than a surrogate.

## Results

The compact reproduction supports the core claim on more than one setting. The official FLORA implementation was run on two tracked KG pairs and scored through the method-independent evaluator.

Current reproduced scores:

- `structural_alignment`: exact literal baseline entity F1 0.909 / relation F1 0.0; FLORA entity F1 1.0 / relation F1 1.0.
- `restaurant_alignment`: exact literal baseline entity F1 0.375 / relation F1 0.0; FLORA entity F1 1.0 / relation F1 1.0.

Paper-reported headline numbers for context:

- D-W-15K-V1 unsupervised FLORA: precision 0.954, recall 0.838, F1 0.893.
- D-W-15K-V2 unsupervised FLORA: precision 0.978, recall 0.947, F1 0.962.
- OAEI Memory-Alpha/Star-Trek overall FLORA: precision 0.96, recall 0.95, F1 0.95.
- OAEI Star-Wars/Star-Trek overall FLORA: precision 0.98, recall 0.96, F1 0.97.

`scoring/reference.json` now includes those paper-reported headline experiments as reference-only entries, plus the two compact scored experiments used by `scripts/evaluate.sh`.

## Remaining

- Higher milestones would require adding larger OpenEA/OAEI data using the same evaluator structure.
- A full-scale reproduction would download the OpenEA/OAEI benchmarks and run the same FLORA pipeline with PEARL/LaBSE literal similarity.
- `core_claim_plus` is the appropriate current milestone because the validated job covers two compact settings; moving beyond it would require full benchmark data, larger literal embedding models, or additional paper ablations.

## Issues

- The full paper datasets are several GB and are not needed for the first smoke reproduction.
- The official code imports HuggingFace models for literal embeddings; the current compact structural run uses string-identity initialization and tracked embedding placeholders to avoid network access on compute nodes.
- The compact evaluator scores only the declared benchmark universe from the gold files. This avoids counting FLORA's emitted literal alignments and reverse-direction diagnostic subrelations as false positives for a partial gold subset.
- The completed CPU test job in `jobs/02711f96-8ce` ran before the evaluator fix, so its stdout contains the old over-penalized comparison. The later job `jobs/af80731f-364` supersedes it and validates the fixed packaged pipeline.
- Scheduler job logs were removed from git tracking during continuation audit; `jobs/` remains gitignored as a generated artifact directory.

## Deviations from Paper

- The first submitted experiment uses compact tracked KG pairs instead of full OpenEA/OAEI datasets to verify the algorithm under the compute-job workflow. The method itself is the official FLORA fuzzy-logic iterative alignment algorithm, not a surrogate.
- The structural benchmark uses string-identity literal seeding rather than PEARL/LaBSE embedding initialization. This preserves the iterative entity/relation fuzzy-logic computation while avoiding model downloads for the first CPU smoke test.
- Global relation-list functionality is precomputed up to length 4 for the compact run. This covers the evidence-list lengths used by these small KGs while avoiding the combinatorial cost of long lists on larger graphs.

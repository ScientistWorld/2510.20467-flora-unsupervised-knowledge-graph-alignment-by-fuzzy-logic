# Progress

## What Works

- The official FLORA source release is present under `method/FLORA`.
- FLORA worker counts are capped via `FLORA_WORKERS` so small jobs do not spawn excessive processes.
- The tracked data directory contains two small KG alignment settings: a structural opaque-name benchmark and the official restaurant small-test pair.
- `baseline/exact_literal.py` writes scored alignment artifacts in the same format expected from methods.
- `eval/evaluate_alignments.py` evaluates method outputs without importing from `method/` and writes `scoring/scores.json`.

## Results

No reproduction job has completed yet. The next job will run the literal baseline, run FLORA on both compact KG pairs, and compare the produced scores against `scoring/reference.json`.

Paper-reported headline numbers for context:

- D-W-15K-V1 unsupervised FLORA: precision 0.954, recall 0.838, F1 0.893.
- D-W-15K-V2 unsupervised FLORA: precision 0.978, recall 0.947, F1 0.962.
- OAEI Memory-Alpha/Star-Trek overall FLORA: precision 0.96, recall 0.95, F1 0.95.
- OAEI Star-Wars/Star-Trek overall FLORA: precision 0.98, recall 0.96, F1 0.97.

## Remaining

- Run the CPU smoke job and inspect whether the official FLORA algorithm completes end-to-end on the compact benchmarks.
- If it runs and the structural benchmark supports the central claim, update milestone to `core_claim`.
- If the first job exposes artifact-format or dependency issues, fix them and resubmit.
- After the compact result works, optionally add larger OpenEA/OAEI data using the same evaluator structure.

## Issues

- The full paper datasets are several GB and are not needed for the first smoke reproduction.
- The official code imports HuggingFace models for literal embeddings; the current compact structural run uses string-identity initialization and tracked embedding placeholders to avoid network access on compute nodes.

## Deviations from Paper

- The first submitted experiment uses compact tracked KG pairs instead of full OpenEA/OAEI datasets to verify the algorithm under the compute-job workflow. The method itself is the official FLORA fuzzy-logic iterative alignment algorithm, not a surrogate.
- The structural benchmark uses string-identity literal seeding rather than PEARL/LaBSE embedding initialization. This preserves the iterative entity/relation fuzzy-logic computation while avoiding model downloads for the first CPU smoke test.

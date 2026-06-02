# Train/Test Evaluation Design Notes

## What I Checked

- Read `scripts/evaluate_train.sh` and `scripts/evaluate_test.sh` side by side. The train script calls `eval/train/evaluate_alignments.py` and writes `scoring/scores_train.json`; the test script calls `eval/test/evaluate_alignments.py`, reads method names from `scoring/scores_train.json`, and writes `scoring/scores_test.json`.
- Checked that both slices read method-produced TTL artifacts from `checkpoints/<method>/` and do not import or execute code from `method/`.
- Checked for train/test leakage by grepping for cross-imports and direct references between `eval/train/` and `eval/test/`. No cross-imports were found.
- Checked `scoring/reference.json` for paper-agreement metrics. No metric is shaped as deviation from the paper or matching published values.
- Checked that `scoring/scores_train.json` and `scoring/scores_test.json` do not exist.
- Ran static checks only: `bash -n` on both wrapper scripts and JSON parsing for `scoring/reference.json`.

## What I Changed

- Added normalized shortcut-penalty metrics to both train and test evaluators:
  - `entity_fp_rate`, `entity_fn_rate`, `entity_overprediction_rate`
  - `relation_fp_rate`, `relation_fn_rate`, `relation_overprediction_rate`
  - `false_positive_rate`, `false_negative_rate`, `overprediction_rate` for the OpenEA entity-link experiment
- Kept raw TP/FP/FN counts as zero-coefficient diagnostics and moved scoring pressure to normalized rates. This makes over-emitting alignments less attractive and makes penalties comparable across the small KG slices and the larger OpenEA slice.
- Added required `description` fields to metric entries in `scoring/reference.json`.
- Added the normalized rate metrics to the corresponding experiments in `scoring/reference.json` with nonzero negative coefficients.

## Runtime Concerns For Next Iteration

- The two bundled small KG datasets are very small: structural has 10 entity and 4 relation gold links; restaurant has 13 entity and 3 relation gold links. The hash split is balanced, but relation metrics may still be high variance on train/test. Treat large relation gaps cautiously.
- The existing reproduction appears capable of saturating the small synthetic and restaurant slices. The OpenEA no-literal-similarity slice is the main nontrivial held-out signal.
- `scripts/evaluate_test.sh` assumes `scoring/scores_train.json` exists when `--methods-from` is used. This is useful for final train/test parity, but the runner should execute train before test or intentionally remove that argument when testing standalone discovery.
- The train/test split re-scores existing TTL outputs. This is intentionally lightweight, but it means the method must emit complete candidate scores for the full problem before slicing; a method that only emits train-slice pairs would be exposed by the test gap.

## Fixed Pattern

- Fixed weak metric triangulation: the first pass had PRF and raw counts, but raw counts were scale-dependent and did not add much anti-shortcut pressure. The new normalized rates make shortcut behavior, especially overproduction of alignments, visible on both train and held-out test.

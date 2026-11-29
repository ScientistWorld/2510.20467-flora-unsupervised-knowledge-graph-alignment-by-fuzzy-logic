# Evaluation Targets

## Primary: dw15k_alignment

Unsupervised entity alignment of the D-W-15K-V1 DBpedia-Wikidata KG pair (hidden test, 15,000 gold links), developed on a disjoint D-W-15K-V2 pair with visible gold.

- **Primary metric**: `f1` (higher is better, coefficient 1.0) of the evaluator-decoded one-to-one alignment.
- **Constraint metrics**:
  - `precision` (higher is better, coefficient 0.1): the paper's claim is high recall *without sacrificing precision*; a method must not buy coverage with wrong links.
  - `recall` (higher is better, coefficient 0.1): symmetric counterpart, so that dropping links to raise precision at lower F1 does not pay.
  - Unsupervised: no gold link of the test pair (and no external alignment of its entities) may be used, see `scoring/CONSTRAINTS.md`. A missing or invalid test output scores 0 on every metric.
- **Reference**: the reproduced paper method (`flora`) in `scoring/scores_test.json`; simple baselines `literal_overlap` and `literal_overlap_1hop` in the same file. Paper numbers are in `scoring/reference.json`.
- **How to run**: write `checkpoints/<method>/dw15k_alignment/{train,test}.tsv` (format in `briefing/evaluation.md`), then `bash scripts/evaluate_train.sh` (visible train score) and `bash scripts/evaluate_test.sh` (hidden test).

# Scientist Constraints

## Data

Use the tracked KG files and gold alignments under `data/flora_synthetic/` for the two scaled experiments. For `openea_dw15k_v1_without_literal_similarity` and `openea_dy15k_v2_without_literal_similarity`, use the matching OpenEA v2.0 files downloaded by `scripts/download.sh`. Do not add extra labeled alignments, external entity dictionaries, or online lookup resources for these scores.

## Evaluation

Predictions must be written as scored alignment files under `checkpoints/<method>/` and scored only with `scripts/evaluate.sh`. Evaluation code must remain independent of the candidate method and must not import from `method/`.

## Resources

For the scaled experiments, methods must run from local workspace files only. No network access, paid APIs, or hidden external corpora may be used at evaluation time.

## Compliance Checklist

- [ ] Uses only the provided tracked KG and gold alignment files for scored experiments
- [ ] Writes predictions to `checkpoints/<method>/structural_alignment.ttl`, `checkpoints/<method>/restaurant_alignment.ttl`, `checkpoints/<method>/openea_dw15k_v1_without_literal_similarity.ttl`, and/or `checkpoints/<method>/openea_dy15k_v2_without_literal_similarity.ttl`
- [ ] Scores results with `bash scripts/evaluate.sh`
- [ ] Does not modify gold files or evaluation code to favor a method
- [ ] Does not use network resources or paid APIs during evaluation

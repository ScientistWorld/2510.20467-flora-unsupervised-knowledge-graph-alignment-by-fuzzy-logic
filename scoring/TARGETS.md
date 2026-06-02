# Evaluation Targets

## Primary: structural_alignment

Tests whether a system can recover entity and relation correspondences when surface identifiers differ and graph structure must disambiguate matches.

- **Primary metric**: entity_f1, higher is better
- **Constraint metrics**: relation_f1 should remain high, and false positives for entities and relations should remain low
- **How to run**: write `checkpoints/<method>/structural_alignment.ttl`, then run `bash scripts/evaluate.sh`

## Primary: restaurant_alignment

Tests whether a system can produce correctly formatted entity and relation alignment artifacts on the official small KG pair bundled with the source release.

- **Primary metric**: entity_f1, higher is better
- **Constraint metrics**: relation_f1 should remain high, and false positives for entities and relations should remain low
- **How to run**: write `checkpoints/<method>/restaurant_alignment.ttl`, then run `bash scripts/evaluate.sh`

## Additional: openea_dw15k_v1_without_literal_similarity

Tests entity alignment on the paper's OpenEA D-W-15K-V1 benchmark under the restricted lexical-evidence setting reported in the ablation table.

- **Primary metric**: f1, higher is better
- **Constraint metrics**: false_positives and false_negatives should remain low
- **How to run**: run `bash scripts/download.sh`, write `checkpoints/<method>/openea_dw15k_v1_without_literal_similarity.ttl`, then run `bash scripts/evaluate.sh`

## Additional: openea_dy15k_v2_without_literal_similarity

Tests entity alignment on the paper's OpenEA D-Y-15K-V2 benchmark under the same restricted lexical-evidence ablation setting.

- **Primary metric**: f1, higher is better
- **Constraint metrics**: false_positives and false_negatives should remain low
- **How to run**: run `bash scripts/download.sh`, write `checkpoints/<method>/openea_dy15k_v2_without_literal_similarity.ttl`, then run `bash scripts/evaluate.sh`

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

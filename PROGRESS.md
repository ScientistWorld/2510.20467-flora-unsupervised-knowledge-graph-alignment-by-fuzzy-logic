# Progress

## Current state (iteration 11, hardened)

- One scored experiment, `dw15k_alignment`.
  - **Test pair:** the paper's OpenEA v1.1 D-W-15K-V1 benchmark at full size. Its gold is hidden in `eval/test/`.
  - **Train pair:** D-W-15K-V2 with every test entity removed (11,864 visible gold links). It shares no entity with the test pair.
- Reference: the official FLORA code (`method/FLORA`) at the paper's settings, plus the paper's Eq. 3 final assignment (`method/finalize_alignment.py`).
  - Settings: PEARL-small string similarity, α = 3, θ_r = 0.1, θ_s = 0.7, θ_e = 0.1, ε = 0.01, global functionality for relation lists of length 1–2.
  - Run by `scripts/method.sh`: about 10 min per KG pair on 4 workers; peak memory 8.3 GB.
- Baselines: `baseline/literal_overlap.py`, scoring pairs by shared attribute values, with and without one step of neighbour voting.

## Results (hidden test, job `a6e908ee-415`)

| method | P | R | F1 |
|---|---|---|---|
| FLORA (reference) | 0.973 | 0.833 | 0.898 |
| paper FLORA (Table 1) | 0.954 | 0.838 | 0.893 |
| FLORA without literal similarity (paper ablation) | 0.967 | 0.789 | 0.869 (paper 0.862) |
| FLORA without relation lists (paper ablation) | 0.956 | 0.708 | 0.814 (paper 0.721) |
| literal overlap + 1 hop (baseline) | 0.990 | 0.585 | 0.735 |
| literal overlap (baseline) | 0.988 | 0.488 | 0.653 |

On the train pair, the reference scores F1 0.949 and the baselines 0.779 and 0.692.

The full variant and shortcut audit is in `HARDENING.md`.

## Deviations from the paper

- **Final assignment.** KG1 entities are visited in sorted order, so the result does not depend on how FLORA's parallel workers' results were merged. The authors' code uses dictionary order; ties are kept as "first counterpart in FLORA's order".
- **Data handling.**
  - The OpenEA loader never reads the gold and skips empty literals.
  - The string model is read from a local copy, because compute nodes are offline.
- **Not reproduced:** D-W-15K-V2 as a standalone benchmark (it is used, minus the test entities, as the train pair), DBP15K, D-W-100K, OAEI KG track (relation and class alignment), and the min-aggregation and α = 100 ablations.

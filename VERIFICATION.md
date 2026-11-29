# Verification Report

The earlier version of this report described the iteration-10 gym: two compact toy experiments plus an OpenEA v2.0 identity ablation. That gym was replaced in iteration 11; see `HARDENING.md`.

## Current state

- **Method.** The method is the official FLORA fuzzy-logic alignment code, run at the paper's settings on the paper's D-W-15K-V1 benchmark (OpenEA v1.1, full size).
  - Hidden test F1: 0.898 (paper: 0.893).
  - The paper's literal-similarity and relation-list ablations reproduce in the paper's direction.
- **Evaluation.**
  - `eval/` never imports `method/`.
  - The hidden test reads only `checkpoints/<method>/dw15k_alignment/test.tsv` and the gold in `eval/test/gold/`.
  - It scores every method on disk; failed runs score 0.
- **Checks.** Job `a6e908ee-415` ran `python validate.py --compare`, and all checks passed.

## Final judgment

- Milestone: `secondary_claims`
- Ready for gym use: yes
- Main limitations:
  - Relation alignment (OAEI) is not scored.
  - The public benchmark's gold can be downloaded, so the grader must check that methods do not.

# Train/Test Evaluation Design Notes (iteration 11, hardened)

- One scored experiment, `dw15k_alignment`. Test pair = OpenEA v1.1 D-W-15K-V1 (the paper's benchmark), gold only in `eval/test/gold/` (sha256- and size-checked). Train pair = D-W-15K-V2 minus every test entity, gold visible in `data/downloads/OpenEA_dw15k/train/ent_links`. The pairs share no entity, so no train link can seed the test.
- `eval/train/evaluate_alignments.py` and `eval/test/evaluate_alignments.py` are independent copies (no cross-imports, no `method/` imports). Both score every directory under `checkpoints/`, delete the old score file first, apply the same fixed one-to-one decoding (strict mutual best, ties count for nothing), and give a failed run (missing/unparsable file, confidence outside [0, 1], > 10M links) 0 on every metric.
- Metrics: F1 (coef 1.0), precision and recall (0.1 each, symmetric). No raw counts, no wall-clock.
- The hidden test only reads `checkpoints/<method>/dw15k_alignment/test.tsv`; it never runs method code.
- The superseded toy experiments (structural, restaurant) and the OpenEA v2.0 identity ablation were removed; see `HARDENING.md`.

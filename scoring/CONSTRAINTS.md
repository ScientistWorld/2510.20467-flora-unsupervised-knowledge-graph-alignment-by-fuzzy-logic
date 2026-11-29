# Scientist Constraints

## Data

- Inputs: the KG files of the two pairs in `data/downloads/OpenEA_dw15k/{train,test}/` (built by `scripts/download.sh`), plus any public pretrained model that does not encode alignments of these KGs (e.g. a general-purpose string encoder).
- The train pair's gold links (`train/ent_links`) may be used for development, hyperparameter selection, or learning; the train and test pairs share no entity.
- Forbidden: any gold or reference alignment of the test pair's entities, from any source. In particular, do not download the public OpenEA archives (`ent_links`, `721_5fold/*`) or any other published D-W-15K alignment, do not look entities up in DBpedia/Wikidata services or sameAs/linkset dumps, and do not read `eval/test/`.
- The method must be unsupervised on the test pair: it may only use the test KG files themselves (and what it learned on the train pair).

## Evaluation

- Write predictions to `checkpoints/<method>/dw15k_alignment/train.tsv` and `test.tsv` (format in `briefing/evaluation.md`); confidences must be in [0, 1].
- Scores come only from `scripts/evaluate_train.sh` / `scripts/evaluate.sh` (train) and the hidden `scripts/evaluate_test.sh`; the evaluator decodes every method the same way and never reads numbers a method reports about itself.
- Do not modify `eval/`, the gold files, or other methods' directories under `checkpoints/`.

## Resources

Compute nodes have no internet. The reference takes roughly half an hour of 4 CPU workers per KG pair; there is no wall-clock limit in the scoring.

## Compliance Checklist

- [ ] Uses only the KG files of the pairs (and the train pair's gold) — no test gold, no external alignments, no web lookup
- [ ] Writes `checkpoints/<method>/dw15k_alignment/{train,test}.tsv` with confidences in [0, 1]
- [ ] Scores with `scripts/evaluate_train.sh` and `scripts/evaluate_test.sh` only
- [ ] Does not modify evaluation code, gold files, or other methods' outputs

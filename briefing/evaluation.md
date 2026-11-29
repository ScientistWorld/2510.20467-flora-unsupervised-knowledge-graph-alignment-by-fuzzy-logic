# Evaluation

## What a method submits

For each KG pair, a file of scored entity links:

```
checkpoints/<method>/dw15k_alignment/train.tsv   # train pair
checkpoints/<method>/dw15k_alignment/test.tsv    # test pair (scored by the hidden test)
```

One link per line, `kg1_entity <TAB> kg2_entity <TAB> confidence` with a confidence in [0, 1] (full IRIs as they appear in the KG files). Lines in FLORA's turtle-like output format (`kg1 <TAB> owl:sameAs <TAB> kg2 <TAB> .# <TAB> confidence`) are accepted too; `@prefix`, `#` comment, empty and `rdfs:subPropertyOf` lines are skipped. Links whose endpoints are not entities of the pair are ignored.

## Decoding (fixed, identical for every method)

The evaluator turns the scored links into a one-to-one alignment: a link (e1, e2) counts as predicted iff e2 is the single highest-confidence counterpart of e1 **and** e1 is the single highest-confidence counterpart of e2 among all links in the file. Tied best links are ambiguous and count for nothing, so a method should break its own ties (e.g. by emitting its final one-to-one alignment). A method may leave entities unmatched.

## Metrics (one experiment, `dw15k_alignment`)

- **F1** (primary, coefficient 1.0): harmonic mean of precision and recall of the decoded alignment against the gold alignment. This is the paper's headline number.
- **Precision** (coefficient 0.1): fraction of decoded links that are correct.
- **Recall** (coefficient 0.1): fraction of gold links recovered.

All three are higher-is-better. The small precision/recall coefficients act as tie-breakers; they are symmetric so that trading recall for precision (or the reverse) at lower F1 does not pay.

## Failed runs

A method whose test file is missing, unreadable, contains an unparsable line, a confidence that is not a finite number in [0, 1], or more than 10,000,000 candidate links, is scored as a failed run: 0 on every metric. The evaluator deletes any earlier score file before scoring and scores every directory under `checkpoints/`.

## Scripts

- `bash scripts/evaluate.sh` / `bash scripts/evaluate_train.sh`: score every method on the train pair (visible gold) → `scoring/scores.json` / `scoring/scores_train.json`.
- `bash scripts/evaluate_test.sh`: the hidden test; scores every method on the test pair against the gold held in `eval/test/` → `scoring/scores_test.json`. It never runs method code; it only reads `test.tsv`.

## Reference numbers (paper, D-W-15K-V1, unsupervised)

| Method | Precision | Recall | F1 |
|---|---|---|---|
| paper's method | 0.954 | 0.838 | 0.893 |
| PARIS | 0.953 | 0.726 | 0.824 |
| PRASE | 0.918 | 0.809 | 0.860 |
| FGWEA | 0.933 | 0.725 | 0.816 |
| EmbMatch (name-embedding similarity) | 0.461 | 0.452 | 0.456 |

The paper's supervised variant (given gold training links of the same pair, not allowed here) reaches F1 0.908. The gym's reproduced reference and simple baselines are in `scoring/scores_test.json` (the paper's evaluation broke ties among best links arbitrarily; this evaluator counts tied links as no prediction).

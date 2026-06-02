# Evaluation

## Metrics

Entity alignment and relation alignment are evaluated with precision, recall, and F1 over predicted correspondence pairs. Precision measures the fraction of predicted pairs that are in the gold alignment, recall measures the fraction of gold pairs recovered, and F1 is their harmonic mean.

Some paper benchmarks report ranking metrics for entity alignment. Hit@1 is the fraction of entities whose correct match is ranked first, Hit@10 is the fraction whose correct match appears in the top ten, and MRR is the mean reciprocal rank of the correct match.

## Baselines and Targets

The paper reports the proposed system against unsupervised and semi-supervised KG alignment baselines. The main unsupervised OpenEA D-W-15K targets are:

- D-W-15K-V1: proposed-system F1 0.893, compared with PARIS F1 0.824.
- D-W-15K-V2: proposed-system F1 0.962, compared with PARIS F1 0.897.

The paper also reports strong OAEI KG-track performance, including overall F1 0.95 on Memory-Alpha/Star-Trek and 0.97 on Star-Wars/Star-Trek.

## Evaluation Protocol

Evaluation code reads alignment files written by a candidate method and compares them against fixed gold alignment files. Entity predictions are selected with bilateral maximum assignment from scored candidate pairs; relation predictions are thresholded scored pairs. The evaluator is method-agnostic and does not import or execute method code.

For the current scaled reproduction, two tracked small benchmarks are used: a structural KG pair with opaque entity and relation names, and an official small restaurant KG pair from the source release. These are not replacements for the paper's full OpenEA and OAEI numbers; they are compact checks that a candidate system runs and produces measurable alignments.

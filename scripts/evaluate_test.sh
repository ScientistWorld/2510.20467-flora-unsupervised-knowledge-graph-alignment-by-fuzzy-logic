#!/bin/bash
# Held-out test-slice evaluator. It re-scores the same method outputs that
# appeared in scoring/scores_train.json, without importing or executing method code.

set -e

cd /home/user

mkdir -p scoring

python eval/test/evaluate_alignments.py \
  --predictions-root checkpoints \
  --methods-from scoring/scores_train.json \
  --output scoring/scores_test.json

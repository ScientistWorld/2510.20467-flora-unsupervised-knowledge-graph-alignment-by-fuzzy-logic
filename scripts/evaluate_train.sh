#!/bin/bash
# Visible train-slice evaluator. It mirrors scripts/evaluate.sh by reading
# method-produced alignment files under checkpoints/ and writing a score JSON.

set -e

cd /home/user

mkdir -p scoring

python eval/train/evaluate_alignments.py --predictions-root checkpoints --output scoring/scores_train.json

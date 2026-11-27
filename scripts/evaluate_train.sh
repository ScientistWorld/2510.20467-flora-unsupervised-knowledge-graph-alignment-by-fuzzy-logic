#!/bin/bash
# Visible train-split evaluator. No arguments: scores every method directory
# under checkpoints/ on the train KG pair and writes scoring/scores_train.json.
# A method without a train output is scored as a failed run (0 on every metric).

set -euo pipefail

cd /home/user

mkdir -p scoring

python eval/train/evaluate_alignments.py --predictions-root checkpoints --output scoring/scores_train.json

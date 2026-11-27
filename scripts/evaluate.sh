#!/bin/bash
# Development evaluation: scores every method under checkpoints/ on the visible
# train KG pair and writes scoring/scores.json (same numbers as
# scripts/evaluate_train.sh). Uses only code in eval/; never imports method/.
#
# A method's output for an experiment is
#   checkpoints/<method>/dw15k_alignment/{train,test}.tsv
# (see briefing/evaluation.md for the format).

set -euo pipefail

cd /home/user

mkdir -p scoring

python eval/train/evaluate_alignments.py --predictions-root checkpoints --output scoring/scores.json

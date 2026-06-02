#!/bin/bash
# Score the visible train slice and held-out test slice using the saved
# method outputs under checkpoints/.

set -e

cd /home/user

bash scripts/evaluate_train.sh
bash scripts/evaluate_test.sh

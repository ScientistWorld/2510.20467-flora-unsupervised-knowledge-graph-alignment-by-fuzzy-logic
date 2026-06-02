#!/bin/bash
# Final verification job script: re-score existing artifacts and run validator.

set -e

cd /home/user

bash scripts/evaluate.sh
bash scripts/evaluate_train.sh
bash scripts/evaluate_test.sh
python validate.py --compare

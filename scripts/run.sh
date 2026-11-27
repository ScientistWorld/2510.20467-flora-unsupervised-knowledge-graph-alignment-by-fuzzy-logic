#!/bin/bash
# Final verification: re-score existing artifacts and validate the packaged gym.

set -e

cd /home/user

bash scripts/evaluate.sh
bash scripts/evaluate_train.sh
bash scripts/evaluate_test.sh
python validate.py --compare

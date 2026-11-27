#!/bin/bash
# Reproduce the gym's reference results end to end (inside the compute container,
# after scripts/download.sh): baselines, then FLORA, then both evaluators.

set -euo pipefail

cd /home/user

bash scripts/baseline.sh
bash scripts/method.sh
bash scripts/evaluate_train.sh
bash scripts/evaluate_test.sh

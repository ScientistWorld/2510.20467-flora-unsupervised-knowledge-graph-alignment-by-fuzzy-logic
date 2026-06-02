#!/bin/bash
# Run a baseline method from the paper.
#
# Baselines are simple reference methods the paper compares against. 
# Implement this only if applicable, i.e. the paper has baselines.
# You do not need to implement all baselines to begin — 
# just enough to validate that the evaluation pipeline works 
# and provide a reference point. You can decide to expand more baselines later.
# Each baseline must be actually run and scored through evaluate.sh
# so the numbers are verified, not self-reported.
# You can decide what this baseline script should do yourself.
#
# Usage:
#   bash scripts/baseline.sh <name>

set -e

cd /home/user

mkdir -p checkpoints/exact_literal

python baseline/exact_literal.py \
  --kg1 data/flora_synthetic/struct_kg1.ttl \
  --kg2 data/flora_synthetic/struct_kg2.ttl \
  --output checkpoints/exact_literal/structural_alignment.ttl

python baseline/exact_literal.py \
  --kg1 data/flora_synthetic/restaurant1.ttl \
  --kg2 data/flora_synthetic/restaurant2.ttl \
  --output checkpoints/exact_literal/restaurant_alignment.ttl

bash scripts/evaluate.sh

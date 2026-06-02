#!/bin/bash
# Run the paper's proposed method.
#
# This script trains/runs the paper's method using code in method/.
#
# Usage:
#   bash scripts/method.sh

set -e

cd /home/user

mkdir -p checkpoints/flora method/FLORA/save

export FLORA_WORKERS="${FLORA_WORKERS:-4}"

cd /home/user/method/FLORA/src
python main.py \
  --kg1 /home/user/data/flora_synthetic/struct_kg1.ttl \
  --kg2 /home/user/data/flora_synthetic/struct_kg2.ttl \
  --embedding /home/user/data/flora_synthetic/emb/ \
  --string_identity True \
  --alpha 3.0 \
  --init 0.7 \
  --epsilon 0.01 \
  --output structural_alignment.ttl

python main.py \
  --kg1 /home/user/data/flora_synthetic/restaurant1.ttl \
  --kg2 /home/user/data/flora_synthetic/restaurant2.ttl \
  --embedding /home/user/data/flora_synthetic/emb/ \
  --alpha 3.0 \
  --init 0.7 \
  --epsilon 0.01 \
  --output restaurant_alignment.ttl

cd /home/user
cp method/FLORA/save/structural_alignment.ttl checkpoints/flora/structural_alignment.ttl
cp method/FLORA/save/restaurant_alignment.ttl checkpoints/flora/restaurant_alignment.ttl

bash scripts/evaluate.sh

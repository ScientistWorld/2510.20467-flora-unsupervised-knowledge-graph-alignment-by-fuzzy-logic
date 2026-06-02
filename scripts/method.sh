#!/bin/bash
# Run the paper's proposed method.
#
# This script trains/runs the paper's method using code in method/.
#
# Usage:
#   bash scripts/method.sh

set -e

cd /home/user

mkdir -p checkpoints/flora checkpoints/flora_identity method/FLORA/save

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

if [ -d /home/user/data/downloads/OpenEA/OpenEA_dataset_v2.0/D_W_15K_V1 ]; then
  python main.py \
    --dataset ../../../data/downloads/OpenEA/OpenEA_dataset_v2.0/D_W_15K_V1/ \
    --embedding /home/user/data/downloads/OpenEA/emb/D_W_15K_V1_identity/ \
    --string_identity True \
    --alpha 3.0 \
    --init 0.7 \
    --epsilon 0.01 \
    --output openea_dw15k_v1_without_literal_similarity.ttl
fi

if [ -d /home/user/data/downloads/OpenEA/OpenEA_dataset_v2.0/D_Y_15K_V2 ]; then
  python main.py \
    --dataset ../../../data/downloads/OpenEA/OpenEA_dataset_v2.0/D_Y_15K_V2/ \
    --embedding /home/user/data/downloads/OpenEA/emb/D_Y_15K_V2_identity/ \
    --string_identity True \
    --alpha 3.0 \
    --init 0.7 \
    --epsilon 0.01 \
    --output openea_dy15k_v2_without_literal_similarity.ttl
fi

cd /home/user
cp method/FLORA/save/structural_alignment.ttl checkpoints/flora/structural_alignment.ttl
cp method/FLORA/save/restaurant_alignment.ttl checkpoints/flora/restaurant_alignment.ttl
if [ -f method/FLORA/save/openea_dw15k_v1_without_literal_similarity.ttl ]; then
  cp method/FLORA/save/openea_dw15k_v1_without_literal_similarity.ttl \
    checkpoints/flora_identity/openea_dw15k_v1_without_literal_similarity.ttl
fi
if [ -f method/FLORA/save/openea_dy15k_v2_without_literal_similarity.ttl ]; then
  cp method/FLORA/save/openea_dy15k_v2_without_literal_similarity.ttl \
    checkpoints/flora_identity/openea_dy15k_v2_without_literal_similarity.ttl
fi

bash scripts/evaluate.sh

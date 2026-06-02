#!/bin/bash
# Example job script submitted via the end-of-turn YAML block.
#
# This runs inside the compute container with:
#   - Your workspace mounted at /home/user
#   - GPU(s) available
#   - No internet access
#
# Make sure all data, code, and dependencies are already in the
# workspace or baked into the container before submitting.

set -e

cd /home/user

mkdir -p checkpoints/flora_identity method/FLORA/save

cd /home/user/method/FLORA/src
python main.py \
  --dataset ../../../data/downloads/OpenEA/OpenEA_dataset_v2.0/D_W_15K_V1/ \
  --embedding /home/user/data/downloads/OpenEA/emb/D_W_15K_V1_identity/ \
  --string_identity True \
  --alpha 3.0 \
  --init 0.7 \
  --epsilon 0.01 \
  --output openea_dw15k_v1_without_literal_similarity.ttl

cd /home/user
cp method/FLORA/save/openea_dw15k_v1_without_literal_similarity.ttl \
  checkpoints/flora_identity/openea_dw15k_v1_without_literal_similarity.ttl

bash scripts/evaluate.sh
python validate.py --compare

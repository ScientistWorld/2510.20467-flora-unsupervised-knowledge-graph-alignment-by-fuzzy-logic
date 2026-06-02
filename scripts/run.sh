#!/bin/bash
# Run the next FLORA reproduction increment: OpenEA D-W-15K-V2 with
# identity literal initialization, matching the paper's no-literal-similarity
# ablation protocol.

set -e

cd /home/user

mkdir -p checkpoints/flora_identity method/FLORA/save
export FLORA_WORKERS="${FLORA_WORKERS:-4}"

cd /home/user/method/FLORA/src
python main.py \
  --dataset ../../../data/downloads/OpenEA/OpenEA_dataset_v2.0/D_W_15K_V2/ \
  --embedding /home/user/data/downloads/OpenEA/emb/D_W_15K_V2_identity/ \
  --string_identity True \
  --alpha 3.0 \
  --init 0.7 \
  --epsilon 0.01 \
  --output openea_dw15k_v2_without_literal_similarity.ttl

cd /home/user
cp method/FLORA/save/openea_dw15k_v2_without_literal_similarity.ttl \
  checkpoints/flora_identity/openea_dw15k_v2_without_literal_similarity.ttl

bash scripts/evaluate.sh
python validate.py --compare

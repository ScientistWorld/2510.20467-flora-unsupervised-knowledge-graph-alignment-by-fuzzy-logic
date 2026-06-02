#!/bin/bash
# Run the next FLORA paper ablation and re-score all available artifacts.

set -e

cd /home/user

mkdir -p checkpoints/flora_identity method/FLORA/save
export FLORA_WORKERS="${FLORA_WORKERS:-4}"

if [ ! -d data/downloads/OpenEA/OpenEA_dataset_v2.0/D_Y_15K_V2 ]; then
  echo "Missing OpenEA D_Y_15K_V2. Run scripts/download.sh on the internet-enabled node first." >&2
  exit 1
fi

cd /home/user/method/FLORA/src
python main.py \
  --dataset ../../../data/downloads/OpenEA/OpenEA_dataset_v2.0/D_Y_15K_V2/ \
  --embedding /home/user/data/downloads/OpenEA/emb/D_Y_15K_V2_identity/ \
  --string_identity True \
  --alpha 3.0 \
  --init 0.7 \
  --epsilon 0.01 \
  --output openea_dy15k_v2_without_literal_similarity.ttl

cd /home/user
cp method/FLORA/save/openea_dy15k_v2_without_literal_similarity.ttl \
  checkpoints/flora_identity/openea_dy15k_v2_without_literal_similarity.ttl

bash scripts/evaluate.sh
bash scripts/evaluate_train.sh
bash scripts/evaluate_test.sh
python validate.py --compare

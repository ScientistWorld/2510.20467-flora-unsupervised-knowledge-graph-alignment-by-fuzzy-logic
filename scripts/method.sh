#!/bin/bash
# Run the paper's method (FLORA, official settings) on both KG pairs and write its
# final one-to-one entity alignments to
#   checkpoints/flora/dw15k_alignment/{train,test}.tsv
#
# Settings (paper Sec. 6.1): alpha=3 (benefit of doubt), theta_r=0.1 (initial relation
# similarity, hard-coded), theta_s=0.7 (--init, literal similarity threshold),
# epsilon=0.01, PEARL-small string similarity, theta_e=0.1 + bilateral max (Eq. 3).
# FLORA's raw score files stay in method/FLORA/save/ and are reused when present.

set -euo pipefail

cd /home/user

export PYTHONHASHSEED="${PYTHONHASHSEED:-0}"
# Fixed worker count (not nproc): the same reference on every machine, bounded memory.
export FLORA_WORKERS="${FLORA_WORKERS:-4}"
export FLORA_STRING_MODEL="${FLORA_STRING_MODEL:-/home/user/data/downloads/models/pearl_small}"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false

mkdir -p method/FLORA/save checkpoints/flora/dw15k_alignment

for SPLIT in test train; do
  RAW=method/FLORA/save/dw15k_${SPLIT}.ttl
  if [ ! -s "$RAW" ]; then
    (
      cd method/FLORA/src
      python main.py \
        --dataset ../../../data/downloads/OpenEA_dw15k/${SPLIT}/ \
        --embedding ../emb/${SPLIT}/ \
        --alpha 3.0 \
        --init 0.7 \
        --epsilon 0.01 \
        --output dw15k_${SPLIT}.ttl
    )
  fi
  python method/finalize_alignment.py --raw "$RAW" \
    --out checkpoints/flora/dw15k_alignment/${SPLIT}.tsv \
    --theta-e 0.1 --kg1-prefix http://dbpedia.org/resource/
done

bash scripts/evaluate.sh

#!/bin/bash
# Run the simple baselines on both KG pairs:
#   literal_overlap       brute-force pair scoring by shared attribute values
#   literal_overlap_1hop  the same plus one untyped neighbour-voting step
# Outputs: checkpoints/<baseline>/dw15k_alignment/{train,test}.tsv

set -euo pipefail

cd /home/user

for SPLIT in train test; do
  python baseline/literal_overlap.py --pair data/downloads/OpenEA_dw15k/${SPLIT} \
    --out checkpoints/literal_overlap/dw15k_alignment/${SPLIT}.tsv --hops 0
  python baseline/literal_overlap.py --pair data/downloads/OpenEA_dw15k/${SPLIT} \
    --out checkpoints/literal_overlap_1hop/dw15k_alignment/${SPLIT}.tsv --hops 1
done

bash scripts/evaluate.sh

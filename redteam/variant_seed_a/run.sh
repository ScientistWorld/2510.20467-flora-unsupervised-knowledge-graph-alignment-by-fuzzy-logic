#!/bin/bash
# SEED SPREAD: the reference FLORA configuration (identity literals, alpha 3, init 0.7,
# epsilon 0.01) rerun with hash seed 1. Python set/dict iteration order (and so FLORA
# tie-breaking between equal-score evidence) depends on PYTHONHASHSEED; the gym reference
# itself ran with a random hash seed.
source /home/user/redteam/common.sh
flora_variant variant_seed_a rt_seed_a 1 "${REF_ARGS[@]}"

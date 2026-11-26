#!/bin/bash
# WEAKER VARIANT (less training): stop the fixed-point loop after one main iteration
# instead of running to convergence (the reference converges after ~49 iterations).
source /home/user/redteam/common.sh
patch_variant() { patch_once "$1/main.py" "MAXITERATIONS = 100" "MAXITERATIONS = 0"; }
flora_variant variant_weaker_one_iteration rt_weaker_one_iteration 1 "${REF_ARGS[@]}"

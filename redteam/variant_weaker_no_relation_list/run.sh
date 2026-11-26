#!/bin/bash
# WEAKER VARIANT (key idea removed): the paper's "w/o list of relations" ablation
# (Table 4: D-W-15K-V1 F1 0.893 -> 0.721). Entity rules may use relation lists of
# length 1 only, so FLORA propagates through single triples like PARIS.
source /home/user/redteam/common.sh
patch_variant() { patch_once "$1/align.py" "gramN = min(20, maxCount)" "gramN = min(1, maxCount)"; }
flora_variant variant_weaker_no_relation_list rt_weaker_no_relation_list 1 "${REF_ARGS[@]}"

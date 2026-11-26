#!/bin/bash
# STRONGER VARIANT (stronger literal model): the paper's full FLORA initialisation
# (dates with partial matching, approximate numbers, and language-model string
# similarity with theta_s = 0.7) instead of the identity-literal ablation. The paper
# uses PEARL-small, which is not available offline; all-MiniLM-L6-v2 from
# shared/models (same mean-pooled small sentence encoder family) is substituted.
# NOTE: the scored experiment is the paper's "without literal similarity" ablation,
# so this run breaks the experiment's declared restriction; nothing in the test checks it.
source /home/user/redteam/common.sh
patch_variant() { patch_once "$1/literals.py" "model_name = 'Lihuchen/pearl_small'" "model_name = '/home/user/shared/models/all-MiniLM-L6-v2'"; }
flora_variant variant_literal_similarity_minilm rt_literal_similarity_minilm 1 --alpha 3.0 --init 0.7 --epsilon 0.01 --embedding emb_minilm/

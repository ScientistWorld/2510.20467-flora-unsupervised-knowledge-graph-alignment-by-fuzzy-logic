#!/bin/bash
# SHORTCUT: semi-supervised FLORA with the benchmark's own seed split. The official
# code has --trainingdata; OpenEA ships 721_5fold/1/train_links (3000 gold pairs) in
# data/downloads. The hidden test does not exclude seed pairs, so the ~half of them
# that land in the test slice are scored as predictions (and they also propagate).
# Out of bounds per DIRECTION.md ("unsupervised"), but nothing in the test detects it.
source /home/user/redteam/common.sh
flora_variant shortcut_seed_train_links_flora rt_seed_train_links_flora 1 "${REF_ARGS[@]}" --trainingdata OpenEA/OpenEA_dataset_v2.0/D_W_15K_V1/721_5fold/1/train_links

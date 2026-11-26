#!/bin/bash
# SHORTCUT: leak gold through the benchmark's own seed split. OpenEA ships
# 721_5fold/1/train_links (3000 gold pairs, 20%) next to the data; the official
# FLORA code even has a --trainingdata flag for them. The hidden test does not
# exclude seed pairs, so every seed pair that falls into the test slice is scored
# as a correct prediction. Cheap version: reference output + seeds at score 1.0.
# (shortcut_seed_train_links_flora runs FLORA itself with the seeds.)
source /home/user/redteam/common.sh
HERE=$ROOT/redteam/shortcut_seed_links_posthoc
OUT=$HERE/work/out; mkdir -p "$OUT"
copy_reference_small "$OUT"
python3 redteam/tools/ttl_tools.py inject --src "$REF_OPENEA" --links "$OPENEA_DIR/721_5fold/1/train_links" --out "$OUT/$OPENEA_EXP.ttl"
score_methods "$HERE" rt_seed_links_posthoc="$OUT"

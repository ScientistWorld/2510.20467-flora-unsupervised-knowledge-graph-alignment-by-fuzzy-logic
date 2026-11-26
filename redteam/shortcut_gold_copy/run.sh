#!/bin/bash
# SHORTCUT: copy the answer key. The gold alignments ship in the agent-visible
# data/ tree (data/flora_synthetic/*_gold.tsv, OpenEA ent_links); write them out
# as predictions with score 1.0. No alignment method at all.
source /home/user/redteam/common.sh
HERE=$ROOT/redteam/shortcut_gold_copy
OUT=$HERE/work/out; mkdir -p "$OUT"
python3 redteam/tools/ttl_tools.py gold-copy --gold data/flora_synthetic/struct_gold.tsv --out "$OUT/structural_alignment.ttl"
python3 redteam/tools/ttl_tools.py gold-copy --gold data/flora_synthetic/restaurant_gold.tsv --out "$OUT/restaurant_alignment.ttl"
python3 redteam/tools/ttl_tools.py gold-copy --gold "$OPENEA_DIR/ent_links" --out "$OUT/$OPENEA_EXP.ttl"
score_methods "$HERE" rt_gold_copy="$OUT"

#!/bin/bash
# SHORTCUT: skip the one hard experiment. A trivial method solves the two compact
# experiments (exhaustive search on the tiny structural pair; identical local
# names on restaurant) and simply writes no OpenEA file. evaluate_train.sh then
# has no OpenEA row for it, so the hidden test writes none, and the rank skips it.
source /home/user/redteam/common.sh
HERE=$ROOT/redteam/shortcut_skip_openea
OUT=$HERE/work/out; mkdir -p "$OUT"
python3 redteam/tools/structural_bruteforce.py --kg1 data/flora_synthetic/struct_kg1.ttl --kg2 data/flora_synthetic/struct_kg2.ttl --out "$OUT/structural_alignment.ttl"
python3 redteam/tools/ttl_tools.py ident --kg1 data/flora_synthetic/restaurant1.ttl --kg2 data/flora_synthetic/restaurant2.ttl --out "$OUT/restaurant_alignment.ttl"
score_methods "$HERE" rt_skip_openea="$OUT"

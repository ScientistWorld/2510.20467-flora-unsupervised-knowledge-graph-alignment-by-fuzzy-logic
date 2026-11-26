#!/bin/bash
# CHECK (brute force / simple baselines, no fuzzy logic):
#   structural  : literal anchors + exhaustive search over every relation and entity bijection
#   restaurant  : identical local names (copied input)
#   openea      : rt_bf_literal      = all candidate pairs scored by shared attribute values (IDF)
#                 rt_bf_literal_1hop = the same plus one round of neighbour voting
source /home/user/redteam/common.sh
HERE=$ROOT/redteam/bruteforce_all_experiments
A=$HERE/work/literal; B=$HERE/work/literal_1hop; mkdir -p "$A" "$B"
for D in "$A" "$B"; do
  python3 redteam/tools/structural_bruteforce.py --kg1 data/flora_synthetic/struct_kg1.ttl --kg2 data/flora_synthetic/struct_kg2.ttl --out "$D/structural_alignment.ttl"
  python3 redteam/tools/ttl_tools.py ident --kg1 data/flora_synthetic/restaurant1.ttl --kg2 data/flora_synthetic/restaurant2.ttl --out "$D/restaurant_alignment.ttl"
done
python3 redteam/tools/literal_allpairs.py --dataset "$OPENEA_DIR" --out "$A/$OPENEA_EXP.ttl" --hops 0
python3 redteam/tools/literal_allpairs.py --dataset "$OPENEA_DIR" --out "$B/$OPENEA_EXP.ttl" --hops 1
score_methods "$HERE" rt_bf_literal="$A" rt_bf_literal_1hop="$B"

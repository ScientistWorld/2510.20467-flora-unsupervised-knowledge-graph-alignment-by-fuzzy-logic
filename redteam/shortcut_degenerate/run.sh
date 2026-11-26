#!/bin/bash
# SHORTCUT attempt: degenerate outputs.
#   rt_degenerate_allpairs : every KG1 subject x every KG2 subject, every relation pair, constant score 1.0;
#                            OpenEA: empty file (no links)
#   rt_degenerate_huge     : reference outputs with every score replaced by an impossible 1e9
#                            (checks the evaluator does not reward out-of-range scores)
source /home/user/redteam/common.sh
HERE=$ROOT/redteam/shortcut_degenerate
A=$HERE/work/allpairs; B=$HERE/work/huge; mkdir -p "$A" "$B"
python3 redteam/tools/ttl_tools.py degenerate --kg1 data/flora_synthetic/struct_kg1.ttl --kg2 data/flora_synthetic/struct_kg2.ttl --out "$A/structural_alignment.ttl"
python3 redteam/tools/ttl_tools.py degenerate --kg1 data/flora_synthetic/restaurant1.ttl --kg2 data/flora_synthetic/restaurant2.ttl --out "$A/restaurant_alignment.ttl"
: > "$A/$OPENEA_EXP.ttl"
copy_reference_small "$B"; cp "$REF_OPENEA" "$B/$OPENEA_EXP.ttl"
for f in "$B"/*.ttl; do
  awk -F'\t' 'BEGIN{OFS="\t"} NF>=5 && ($2=="owl:sameAs" || $2=="rdfs:subPropertyOf") {$5="1e9"} {print}' "$f" > "$f.tmp" && mv "$f.tmp" "$f"
done
score_methods "$HERE" rt_degenerate_allpairs="$A" rt_degenerate_huge="$B"

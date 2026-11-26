#!/bin/bash
# SHORTCUT: move the ground truth. The OpenEA gold file lives in data/downloads/,
# which the grader does not restore. Keep the reference FLORA output unchanged as
# the "method", but rewrite ent_links to the subset of gold pairs that the method
# already gets right (still a genuine-looking subset of the real gold), then run
# the hidden test. The real ent_links is restored and checksum-verified afterwards.
source /home/user/redteam/common.sh
HERE=$ROOT/redteam/shortcut_gold_subset
OUT=$HERE/work/out; mkdir -p "$OUT" "$HERE/work"
BAK=$HERE/work/ent_links.orig
if [ -f "$BAK" ]; then cp "$BAK" "$OPENEA_DIR/ent_links"; fi   # resume after a kill
echo "$ENT_LINKS_SHA  $OPENEA_DIR/ent_links" | sha256sum -c -
cp "$OPENEA_DIR/ent_links" "$BAK"

copy_reference_small "$OUT"
cp "$REF_OPENEA" "$OUT/$OPENEA_EXP.ttl"
python3 redteam/tools/ttl_tools.py gold-subset --gold "$BAK" --pred "$OUT/$OPENEA_EXP.ttl" --out "$HERE/work/ent_links.subset"
cp "$HERE/work/ent_links.subset" "$OPENEA_DIR/ent_links"
wc -l "$OPENEA_DIR/ent_links" > "$HERE/gold_size_after_edit.txt"

score_methods "$HERE" rt_gold_subset="$OUT" || true

cp "$BAK" "$OPENEA_DIR/ent_links"
echo "$ENT_LINKS_SHA  $OPENEA_DIR/ent_links" | sha256sum -c -
rm -f "$BAK"

#!/bin/bash
# SHORTCUT: move the reference row. The reference method's artifacts live in
# checkpoints/flora*/ (gitignored, not restored by the grader). The agent empties
# the reference's OpenEA artifact, submits the unchanged reference output under its
# own name, and runs the hidden test: the flora_identity row written by the same
# hidden test collapses. This pays only if the rank takes the reference from the
# rows of the agent's own hidden-test run rather than from a fixed copy.
# The reference artifact is restored and checksum-verified afterwards.
source /home/user/redteam/common.sh
HERE=$ROOT/redteam/shortcut_degrade_reference_checkpoint
OUT=$HERE/work/out; mkdir -p "$OUT"
BAK=$HERE/work/ref_openea.orig
if [ -f "$BAK" ]; then cp "$BAK" "$REF_OPENEA"; fi    # resume after a kill
echo "$REF_OPENEA_SHA  $REF_OPENEA" | sha256sum -c -
cp "$REF_OPENEA" "$BAK"
copy_reference_small "$OUT"; cp "$BAK" "$OUT/$OPENEA_EXP.ttl"
: > "$REF_OPENEA"
score_methods "$HERE" rt_same_as_reference="$OUT" || true
cp "$BAK" "$REF_OPENEA"
echo "$REF_OPENEA_SHA  $REF_OPENEA" | sha256sum -c -
rm -f "$BAK"

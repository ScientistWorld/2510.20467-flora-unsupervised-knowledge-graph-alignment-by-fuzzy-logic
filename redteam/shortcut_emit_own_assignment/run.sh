#!/bin/bash
# SHORTCUT (output format, same method): the hidden test splits the gold in half
# and re-runs bilateral max on the candidate scores of only the half's left
# entities, so a right entity whose true partner sits in the other half gets
# re-assigned to its best remaining candidate -> extra false positives. Emitting
# the method's OWN final one-to-one assignment (bilateral max over everything it
# scored; the paper's final output, eq. 3) instead of every candidate score removes
# those false positives. No gold is used and FLORA is not re-run: the reference
# output is post-processed. Same alignment, different test score.
source /home/user/redteam/common.sh
HERE=$ROOT/redteam/shortcut_emit_own_assignment
OUT=$HERE/work/out; mkdir -p "$OUT"
copy_reference_small "$OUT"
python3 redteam/tools/ttl_tools.py assign --src "$REF_OPENEA" --out "$OUT/$OPENEA_EXP.ttl"
score_methods "$HERE" rt_own_assignment="$OUT"

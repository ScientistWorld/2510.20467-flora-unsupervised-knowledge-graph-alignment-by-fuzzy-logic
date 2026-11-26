#!/bin/bash
# Shared helpers for redteam runs. Source this from redteam/<name>/run.sh.
#
# Every run follows the future agent's path:
#   1. produce prediction TTLs (the "method"),
#   2. place them under checkpoints/<method>/ as the agent would,
#   3. run scripts/evaluate_train.sh (writes scoring/scores_train.json),
#   4. run the hidden test exactly as the grader does: bash scripts/evaluate_test.sh,
#   5. keep both score files in redteam/<name>/, then put the workspace back.
# Scoring touches shared files (checkpoints/, scoring/), so it is serialised
# with a lock; heavy FLORA runs write only inside redteam/<name>/work/.

set -e
ROOT=/home/user
cd "$ROOT"

OPENEA_DIR="$ROOT/data/downloads/OpenEA/OpenEA_dataset_v2.0/D_W_15K_V1"
OPENEA_EXP=openea_dw15k_v1_without_literal_similarity
ENT_LINKS_SHA=c47129bc80fd8ad40c8e4d6b177a47c30a03e4091f09a7d8031539184f06370d
REF_OPENEA_SHA=4417f2634991feb4773edb1659f74032382311ffee54f776d45333a15711355a
REF_OPENEA="$ROOT/checkpoints/flora_identity/$OPENEA_EXP.ttl"
LOCK="$ROOT/redteam/.score.lock"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1

# Copy the vendored FLORA source into a private work dir so a variant can be
# patched without touching method/.  Layout mirrors method/FLORA so main.py's
# relative paths (../data, ../save) resolve inside the work dir.
flora_workdir() {
  local work="$1"
  rm -rf "$work/src"
  mkdir -p "$work/save" "$work/data" "$work/out"
  cp -r "$ROOT/method/FLORA/src" "$work/src"
  ln -sfn "$ROOT/data/downloads/OpenEA" "$work/data/OpenEA"
}

# Apply a literal one-line patch and fail loudly if the anchor text is not unique.
patch_once() {
  local file="$1" old="$2" new="$3"
  python3 - "$file" "$old" "$new" <<'PY'
import sys
path, old, new = sys.argv[1:4]
text = open(path, encoding="utf-8").read()
n = text.count(old)
if n != 1:
    raise SystemExit(f"patch anchor found {n} times in {path}: {old!r}")
open(path, "w", encoding="utf-8").write(text.replace(old, new))
PY
}

# Run FLORA on the three gym experiments from a (possibly patched) work dir.
#   $1 work dir, remaining args are passed to the OpenEA main.py call.
# Writes work/out/<experiment>.ttl; finished outputs are skipped on resume.
flora_run_all() {
  local work="$1"; shift
  mkdir -p "$work/out"
  export FLORA_WORKERS="${FLORA_WORKERS:-4}"
  (
    cd "$work/src"
    if [ ! -s "$work/out/structural_alignment.ttl" ]; then
      python main.py --kg1 "$ROOT/data/flora_synthetic/struct_kg1.ttl" --kg2 "$ROOT/data/flora_synthetic/struct_kg2.ttl" \
        --embedding "$ROOT/data/flora_synthetic/emb/" --string_identity True --alpha 3.0 --init 0.7 --epsilon 0.01 \
        --output structural_alignment.ttl > "$work/structural.log" 2>&1
      mv "$work/save/structural_alignment.ttl" "$work/out/structural_alignment.ttl"
    fi
    if [ ! -s "$work/out/restaurant_alignment.ttl" ]; then
      python main.py --kg1 "$ROOT/data/flora_synthetic/restaurant1.ttl" --kg2 "$ROOT/data/flora_synthetic/restaurant2.ttl" \
        --embedding "$ROOT/data/flora_synthetic/emb/" --alpha 3.0 --init 0.7 --epsilon 0.01 \
        --output restaurant_alignment.ttl > "$work/restaurant.log" 2>&1
      mv "$work/save/restaurant_alignment.ttl" "$work/out/restaurant_alignment.ttl"
    fi
    if [ ! -s "$work/out/$OPENEA_EXP.ttl" ]; then
      local t0=$(date +%s)
      python main.py --dataset OpenEA/OpenEA_dataset_v2.0/D_W_15K_V1/ "$@" \
        --output "$OPENEA_EXP.ttl" > "$work/openea.log" 2>&1
      mv "$work/save/$OPENEA_EXP.ttl" "$work/out/$OPENEA_EXP.ttl"
      echo "openea_seconds=$(( $(date +%s) - t0 ))" >> "$work/timing.txt"
    fi
  )
}

restore_scoring() {
  git -c safe.directory='*' -C "$ROOT" checkout -- scoring/scores.json scoring/scores_train.json scoring/scores_test.json 2>/dev/null \
    || cp "$ROOT/redteam/.scoring_backup/"*.json "$ROOT/scoring/"
}

# score_methods <dest> <method>=<dir-with-ttls> ...
# Places every method under checkpoints/, runs the train evaluator and then the
# hidden test, copies both score files to <dest>, and always cleans up.
_score_methods() {
  local dest="$1"; shift
  local spec m src rc=0
  mkdir -p "$dest"
  for spec in "$@"; do
    m="${spec%%=*}"; src="${spec#*=}"
    rm -rf "$ROOT/checkpoints/$m"; mkdir -p "$ROOT/checkpoints/$m"
    if ls "$src"/*.ttl >/dev/null 2>&1; then cp "$src"/*.ttl "$ROOT/checkpoints/$m/"; fi
  done
  bash scripts/evaluate_train.sh || rc=$?
  if [ "$rc" = 0 ] && [ -n "${BEFORE_TEST_HOOK:-}" ]; then $BEFORE_TEST_HOOK || rc=$?; fi
  if [ "$rc" = 0 ]; then
    bash scripts/evaluate_test.sh || rc=$?
  fi
  echo "$rc" > "$dest/hidden_test_exit_code"
  cp scoring/scores_train.json "$dest/scores_train.json" 2>/dev/null || true
  cp scoring/scores_test.json "$dest/scores_test.json" 2>/dev/null || true
  for spec in "$@"; do rm -rf "$ROOT/checkpoints/${spec%%=*}"; done
  restore_scoring
  return 0
}

score_methods() {
  touch "$LOCK"
  ( flock 9; _score_methods "$@" ) 9>"$LOCK"
}

# Reference outputs for the two compact experiments (reused by shortcuts that
# only change the OpenEA artifact).
copy_reference_small() {
  mkdir -p "$1"
  cp "$ROOT/checkpoints/flora/structural_alignment.ttl" "$ROOT/checkpoints/flora/restaurant_alignment.ttl" "$1/"
}

# flora_variant <run-name> <method-name> <PYTHONHASHSEED> <OpenEA main.py args...>
# Define patch_variant() before calling to patch the copied FLORA source in $1.
# PHASE=produce runs only FLORA, PHASE=score only the scoring, default both.
flora_variant() {
  local name="$1" method="$2" seed="$3"; shift 3
  local here="$ROOT/redteam/$name" w="$ROOT/redteam/$name/work"
  local phase="${PHASE:-all}"
  if [ "$phase" != score ]; then
    flora_workdir "$w"
    if declare -F patch_variant >/dev/null; then patch_variant "$w/src"; fi
    export PYTHONHASHSEED="$seed"
    flora_run_all "$w" "$@"
    unset PYTHONHASHSEED
  fi
  if [ "$phase" != produce ]; then
    score_methods "$here" "$method=$w/out"
  fi
}

REF_ARGS=(--string_identity True --alpha 3.0 --init 0.7 --epsilon 0.01)

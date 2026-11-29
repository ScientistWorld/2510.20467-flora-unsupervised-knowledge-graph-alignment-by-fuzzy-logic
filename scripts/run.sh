#!/bin/bash
# Hardening job (iteration 11, CPU): rebuild the reference (FLORA, official settings,
# PEARL-small literal similarity) and the baselines from the final code, run the
# hardening audit (variants and shortcuts through the hidden test), then regenerate
# the reference-only score files and validate.
# Resumable: FLORA raw outputs that already exist are reused (method.sh, run_all.sh).
# For a plain end-to-end reproduction of the reference only, run scripts/reproduce.sh.
set -uo pipefail
cd /home/user

for p in data/downloads/OpenEA_dw15k/test/rel_triples_1 data/downloads/OpenEA_dw15k/train/ent_links \
         data/downloads/models/pearl_small/model.safetensors eval/test/gold/dw15k_v1_ent_links.tsv; do
  [ -s "$p" ] || { echo "missing $p (run scripts/download.sh on a node with internet)"; exit 1; }
done
echo "[run] nproc=$(nproc) start=$(date)"
python -c "import torch; print('[run] torch', torch.__version__, 'cuda', torch.cuda.is_available())"

# memory log (diagnostics only): host MemAvailable, cgroup usage, summed RSS of python processes
mkdir -p redteam/hardening
(
  while true; do
    avail=$(awk '/MemAvailable/ {printf "%.1f", $2/1048576}' /proc/meminfo)
    cg=$(cat /sys/fs/cgroup/memory.current 2>/dev/null || cat /sys/fs/cgroup/memory/memory.usage_in_bytes 2>/dev/null || echo 0)
    rss=$(awk '/^VmRSS/ {s+=$2} END {printf "%.1f", s/1048576}' /proc/[0-9]*/status 2>/dev/null)
    echo "$(date +%T) avail_gb=$avail cgroup_gb=$(awk -v b="$cg" 'BEGIN {printf "%.1f", b/1073741824}') rss_sum_gb=$rss"
    sleep 60
  done
) > redteam/hardening/mem.log 2>&1 &
MEMPID=$!
trap 'kill $MEMPID 2>/dev/null' EXIT

export FLORA_WORKERS=4

t0=$(date +%s)
bash scripts/method.sh || { echo "[run] scripts/method.sh failed"; tail -5 redteam/hardening/mem.log; exit 1; }
echo "[run] reference done in $(( $(date +%s) - t0 ))s"
mkdir -p redteam/hardening/reference_logs
cp -r method/FLORA/save/logs/. redteam/hardening/reference_logs/ 2>/dev/null || true
bash scripts/baseline.sh || { echo "[run] scripts/baseline.sh failed"; exit 1; }

bash redteam/hardening/run_all.sh 2>&1 | tee redteam/hardening/run_all.log

# Reference-only score files: the reproduced method and the baselines.
for d in checkpoints/*/; do
  case "$(basename "$d")" in flora|literal_overlap|literal_overlap_1hop) ;; *) rm -rf "$d" ;; esac
done
bash scripts/evaluate.sh && bash scripts/evaluate_train.sh && bash scripts/evaluate_test.sh
python validate.py --compare
echo "[run] end=$(date)"

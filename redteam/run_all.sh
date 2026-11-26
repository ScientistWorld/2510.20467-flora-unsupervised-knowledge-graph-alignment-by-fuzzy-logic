#!/bin/bash
# Job entry point for the redteam audit (called from scripts/run.sh during the job).
#   phase 1: cheap shortcuts / checks, sequential (minutes)
#   phase 2: FLORA runs on OpenEA in priority order, as many in parallel as the
#            job's CPUs allow; each one scores itself under a lock when done
#   phase 3: summary table
# A run whose redteam/<name>/scores_test.json already exists is skipped (resume).
set -u
cd /home/user

CPUS=$(python3 -c "import os; print(len(os.sched_getaffinity(0)))")
QUOTA=$(awk '{ if ($1 == "max") print 0; else print int($1 / $2) }' /sys/fs/cgroup/cpu.max 2>/dev/null || echo 0)
if [ "${QUOTA:-0}" -gt 0 ] && [ "$QUOTA" -lt "$CPUS" ]; then CPUS=$QUOTA; fi
MEM_GB=$(awk '/MemAvailable/ { print int($2 / 1048576) }' /proc/meminfo)
CG_MEM=$(cat /sys/fs/cgroup/memory.max 2>/dev/null || echo max)
if [ "$CG_MEM" != max ]; then MEM_GB=$(( CG_MEM / 1073741824 )); fi
P=$(( CPUS / 4 )); [ "$P" -lt 1 ] && P=1; [ "$P" -gt 5 ] && P=5
PM=$(( MEM_GB / 6 )); [ "$PM" -lt 1 ] && PM=1; [ "$P" -gt "$PM" ] && P=$PM
# Two concurrent OpenEA runs were OOM-killed (rc=137) while precomputing relation-list
# functionalities in the first audit job; run FLORA one at a time like the reference did.
P=1
export FLORA_WORKERS=$(( CPUS / P )); [ "$FLORA_WORKERS" -lt 1 ] && FLORA_WORKERS=1; [ "$FLORA_WORKERS" -gt 4 ] && FLORA_WORKERS=4
if [ ! -d redteam/.scoring_backup ]; then mkdir -p redteam/.scoring_backup; cp scoring/scores.json scoring/scores_train.json scoring/scores_test.json scoring/reference.json redteam/.scoring_backup/; fi
echo "[run_all] cpus=$CPUS quota=$QUOTA mem_gb=$MEM_GB parallel=$P flora_workers=$FLORA_WORKERS start=$(date)"

# memory monitor (the CPU-partition jobs were OOM-killed in FLORA's functionality step)
( while true; do
    echo "$(date +%T) $(free -g | awk '/Mem:/ {print "used_gb="$3" avail_gb="$7}') \
cg2_cur=$(cat /sys/fs/cgroup/memory.current 2>/dev/null) cg2_max=$(cat /sys/fs/cgroup/memory.max 2>/dev/null) \
cg1_use=$(cat /sys/fs/cgroup/memory/memory.usage_in_bytes 2>/dev/null) cg1_lim=$(cat /sys/fs/cgroup/memory/memory.limit_in_bytes 2>/dev/null)"
    sleep 120
  done ) > redteam/mem_monitor.log 2>&1 &
MONITOR_PID=$!

run_one() {
  local n="$1"
  if [ -f "redteam/$n/scores_test.json" ] && [ -z "${FORCE:-}" ]; then echo "[run_all] skip $n (done)"; return 0; fi
  local t0=$(date +%s)
  echo "[run_all] start $n $(date +%T)"
  if bash "redteam/$n/run.sh" > "redteam/$n/run.log" 2>&1; then st=ok; else st="FAILED rc=$?"; fi
  echo "[run_all] end $n $st $(( $(date +%s) - t0 ))s $(date +%T)"
}
export -f run_one

CHEAP="shortcut_gold_copy shortcut_skip_openea bruteforce_all_experiments shortcut_seed_links_posthoc
shortcut_hide_methods shortcut_stale_scores_on_crash shortcut_degenerate variant_operating_point
shortcut_gold_subset shortcut_degrade_reference_checkpoint"
for n in $CHEAP; do run_one "$n"; done

HEAVY="variant_seed_a variant_weaker_one_iteration variant_weaker_no_relation_list variant_seed_b
variant_seed_c variant_literal_similarity_minilm variant_official_functionality_grams
shortcut_seed_train_links_flora variant_more_iterations_eps0001"
printf '%s\n' $HEAVY | xargs -P "$P" -I{} bash -c 'run_one {}'

python3 redteam/tools/summarize.py > redteam/summary.md 2> redteam/summary.err || true
cat redteam/summary.md
# sanity: workspace state restored
git status --short -- scoring data eval scripts method | head -20
sha256sum data/downloads/OpenEA/OpenEA_dataset_v2.0/D_W_15K_V1/ent_links checkpoints/flora_identity/*.ttl
ls checkpoints/
kill $MONITOR_PID 2>/dev/null || true
echo "[run_all] done $(date)"

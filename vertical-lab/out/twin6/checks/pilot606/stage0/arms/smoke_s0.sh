#!/bin/bash
# Stage 0 (PR 606): smoke runs of the new arms through the pilot's own job script, one process at a time, each under the
# pilot's cap and environment. Console logs go to logs/; run directories to /tmp/s0arms (not kept: rows of a short run).
#   bash out/twin6/checks/pilot606/stage0/arms/smoke_s0.sh "LAB ARM DAYS HOURS [SEED]" ...
# HOURS is pilot606's own wall-clock checkpoint (a run still going then stops and saves). SEED defaults to 0. Round 6b's
# literature search holds every planner back for a drawn delay (seed 0: aluminum 44.6 days, copper 61.8; seed 1: 30.8
# and 19.8; seed 2: 20.8 and 67.2), so a short smoke run picks a seed whose planners start early.
cd "$(dirname "$0")/../../../../../.." || exit 1          # vertical-lab
LOGS=out/twin6/checks/pilot606/stage0/arms/logs
mkdir -p "$LOGS" /tmp/s0arms
for spec in "$@"; do
  set -- $spec
  LAB=$1; ARM=$2; DAYS=$3; HOURS=$4; SEED=${5:-0}
  NAME=${LAB}_${ARM}_s${SEED}_d${DAYS}
  echo "== $(date -u +%H:%M:%S) start $NAME" >> "$LOGS/queue.txt"
  rm -rf "/tmp/s0arms/$NAME"
  bash -c "ulimit -v 3500000; TWIN_PIN=portable PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 MALLOC_ARENA_MAX=2 /usr/bin/time -v python out/twin6/checks/pilot606/pilot606.py $LAB $ARM $SEED $DAYS /tmp/s0arms/$NAME hours=$HOURS" > "$LOGS/$NAME.txt" 2>&1
  rc=$?
  for f in /tmp/s0arms/$NAME/*.mem.jsonl /tmp/s0arms/$NAME/*.status.json; do
    [ -e "$f" ] && cp "$f" "$LOGS/${NAME}.$(basename "$f" | cut -d. -f2-)"
  done
  echo "== $(date -u +%H:%M:%S) end $NAME rc=$rc" >> "$LOGS/queue.txt"
done

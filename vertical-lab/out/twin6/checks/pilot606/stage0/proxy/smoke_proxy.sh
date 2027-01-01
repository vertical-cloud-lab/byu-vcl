#!/bin/bash
# Decision 10 (PR 606, 2026-12-31): smoke runs of the arms the fitted proxy changed (``tiered``, ``pkgfn3_ga``), through
# stage 0's job script with its options (fast=1, noise fixed, the portable pin), each under the pilot's cap, one
# process each. Console logs and memory/status files go to logs/; run directories to /tmp/s0proxy (not kept: rows of
# short runs).
#   bash out/twin6/checks/pilot606/stage0/proxy/smoke_proxy.sh "LAB ARM DAYS SEED [screen=...]" ...
cd "$(dirname "$0")/../../../../../.." || exit 1          # vertical-lab
LOGS=out/twin6/checks/pilot606/stage0/proxy/logs
mkdir -p "$LOGS" /tmp/s0proxy
for spec in "$@"; do
  set -- $spec
  LAB=$1; ARM=$2; DAYS=$3; SEED=$4; EXTRA=${5:-}
  NAME=${LAB}_${ARM}_s${SEED}_d${DAYS}${EXTRA:+_${EXTRA#screen=}}
  echo "== $(date -u +%H:%M:%S) start $NAME" >> "$LOGS/queue.txt"
  rm -rf "/tmp/s0proxy/$NAME"
  bash -c "ulimit -v 3500000; TWIN_PIN=portable PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 MALLOC_ARENA_MAX=2 /usr/bin/time -v python out/twin6/checks/pilot606/pilot606.py $LAB $ARM $SEED $DAYS /tmp/s0proxy/$NAME hours=2 fast=1 name=$NAME $EXTRA" > "$LOGS/$NAME.txt" 2>&1
  rc=$?
  for f in /tmp/s0proxy/$NAME/*.mem.jsonl /tmp/s0proxy/$NAME/*.status.json; do
    [ -e "$f" ] && cp "$f" "$LOGS/${NAME}.$(basename "$f" | cut -d. -f2-)"
  done
  echo "== $(date -u +%H:%M:%S) end $NAME rc=$rc" >> "$LOGS/queue.txt"
done

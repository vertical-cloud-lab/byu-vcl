#!/bin/bash
# Decision 10 (PR 606, 2026-12-31): the running groups' arms are unchanged. The same short runs through stage 0's job
# script at ac32eba (the commit the running groups were dispatched from; a worktree at /tmp/wt_ac32eba) and at this
# commit, with the same options as their stage-0 jobs (fast=1, noise fixed, the portable pin), each under the pilot's
# cap; same_s0.py then compares the two runs' traces, recommendations and rows.
#   bash out/twin6/checks/pilot606/stage0/proxy/same/same_s0.sh WORKTREE TAG "LAB ARM SEED DAYS" ...
HERE=$(cd "$(dirname "$0")" && pwd)
WT=$1; TAG=$2; shift 2
cd "$WT/vertical-lab" || exit 1
for spec in "$@"; do
  set -- $spec
  LAB=$1; ARM=$2; SEED=$3; DAYS=$4
  NAME=${LAB}_${ARM}_s${SEED}_d${DAYS}
  rm -rf "/tmp/s0same/$TAG/$NAME"; mkdir -p "/tmp/s0same/$TAG"
  bash -c "ulimit -v 3500000; TWIN_PIN=portable PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 MALLOC_ARENA_MAX=2 /usr/bin/time -v python out/twin6/checks/pilot606/pilot606.py $LAB $ARM $SEED $DAYS /tmp/s0same/$TAG/$NAME hours=2 fast=1 name=$NAME" > "$HERE/${TAG}_$NAME.txt" 2>&1
  echo "$TAG $NAME rc=$?" >> "$HERE/queue.txt"
done

#!/bin/bash
# $1 = dir tag, $2 = cap KB, $3 = extra pilot606 options (quoted), rest: env assignments
cd /home/runner/work/byu-vcl/byu-vcl/vertical-lab
TAG=$1; KB=$2; EXTRA=$3; shift 3
export TWIN_PIN=off PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 MALLOC_ARENA_MAX=2
for e in "$@"; do export "$e"; done
( ulimit -v $KB; exec /usr/bin/time -v python out/twin6/checks/pilot606/y5/mem/memdiag_y5.py vertical ${POL:-gpbo7_cal} 0 1826 /tmp/mem/$TAG fast=1 models=30 prune=1 fit_max=0 node_cap=0 gate_rows=900 hours=5.0 save_every=0 mem_restart=0 stop_h=${STOP_H:-9240} name=vertical_${POL:-gpbo7_cal}_s0 $EXTRA ) > /tmp/mem/$TAG/console.log 2>&1
echo "exit $?" >> /tmp/mem/$TAG/console.log

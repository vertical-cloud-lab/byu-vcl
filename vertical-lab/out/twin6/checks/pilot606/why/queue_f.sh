#!/bin/bash
# round 8's own ablation points (round 7's run), then the phantom counterfactual at the conventional lab's seed 1, day 230
cd "$(dirname "$0")/../../../../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 3500000
P="taskset -c 2,3 nice -n 15 /tmp/venv606/bin/python"
W=out/twin6/checks/pilot606/why
$P $W/why606_r7.py 0,1,2,3

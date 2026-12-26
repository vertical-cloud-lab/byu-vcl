#!/bin/bash
# why606's frozen points, second start (fewer points, three variants): queue c. One process, one thread, nice 15, cpus 2-3
# (cpus 0-1 are the step 1 run's), 3.5 GB address-space cap
cd "$(dirname "$0")/../../../../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 3500000
P="taskset -c 2,3 nice -n 15 /tmp/venv606/bin/python"
W=out/twin6/checks/pilot606/why
$P $W/why606.py frozen vertical_gpbo7_s0 240,280,320,360 0,1,2,3 full,score_gp,best_f
$P $W/why606.py frozen conventional_gpbo7_s0 220,300 0,1,2,3 full,score_gp,best_f
$P $W/why606.py frozen conventional_gpbo7_s1 310 0,1,2,3 full,score_gp,best_f

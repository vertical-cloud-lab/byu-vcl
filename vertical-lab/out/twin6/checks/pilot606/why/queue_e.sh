#!/bin/bash
# why606_rand.py at eight frozen points (one process, one thread, nice 15, cpus 2-3, 3.5 GB cap); then the phantom
# counterfactual at the conventional lab's seed 1, day 230 (its frozen point must exist first)
cd "$(dirname "$0")/../../../../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 3500000
P="taskset -c 2,3 nice -n 15 /tmp/venv606/bin/python"
W=out/twin6/checks/pilot606/why
$P $W/why606_rand.py vertical_gpbo7_s0 180,240,280,320 200
$P $W/why606_rand.py vertical_gpbo7_s2 220,300 200
$P $W/why606_rand.py vertical_gpbo7_s3 290 200
$P $W/why606_rand.py conventional_gpbo7_s0 300 200

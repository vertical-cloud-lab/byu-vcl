#!/bin/bash
cd "$(dirname "$0")/../../../../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 3500000
P="taskset -c 2,3 nice -n 15 /tmp/venv606/bin/python out/twin6/checks/pilot606/why/why606_mc.py"
$P vertical_gpbo7_s0 180
$P vertical_gpbo7_s2 260

#!/bin/bash
cd "$(dirname "$0")/../../../../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 3500000
taskset -c 2,3 nice -n 15 /tmp/venv606/bin/python out/twin6/checks/pilot606/why/why606_mc.py r7 214.2917,270.4583,330

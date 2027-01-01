#!/bin/bash
cd /home/runner/work/byu-vcl/byu-vcl/vertical-lab
export TWIN_PIN=off PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 MALLOC_ARENA_MAX=2
python out/twin6/checks/pilot606/pilot606.py conventional gpbo7 0 40 /tmp/s0/savetest/A save_every=0 > /tmp/s0/savetest/A.log 2>&1; echo "A exit $?"
python out/twin6/checks/pilot606/pilot606.py conventional gpbo7 0 40 /tmp/s0/savetest/B save_every=0.004 > /tmp/s0/savetest/B.log 2>&1; echo "B exit $?"
grep -c "saved at day" /tmp/s0/savetest/B.log

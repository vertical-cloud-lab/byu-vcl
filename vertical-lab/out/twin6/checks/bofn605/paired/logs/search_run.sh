#!/bin/bash
# issue 605: search605 at the day-180 dumps (one per lab), nice 5, one thread, 4 GB cap
cd /home/runner/work/byu-vcl/byu-vcl/vertical-lab
ulimit -v 4000000
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for lab in vertical conventional; do
  nice -n 5 /tmp/venv/bin/python out/twin6/checks/bofn605/search605.py /tmp/runs605/freeze/$lab --out /tmp/search605/$lab --only flaime_al_s0_d180 --seeds 2 --ref-seeds 1 > /tmp/search605/$lab/search605.log 2>&1
  echo "exit $?" >> /tmp/search605/$lab/search605.log
done

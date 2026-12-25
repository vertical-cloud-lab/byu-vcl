#!/bin/bash
# issue 605: search605 at the day-214, 244 and 300 dumps as they appear (each point once; search605 skips points done), nice 5
cd /home/runner/work/byu-vcl/byu-vcl/vertical-lab
ulimit -v 4000000
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
stop=$(/tmp/venv/bin/python -c "import calendar; print(calendar.timegm((2026,12,25,20,45,0)))")
while [ "$(date +%s)" -lt "$stop" ]; do
  for lab in vertical conventional; do
    nice -n 5 /tmp/venv/bin/python out/twin6/checks/bofn605/search605.py /tmp/runs605/freeze/$lab --out /tmp/search605/$lab --only s0_d214,s1_d214,s0_d244,s1_d244,s0_d300,s1_d300 --seeds 2 --ref-seeds 1 >> /tmp/search605/$lab/search605.log 2>&1
  done
  /tmp/venv/bin/python -c "import time; time.sleep(300)"
done

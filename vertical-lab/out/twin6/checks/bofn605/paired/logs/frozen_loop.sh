#!/bin/bash
# issue 605: frozen605 on bofn7's frozen points as they appear (days 180, 244, 300, each once its dump 25-40 days later
# exists), until 20:45 UTC; then once more without waiting. Niced below the runs, one thread, 3.5 GB cap.
cd /home/runner/work/byu-vcl/byu-vcl/vertical-lab
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 3500000
stop=$(/tmp/venv/bin/python -c "import calendar; print(calendar.timegm((2026,12,25,20,45,0)))")
while [ "$(date +%s)" -lt "$stop" ]; do
  for lab in vertical conventional; do
    [ -d /tmp/runs605/freeze/$lab ] && nice -n 5 /tmp/venv/bin/python out/twin6/checks/bofn605/frozen605.py /tmp/runs605/freeze/$lab --out /tmp/frozen/$lab --days 180,244,300 --wait-next >> /tmp/runs605/logs/frozen_$lab.log 2>&1
  done
  /tmp/venv/bin/python -c "import time; time.sleep(240)"
done

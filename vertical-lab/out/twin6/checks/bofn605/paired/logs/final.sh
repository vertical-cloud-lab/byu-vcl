#!/bin/bash
# issue 605: after the runs end, gather them and run the analyses (paired605, cost605, frozen605's last pass)
set -u
R=/home/runner/work/byu-vcl/byu-vcl/vertical-lab
cd $R
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 4000000
# gpbo7, automated lab, seed 1: the first run if it reached day 365, else the backup that stopped at the deadline
if [ ! -f /tmp/runs605/rows/vertical_gpbo7_s1.trace.json.xz ] && [ -f /tmp/runs605/rows_backup/vertical_gpbo7_s1.trace.json.xz ]; then
  echo "using the backup of vertical gpbo7 s1"
  cp /tmp/runs605/rows_backup/vertical_gpbo7_s1.* /tmp/runs605/rows/
  mkdir -p /tmp/runs605/decisions_unused
  [ -d /tmp/runs605/decisions/flaime_al_gpbo7_s1 ] && mv /tmp/runs605/decisions/flaime_al_gpbo7_s1 /tmp/runs605/decisions_unused/
  [ -d /tmp/runs605/decisions/onr_cu_gpbo7_s1 ] && mv /tmp/runs605/decisions/onr_cu_gpbo7_s1 /tmp/runs605/decisions_unused/
  mkdir -p /tmp/runs605/decisions/vertical
  for d in /tmp/runs605/decisions_backup/vertical/*_gpbo7_s1; do cp -r $d /tmp/runs605/decisions/vertical/; done
  cp /tmp/runs605/logs/backup_vertical_gpbo7_s1.log /tmp/runs605/logs/vertical_gpbo7_s1.log
fi
rm -rf /tmp/run605dir
/tmp/venv/bin/python out/twin6/checks/bofn605/collect605.py /tmp/runs605 /tmp/run605dir out/twin6/checks/bofn605/paired > /tmp/runs605/logs/collect.out 2>&1
/tmp/venv/bin/python out/twin6/checks/bofn605/paired605.py /tmp/run605dir --out out/twin6/checks/bofn605/paired --targets out/twin6/targets7 > /tmp/runs605/logs/paired605.out 2>&1
/tmp/venv/bin/python out/twin6/checks/bofn605/cost605.py /tmp/run605dir out/twin6/checks/bofn605/paired > /tmp/runs605/logs/cost605.out 2>&1
echo "final.sh done $(date -u +%H:%M:%S)"

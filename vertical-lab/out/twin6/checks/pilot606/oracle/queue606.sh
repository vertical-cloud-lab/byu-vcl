#!/bin/bash
# The oracle's jobs, two at a time, pinned to cpus 2-3 at the lowest priority (the runner is shared with the PR's
# other checks), one thread each, 3.5 GB address space each. Run from vertical-lab/.
# Seeds 0-3 first (their runs exist, so "no run above its oracle" is checked), then 4-7.
cd "$(dirname "$0")/../../../../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
O=out/twin6/checks/pilot606/oracle
jobs=""
for s in 0 1 2 3 4 5 6 7; do for k in flaime_al onr_cu; do
  [ -f $O/search/s${s}_${k}.json ] && continue
  jobs="$jobs $s:$k"
done; done
echo $jobs | tr ' ' '\n' | xargs -P 2 -I{} bash -c 'j={}; s=${j%%:*}; k=${j##*:}; ulimit -v 3500000; taskset -c 2,3 nice -n 19 /tmp/venv606/bin/python '$O'/oracle606.py job $s $k lean > '$O'/logs/job_s${s}_${k}.txt 2>&1; echo "$(date -u +%H:%M:%S) done $s $k rc=$?"'

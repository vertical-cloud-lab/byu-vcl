#!/usr/bin/env bash
# Both of this session's slots ran this queue (queue_here.txt), cells claimed so neither runs one the other has:
# slot A from 01:31 UTC (when its BOFN run ended), slot B from 01:53 (when its pKGFN run ended). It replaced
# run_here.sh's A2/B2 list after SAASBO's first full run died at its 10th step: under `ulimit -v 6000000` its
# acquisition could not allocate 8 MB (JAX's threads each take a glibc malloc arena of address space). From here
# SAASBO runs with MALLOC_ARENA_MAX=2 under an 8 GB cap, as the workflow does.
# The deadline started at 02:35 UTC and was moved with the `.deadline` file while the queue ran (to 02:28 at 01:22,
# back to 02:35 at 01:54 so that SAASBO's kappa = 0 run could start, to 02:30 at 02:14 to leave time for the
# workflow's test and the report); the queue ended at 02:25. After it, by hand: Ax at kappa = 0 seeds 12-19 (slot A)
# and, after the workflow's local test, plain EI at kappa = 1 seeds 1-19 for 8 minutes (slot B); see the consoles.
# Usage: run_queue_here.sh <queue file> <unix time after which no run starts>
set -u
M="$(cd "$(dirname "$0")/../.." && pwd)"
PY=/tmp/msnt-venv/bin/python
RUN="$M/src/msnt606/run_msnt.py"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 MALLOC_ARENA_MAX=2
export XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
queue=$1; deadline=$2
grep -v '^#' "$queue" | while read -r m k seeds need; do
  [ -z "$m" ] && continue
  [ -f "$queue.deadline" ] && deadline=$(cat "$queue.deadline")  # a new deadline, if one was set while it ran
  left=$(( deadline - $(date +%s) - need ))
  if [ "$left" -lt 0 ]; then echo "$(date -u +%H:%M:%S) not started: $m k$k s$seeds (needs about ${need}s a run)"; continue; fi
  cap=4000000; [ "$m" = saasbo ] && cap=8000000
  (ulimit -v $cap; $PY "$RUN" --methods "$m" --kappas "$k" --seeds "$seeds" --out "$M/results" --logs "$M/logs" \
      --stop-after-s "$left")
done

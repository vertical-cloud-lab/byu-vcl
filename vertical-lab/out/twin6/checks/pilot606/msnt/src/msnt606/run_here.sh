#!/usr/bin/env bash
# What this session ran first on its own runner (PR 606, MS&T level), in two slots (at most two processes at once).
#   slot A: the grid, cheapest methods first, all 20 seeds of a method and kappa before the next
#   slot B: one timing run (seed 0) of every method at every kappa, the expensive ones in a fixed order
# Usage: run_here.sh A|B <unix time after which no new cell starts>
#
# What actually ran (UTC, 2026-12-31; console logs in ../../logs/console_slot*.txt):
#   slot A  00:22-00:52  random, random_feasible and researcher, 60 runs each (the researcher's first version; its runs
#                        were later replaced by the revised version's, see msnt606.md); its ax_bo kappa = 0 seed 0 run
#                        had just started and was stopped and discarded, to time the expensive methods first (A2)
#           00:52-00:58  A2: saasbo kappa = 1 seed 0 under a 6 GB cap, which died at its 10th step (out of memory)
#           00:58-       A2: bofn_reuse kappa = 1 seed 0; this script's A2/B2 list was then replaced by
#                        run_queue_here.sh, which slot A ran once that run ended
#   slot B  00:22-00:34  tiered seed 0 at kappa = 1, 0.5 and 0
#           00:34-       `B pkgfn`: pkgfn_twin kappa = 1 seed 0, then run_queue_here.sh
set -u
M="$(cd "$(dirname "$0")/../.." && pwd)"
PY=/tmp/msnt-venv/bin/python
RUN="$M/src/msnt606/run_msnt.py"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
slot=$1; deadline=$2
if [ "$slot" = A2 ] || [ "$slot" = B2 ]; then
  # From about 00:53 UTC both slots work through this one list (cells are claimed, so neither runs one the other
  # has): slot A once random, random_feasible and researcher had all 60 runs, slot B once its pKGFN timing run ended.
  # With wall time at 2-3 times CPU time (load average about 12), the timing runs come before the rest of the grid
  # (instruction 4: time one run of each method at each kappa, then the grid). Each line: method kappa seeds and the
  # seconds one run needs here (no run starts later than that before the deadline).
  while read -r m k seeds need; do
    [ -z "$m" ] && continue
    left=$(( deadline - $(date +%s) - need ))
    if [ "$left" -lt 0 ]; then echo "$(date -u +%H:%M:%S) not started: $m k$k s$seeds (needs about ${need}s a run)"; continue; fi
    cap=4000000; [ "$m" = saasbo ] && cap=6000000
    (ulimit -v $cap; $PY "$RUN" --methods "$m" --kappas "$k" --seeds "$seeds" --out "$M/results" --logs "$M/logs" \
        --stop-after-s "$left")
  done <<'CELLS'
saasbo 1 0 1200
bofn_reuse 1 0 2400
eifn 1 0 1800
ei 1 0 400
ax_bo 1 0-19 200
saasbo 0.5 0 1200
saasbo 0 0 1200
ei 0.5 0 400
ei 0 0 400
ax_bo 0.5 0-19 200
ax_bo 0 0-19 200
eifn 0.5 0 1800
eifn 0 0 1800
bofn_reuse 0.5 0 2400
bofn_reuse 0 0 2400
tiered 1 1-19 400
ei 1 1-19 400
CELLS
elif [ "$slot" = A ]; then
  left=$(( deadline - $(date +%s) ))
  (ulimit -v 4000000; $PY "$RUN" --methods random random_feasible researcher ax_bo tiered ei --kappas 0 0.5 1 --seeds 0-19 \
      --out "$M/results" --logs "$M/logs" --stop-after-s "$left")
  left=$(( deadline - $(date +%s) ))
  # SAASBO's JAX reserves about 4.4 GB of address space (resident peak about 1.9 GB): a 4 GB cap segfaults it
  [ "$left" -gt 600 ] && (ulimit -v 6000000; $PY "$RUN" --methods saasbo --kappas 1 0.5 0 --seeds 1-19 \
      --out "$M/results" --logs "$M/logs" --stop-after-s "$left")
else
  # Slot B first ran tiered seed 0 at kappa = 1, 0.5 and 0 (00:22-00:33 UTC). The runner was loaded far past its 4
  # vCPUs (load average about 12), so wall time ran 2-3 times CPU time, and the list was changed at 00:31 to time the
  # expensive methods first: pkgfn_twin at kappa = 1 (started by hand as soon as tiered's kappa = 0 run ended, as
  # `B pkgfn`), then the cells below.
  if [ "${3:-}" = pkgfn ]; then
    (ulimit -v 4000000; $PY "$RUN" --methods pkgfn_twin --kappas 1 --seeds 0 --out "$M/results" --logs "$M/logs")
  fi
  # cell list: method kappa latest-start-before-deadline-minus-seconds
  while read -r m k need; do
    [ -z "$m" ] && continue
    now=$(date +%s)
    if [ $(( now + need )) -gt "$deadline" ]; then echo "$(date -u +%H:%M:%S) not started: $m k$k (needs about ${need}s)"; continue; fi
    cap=4000000; [ "$m" = saasbo ] && cap=6000000
    (ulimit -v $cap; $PY "$RUN" --methods "$m" --kappas "$k" --seeds 0 --out "$M/results" --logs "$M/logs")
  done <<'CELLS'
saasbo 1 1200
bofn_reuse 1 2000
eifn 1 1500
ei 1 400
saasbo 0.5 1200
saasbo 0 1200
ei 0.5 400
ei 0 400
eifn 0.5 1500
eifn 0 1500
bofn_reuse 0.5 2000
bofn_reuse 0 2000
pkgfn_twin 0.5 4800
pkgfn_twin 0 4800
CELLS
fi

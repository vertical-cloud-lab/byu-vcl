#!/bin/bash
# PR 606 MS&T level, main session (2026-12-31 about 03:35 UTC): SAASBO seed 0 at every kappa re-run after review 2's
# fix (each NUTS fit its own NumPyro key; the first runs used key 0 at every fit)
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 MALLOC_ARENA_MAX=2
export XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
ulimit -v 8000000   # the workflow's MEM_KB for saasbo (6 GB failed the second run in one process)
M=/home/runner/work/byu-vcl/byu-vcl/vertical-lab/out/twin6/checks/pilot606/msnt
exec nice -n 10 /tmp/msnt-venv/bin/python $M/src/msnt606/run_msnt.py --methods saasbo --kappas 0.5 1 --seeds 0 --out $M/results --logs $M/logs

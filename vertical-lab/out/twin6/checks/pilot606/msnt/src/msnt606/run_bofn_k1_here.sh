#!/bin/bash
# PR 606 MS&T level, run by the main session (2026-12-31 from about 02:49 UTC): BOFN with powder reuse at kappa = 1,
# seeds 1-19 (seed 0 ran earlier), in two processes, so that BOFN against standard BO has paired seeds here
# Called twice at about 02:49 UTC, one process each, in the background:
#   run_bofn_k1_here.sh 1,3,5,7,9,11,13,15,17,19 > logs/console_main_bofn_odd.txt 2>&1
#   run_bofn_k1_here.sh 2,4,6,8,10,12,14,16,18 > logs/console_main_bofn_even.txt 2>&1
# Both stopped by --stop-after-s 5400 (no new run after 90 minutes): at 04:29 and 04:30 UTC, after seeds 13 and 16.
# Seeds 15, 17, 18 and 19 then ran at 04:45 UTC, one process each, and finished by 04:58:
#   run_bofn_k1_here.sh <seed> > logs/console_main_bofn_s<seed>.txt 2>&1
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 MALLOC_ARENA_MAX=2
export XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
SEEDS=$1
ulimit -v 4000000
exec /tmp/msnt-venv/bin/python /home/runner/work/byu-vcl/byu-vcl/vertical-lab/out/twin6/checks/pilot606/msnt/src/msnt606/run_msnt.py --methods bofn_reuse --kappas 1 --seeds "$SEEDS" --out /home/runner/work/byu-vcl/byu-vcl/vertical-lab/out/twin6/checks/pilot606/msnt/results --logs /home/runner/work/byu-vcl/byu-vcl/vertical-lab/out/twin6/checks/pilot606/msnt/logs --stop-after-s 5400

#!/bin/bash
# usage: launch7.sh LAB POLICY SEED [extra key=value ...]   (issue 605 runner in the bofn7 worktree, one thread, 3.5 GB cap)
# the worktree is at ce2a9467 (e218c76's engine and bo7) with run605.py's deadline stop copied in; runs still going at
# 20:40 UTC stop at the next simulated day and write their row and trace for the shorter year
lab=$1; pol=$2; seed=$3; shift 3
cd /tmp/wt_bofn/vertical-lab
export TWIN_ACQOPT_LOG=/tmp/runs605/decisions/$lab OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 TWIN605_FREEZE=/tmp/runs605/freeze/$lab:150,180,214,244,270,300,330,360 TWIN605_STOP_AT=${TWIN605_STOP_AT:-1798231200}
ulimit -v 3500000
exec /tmp/venv/bin/python out/twin6/checks/bofn605/run605.py $lab $pol $seed 365 /tmp/runs605/rows/${lab}_${pol}_s${seed} a7=edge,lots,targets "$@"

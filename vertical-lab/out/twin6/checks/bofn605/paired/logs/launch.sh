#!/bin/bash
# usage: launch.sh LAB POLICY SEED [extra key=value ...]   (runs in the pinned worktree, one thread, 3.5 GB cap)
lab=$1; pol=$2; seed=$3; shift 3
cd /tmp/wt_runs/vertical-lab
export TWIN_ACQOPT_LOG=/tmp/runs605/decisions/$lab OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 3500000
exec nice -n 5 /tmp/venv/bin/python out/twin6/checks/acqopt591/round7/trace_row.py $lab $pol $seed 365 /tmp/runs605/rows/${lab}_${pol}_s${seed} a7=edge,lots,targets "$@"

#!/bin/bash
# the calphad7 patch must leave a planner without sims alone: random_uniform, 45 days, with and without it
cd /tmp/wt_bofn/vertical-lab
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 3500000
TWIN605_CALPHAD7=1 /tmp/venv/bin/python out/twin6/checks/bofn605/run605.py vertical random_uniform 0 45 /tmp/runs605/chk/with a7=edge,lots,targets > /tmp/runs605/chk/with.log 2>&1
TWIN605_CALPHAD7=0 /tmp/venv/bin/python out/twin6/checks/bofn605/run605.py vertical random_uniform 0 45 /tmp/runs605/chk/without a7=edge,lots,targets > /tmp/runs605/chk/without.log 2>&1
echo done > /tmp/runs605/chk/done

#!/bin/bash
# $1 = tag, $2 = N, $3 = cap KB, rest: prof5y options
cd /home/runner/work/byu-vcl/byu-vcl/vertical-lab
TAG=$1; N=$2; KB=$3; shift 3
mkdir -p /tmp/prof/$TAG
( ulimit -v $KB; export MALLOC_ARENA_MAX=2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1; /usr/bin/time -v python -P out/twin6/checks/pilot606/y5/prof/prof5y.py /tmp/art/state/state/vertical_gpbo7_cal_s0.d365.ckpt.xz $N /tmp/prof/$TAG/out.json "$@" ) > /tmp/prof/$TAG/log.txt 2>&1
echo "rc=$?" >> /tmp/prof/$TAG/log.txt

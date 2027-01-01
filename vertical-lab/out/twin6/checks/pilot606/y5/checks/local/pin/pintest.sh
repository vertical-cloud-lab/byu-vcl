#!/bin/bash
cd /home/runner/work/byu-vcl/byu-vcl/vertical-lab
O=/tmp/pintest/out; rm -rf $O; mkdir -p $O
P="/tmp/venv606/bin/python out/twin6/checks/pilot606/pilot606.py vertical random_uniform 0 1826 $O"
B="hours=1 save_every=0 prune=1 node_cap=0 models=0"
leg() { echo "=== $1"; shift; bash -c "ulimit -v 6000000; $P $B $*" > /tmp/pintest/leg.log 2>&1; rc=$?; grep -E "REFUSED|resuming|fresh" /tmp/pintest/leg.log | cut -c1-400; echo "rc=$rc"; }
leg "1 fresh, gated and exact" fast=1 fit_max=0 gate_rows=900 stop_h=240
leg "2 resume with fast=0: refuse" fast=0 fit_max=0 gate_rows=900 stop_h=480
leg "3 released from the gate to fit_max=1000: allowed" fast=1 fit_max=1000 stop_h=480
leg "4 back to fit_max=0: refuse" fast=1 fit_max=0 stop_h=720
leg "5 the same as leg 3: allowed" fast=1 fit_max=1000 stop_h=720
python3 -c "import json; d=json.load(open('$O/vertical_random_uniform_s0.pin.json')); print(json.dumps(dict(opts={k: d['opts'][k] for k in ('fast','fit_max','gate_rows','node_cap')}, code={k: str(v)[:12] for k, v in d['code'].items()}, changes=d['changes'])))"

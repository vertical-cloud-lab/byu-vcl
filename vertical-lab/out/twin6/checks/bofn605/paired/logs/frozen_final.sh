#!/bin/bash
# issue 605: frozen605's last pass after the runs end, one process per lab and seed (days 180, 244, 300; a point whose
# dump 25-40 days later doesn't exist is scored without the next-30-days test). Points already done are copied in first.
cd /home/runner/work/byu-vcl/byu-vcl/vertical-lab
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 3500000
for lab in vertical conventional; do
  for s in 0 1; do
    out=/tmp/frozen_final/${lab}_s$s
    mkdir -p $out
    /tmp/venv/bin/python - "$lab" "$s" "$out" <<'PY'
import json, sys
from pathlib import Path
lab, s, out = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
p = Path(f"/tmp/frozen/{lab}/frozen605.json")
prev = json.loads(p.read_text()) if p.exists() else []
mine = [r for r in prev if int(r["seed"]) == s]
if not (out / "frozen605.json").exists():
    (out / "frozen605.json").write_text(json.dumps(mine, indent=1, default=float))
print(lab, s, "kept", len(mine))
PY
    (/tmp/venv/bin/python out/twin6/checks/bofn605/frozen605.py /tmp/runs605/freeze/$lab --out $out --only flaime_al_s${s}_ --days 180,244,300 > $out/frozen605_log.txt 2>&1; echo "exit $?" >> $out/frozen605_log.txt) &
  done
done
wait
echo "frozen_final done $(date -u +%H:%M:%S)"

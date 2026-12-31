#!/bin/bash
# usage: smoke.sh LAB POLICY SEED DAYS DIR [opts...]
# (00:31 UTC) skips a DIR listed in /tmp/s0/skip.txt; an inday_* run stopped by stop_h= (exit 3) is resumed once
# without stop_h, into console2.log / time2.txt, so its row can be compared with the unbroken run's
cd /home/runner/work/byu-vcl/byu-vcl/vertical-lab
LAB=$1; POL=$2; SEED=$3; DAYS=$4; DIR=$5; shift 5
if grep -qx "$(basename "$DIR")" /tmp/s0/skip.txt 2>/dev/null; then echo "skipped $(basename "$DIR")"; exit 0; fi
mkdir -p "$DIR"
export TWIN_PIN=${PIN:-portable} PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 MALLOC_ARENA_MAX=2
MEM=3500000
case "$POL" in saasbo7|gpbo7_cal|bofn7*) MEM=8000000;; esac
/usr/bin/time -v bash -c "ulimit -v $MEM; exec python out/twin6/checks/pilot606/pilot606.py $LAB $POL $SEED $DAYS $DIR $*" > "$DIR/console.log" 2> "$DIR/time.txt"
rc=$?
echo "exit $rc" >> "$DIR/time.txt"
case "$(basename "$DIR")" in inday_*)
  if [ "$rc" = 3 ]; then
    REST=$(printf '%s\n' "$@" | grep -v '^stop_h=' | tr '\n' ' ')
    /usr/bin/time -v bash -c "ulimit -v $MEM; exec python out/twin6/checks/pilot606/pilot606.py $LAB $POL $SEED $DAYS $DIR $REST" > "$DIR/console2.log" 2> "$DIR/time2.txt"
    echo "exit $?" >> "$DIR/time2.txt"
  fi;;
esac

#!/bin/bash
cd /home/runner/work/byu-vcl/byu-vcl/vertical-lab
while kill -0 32571 2>/dev/null; do python3 -c "import time; time.sleep(5)"; done
export GITHUB_REPOSITORY=vertical-cloud-lab/byu-vcl GH_TOKEN=$(cat /tmp/.ghtok) PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 MALLOC_ARENA_MAX=2
N=conventional_gpbo7_s0_d30
echo "== after 1:"; cat /tmp/s0/rp/pack_exit.txt; cat /tmp/s0/rp/$N/pin.txt; ls /tmp/s0/rp/$N/
echo "== 2: carry on under another pin (expect pin-mismatch)"
TWIN_PIN=portable bash out/twin6/checks/pilot606/stage0/run_pack.sh /tmp/s0/rp 1.0 $N; echo "pack exit $?"
echo "== 3: carry on under the same pin, with an hourly save every 0.004 h"
sed -i 's/^conventional_gpbo7_s0_d30.*//' /dev/null
TWIN_PIN=off bash out/twin6/checks/pilot606/stage0/run_pack.sh /tmp/s0/rp 1.0 $N; echo "pack exit $?"
grep -h "saved at day\|stopped at\|written" /tmp/s0/rp/$N/console_local_1.log | tail -n 8

#!/bin/bash
# why606's frozen points, queue b (one process, one thread, nice 15, 3.5 GB address-space cap)
cd "$(dirname "$0")/../../../../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 3500000
P=/tmp/venv606/bin/python
W=out/twin6/checks/pilot606/why
nice -n 15 $P $W/why606.py frozen vertical_gpbo7_s2 180,220,260,300,340,360 0,1,2,3
nice -n 15 $P $W/why606.py frozen vertical_gpbo7_s3 200,230,260,290,320,350 0,1,2,3
nice -n 15 $P $W/why606.py frozen conventional_gpbo7_s1 190,230,270,310,350 0,1,2,3

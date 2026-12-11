#!/bin/bash
#SBATCH --job-name=r6g-probe
#SBATCH --time=00:20:00
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --constraint=zen3
#SBATCH --output=logs/%x_%j.out
# Round 6g's GP check probe on a zen3 node, natively (RHEL 9, glibc 2.34) and inside Ubuntu 26.04 (glibc 2.43)
module load apptainer/1.4.5-hehrqcp
cd ~/vcl_hpc/twin6/decade_pkgfn3/jobs/job-1/vertical-lab
grep -m1 "model name" /proc/cpuinfo
for mode in native container; do
    if [ $mode = native ]; then
        out=$(env TWIN_PIN=portable PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 ~/.conda/envs/twin6/bin/python -m twin.gpcheck6 _child probe "" 2>/dev/null | grep "^{" | tail -1)
    else
        out=$(apptainer exec --cleanenv --env TWIN_PIN=portable,PYTHONHASHSEED=0,PYTHONDONTWRITEBYTECODE=1 ~/vcl_hpc/apps/ubuntu-26.04.sif ~/.conda/envs/twin6/bin/python -m twin.gpcheck6 _child probe "" 2>/dev/null | grep "^{" | tail -1)
    fi
    echo "$mode $out"
done

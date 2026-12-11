#!/bin/bash
#SBATCH --job-name=r6g-gpcheck-v3
#SBATCH --time=01:00:00
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --constraint=zen3
#SBATCH --output=logs/%x_%j.out
# Round 6g's full GP check (python -m twin.gpcheck6) on a zen3 node, inside Ubuntu 26.04 with the GitHub runners'
# amd64v3 glibc (libc6 2.43-2ubuntu2.7, amd64v3), using the twin6 conda environment. Issue 557, 2026-12-11.
set -eo pipefail
module load apptainer/1.4.5-hehrqcp
grep -m1 "model name" /proc/cpuinfo
cd ~/vcl_hpc/r6g_container_test/wt/vertical-lab
SIF=~/vcl_hpc/apps/ubuntu-26.04-amd64v3.sif
apptainer exec --cleanenv --env TWIN_PIN=portable,PYTHONHASHSEED=0,TWIN_WORKERS=4 "$SIF" \
    ~/.conda/envs/twin6/bin/python -m twin.gpcheck6 --out ~/vcl_hpc/r6g_container_test/gpcheck_v3_$SLURM_JOB_ID.json
echo "gpcheck6 exit $?"

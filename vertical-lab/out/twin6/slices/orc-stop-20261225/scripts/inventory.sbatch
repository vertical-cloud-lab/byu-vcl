#!/bin/bash
# PR 427's ORC session 427-52681185319: one unhashed inventory of every twin6 plan (PR 566's twin_archive.py), read by
# every pack of this session (pack7.sbatch). Read-only on the plans.
#SBATCH --job-name=twin6-inv7
#SBATCH --partition=m12
#SBATCH --exclude=m12-2-25
#SBATCH --time=01:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --output=inventory_%j.out
set -eo pipefail
S="$HOME/vcl_hpc/runs/427-52681185319"
echo "inventory at $(date -u +%FT%TZ)"
python3 "$HOME/vcl_hpc/orc-sif/hpc/byu_rc/twin_archive.py" inventory "$S/inv_all.json"
echo "done at $(date -u +%FT%TZ)"

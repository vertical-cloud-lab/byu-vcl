#!/bin/bash
# PR 427's ORC session 427-51741765495, group 1: every file the twin6 plans made except their saves (rows, event logs of
# every seed, SAAS timing rows, errors files, ids.log and gpcheck.json of every wave, staged rows, Slurm logs, plan
# files and keep indexes), with a PROVENANCE.json a job, packed scrubbed by PR 566's twin_archive.py. Read-only on the plans.
#SBATCH --job-name=twin6-pack1
#SBATCH --partition=m12
#SBATCH --exclude=m12-2-25
#SBATCH --time=03:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --output=pack1_%j.out
set -eo pipefail
S="$HOME/vcl_hpc/runs/427-51741765495"
HERE="$HOME/vcl_hpc/orc-sif/hpc/byu_rc"
echo "pack1 on $(hostname -s) at $(date -u +%FT%TZ)"
python3 "$HERE/twin_archive.py" inventory "$S/inv_all.json"
python3 "$S/filter_inv.py" "$S/inv_all.json" "$S/inv_g1.json" g1
PACK_WORKERS=8 python3 "$HERE/twin_archive.py" pack "$S/inv_g1.json" "$S/pack1" --env "$S/env"
echo "done at $(date -u +%FT%TZ): $(ls "$S/pack1/bundles" | wc -l) bundles, $(du -sb "$S/pack1/bundles" | cut -f1) bytes"

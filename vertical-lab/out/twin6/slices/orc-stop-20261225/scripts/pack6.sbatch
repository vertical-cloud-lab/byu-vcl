#!/bin/bash
# PR 427's ORC session 427-51741765495, group 3 for r6g_arms (s10's plan, in session 427-51694073321's folder): its kept
# saves (the day-1446 checkpoint s10 resumed from), packed scrubbed by PR 566's twin_archive.py, VCL_WORK at that folder.
#   sbatch --export=ALL,OUT=pack6 pack6.sbatch
#SBATCH --job-name=twin6-pack6
#SBATCH --partition=m12
#SBATCH --exclude=m12-2-25
#SBATCH --time=01:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --output=pack6_%j.out
set -eo pipefail
S="$HOME/vcl_hpc/runs/427-51741765495"
HERE="$HOME/vcl_hpc/orc-sif/hpc/byu_rc"
export VCL_WORK="$HOME/vcl_hpc/runs/427-51694073321"
echo "pack6 $OUT (r6g_arms saves) at $(date -u +%FT%TZ)"
python3 "$HERE/twin_archive.py" inventory "$S/inv_$OUT.all.json"
python3 "$S/filter_inv.py" "$S/inv_$OUT.all.json" "$S/inv_$OUT.json" saves r6g_arms
PACK_WORKERS=4 python3 "$HERE/twin_archive.py" pack "$S/inv_$OUT.json" "$S/$OUT" --env "$S/env"
echo "done at $(date -u +%FT%TZ): $(ls "$S/$OUT/bundles" | wc -l) bundles, $(du -sb "$S/$OUT/bundles" | cut -f1) bytes"

#!/bin/bash
# PR 427's ORC session 427-51741765495, group 3 (other plans' saves), one increment: a fresh inventory, a selection
# (select_saves.py MODE ARGS, from SEL), the selection packed scrubbed by PR 566's twin_archive.py into OUT, then
# deep-scanned for node names, the login host and e-mail. Read-only on the plans.
#   sbatch --export=ALL,LOGIN_HOST=...,OUT=pack3a,SEL="newest tier1b_orc bound_max decade_pkgfn3 decade_bofn3" pack3.sbatch
#SBATCH --job-name=twin6-pack3
#SBATCH --partition=m12
#SBATCH --exclude=m12-2-25
#SBATCH --time=04:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=128G
#SBATCH --output=pack3_%j.out
set -eo pipefail
S="$HOME/vcl_hpc/runs/427-51741765495"
HERE="$HOME/vcl_hpc/orc-sif/hpc/byu_rc"
echo "pack3 $OUT ($SEL) at $(date -u +%FT%TZ)"
python3 "$HERE/twin_archive.py" inventory "$S/inv_$OUT.all.json"
python3 "$S/select_saves.py" "$S/inv_$OUT.all.json" "$S/inv_$OUT.json" $SEL
PACK_WORKERS=${PW:-6} python3 "$HERE/twin_archive.py" pack "$S/inv_$OUT.json" "$S/$OUT" --env "$S/env"
[ "${DEEPSCAN:-1}" = 0 ] || PACK_WORKERS=8 python3 "$S/deepscan.py" "$S/inv_$OUT.json" "$S/deepscan_$OUT.json"
echo "done at $(date -u +%FT%TZ): $(ls "$S/$OUT/bundles" | wc -l) bundles, $(du -sb "$S/$OUT/bundles" | cut -f1) bytes"

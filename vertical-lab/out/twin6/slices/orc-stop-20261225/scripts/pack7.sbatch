#!/bin/bash
# PR 427's ORC session 427-52681185319, the older saves (from 427-51741765495's pack3.sbatch): the saves a list names
# (select_saves.py list: hashed, and each checked against keep/index.tsv's sha256), packed scrubbed by PR 566's
# twin_archive.py into OUT, in this session's folder in home (OUTROOT=home) or in its twin in the archive area
# (OUTROOT=archive, with a link of the same name in the home folder so the runner can fetch). Read-only on the plans;
# reads the inventory INV (inventory.sbatch's, made once). Deletes nothing it didn't make.
#   sbatch --export=ALL,OUT=pack7a,LIST=lists/pack7a.tsv,OUTROOT=home,PW=30 pack7.sbatch
#SBATCH --job-name=twin6-pack7
#SBATCH --partition=m12
#SBATCH --exclude=m12-2-25
#SBATCH --time=06:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=320G
#SBATCH --output=pack7_%j.out
set -eo pipefail
S="$HOME/vcl_hpc/runs/427-52681185319"
A="/nobackup/archive/usr/$USER/vcl_hpc/runs/427-52681185319"
HERE="$HOME/vcl_hpc/orc-sif/hpc/byu_rc"
case "${OUTROOT:-home}" in
  home) R="$S" ;;
  archive) R="$A"; mkdir -p "$A/$OUT"; [ -e "$S/$OUT" ] || ln -s "$A/$OUT" "$S/$OUT" ;;
  *) echo "OUTROOT must be home or archive"; exit 2 ;;
esac
echo "pack7 $OUT ($LIST) into ${OUTROOT:-home} at $(date -u +%FT%TZ)"
python3 "$S/select_saves.py" "$S/${INV:-inv_all.json}" "$S/inv_$OUT.json" list "$S/$LIST"
PACK_WORKERS=${PW:-30} python3 "$HERE/twin_archive.py" pack "$S/inv_$OUT.json" "$R/$OUT" --env "$S/env"
echo "done at $(date -u +%FT%TZ): $(ls "$R/$OUT/bundles" | wc -l) bundles, $(du -sb "$R/$OUT/bundles" | cut -f1) bytes"

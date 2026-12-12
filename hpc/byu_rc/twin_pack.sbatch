#!/bin/bash
# The round's next archive increment, on a compute node (CLAUDE.md, "Keep everything an ORC result depends on"):
#   1. twin_keep.sh --all: every save linked, the superseded ones moved to the archive area;
#   2. twin_archive.py inventory --hash: every file the plans made, with its sha256;
#   3. twin_archive.py pack: PROVENANCE.json a job, scrubbed tar.zst bundles of at most ~5 GB and MANIFEST.csv, in
#      OUT (by default ~/vcl_hpc/twin6-archive/<UTC stamp>), skipping what the MANIFEST.csv files in AFTER
#      (space-separated) already hold. Not the archive area: its filesystem was 97 % full on 12 December, and the
#      first pack's writes there failed with "No space left on device".
# The bundles stay on ORC until a session with the Box and OneDrive links copies them off (hpc/byu_rc/results/twin6/
# 20261212T030740Z/handoff.md). Submit from ~/vcl_hpc:
#   sbatch [--export=ALL,AFTER="<manifest> ..."] ~/vcl_hpc/orc-sif/hpc/byu_rc/twin_pack.sbatch
#SBATCH --job-name=twin6-pack
#SBATCH --partition=m12
#SBATCH --time=06:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=96G
#SBATCH --output=logs/%x_%j.out

set -eo pipefail
HERE="${ORC_HERE:-$HOME/vcl_hpc/orc-sif/hpc/byu_rc}"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
OUT="${OUT:-$HOME/vcl_hpc/twin6-archive/$STAMP}"     # home: /nobackup was 97 % full on 12 December
ENV_DIR="${ENV_DIR:-$HOME/vcl_hpc/twin6-archive/env}"
mkdir -p "$OUT"
show() { local x="${1/#"$HOME"/\~}"; echo "${x/#"/nobackup/archive/usr/$USER/"/archive:}"; }   # no username in the log
echo "twin6 pack $STAMP on $(hostname -s): $SLURM_CPUS_PER_TASK CPUs, out $(show "$OUT")"
bash "$HERE/twin_keep.sh" --all
after=()
for m in ${AFTER:-}; do after+=(--after "$m"); done
python3 "$HERE/twin_archive.py" inventory "$OUT/inventory.json" --hash
PACK_WORKERS="$SLURM_CPUS_PER_TASK" python3 "$HERE/twin_archive.py" pack "$OUT/inventory.json" "$OUT" --env "$ENV_DIR" "${after[@]}"
python3 "$HERE/twin_archive.py" forecast "$OUT/inventory.json" > "$OUT/forecast.json"
python3 "$HERE/twin_archive.py" measure "$OUT/inventory.json" > "$OUT/measure.json"
echo "done: $(ls "$OUT/bundles" | wc -l) bundles, $(du -sh "$OUT/bundles" | cut -f1)"

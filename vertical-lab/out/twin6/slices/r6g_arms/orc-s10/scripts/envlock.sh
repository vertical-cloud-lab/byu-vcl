#!/bin/bash
# ORC session 427-51694073321: the environment lock of job 3's task (CLAUDE.md, "ORC provenance and archiving"):
# conda's explicit list and pip freeze of the twin6 environment, the modules the task loads, the image's sha256 and
# OS, Apptainer's version, and the sha256 of the plan, the scripts and the checkpoint the task started from.
# Home paths and the username are replaced (~, <user>) so the files can go into the repo as they are.
set -uo pipefail
R="$HOME/vcl_hpc/runs/427-51694073321"
d="$R/twin6/r6g_arms"
out="$R/provenance/env"
mkdir -p "$out"
scrub() { sed -e "s#$HOME#~#g" -e "s#\b$USER\b#<user>#g" -e "s#\b$(id -u)\b#<uid>#g"; }
module purge >/dev/null 2>&1
module load miniforge3 >/dev/null 2>&1
eval "$(conda shell.bash hook)"
conda activate twin6
conda list --explicit 2>&1 | scrub > "$out/conda-explicit.txt"
conda --version 2>&1 | scrub > "$out/conda-version.txt"
python -m pip freeze 2>&1 | scrub > "$out/pip-freeze.txt"
python -c 'import sys; print(sys.version)' 2>&1 | scrub > "$out/python.txt"
module load apptainer/1.4.5-hehrqcp >/dev/null 2>&1
module list 2>&1 | scrub > "$out/modules.txt"
apptainer --version 2>&1 | scrub > "$out/apptainer-version.txt"
sif="$(cat "$d/sif")"
echo "$(sha256sum "$sif" | cut -c1-64)  $(basename "$sif")" > "$out/image.sha256"
apptainer exec "$sif" cat /etc/os-release 2>&1 | scrub > "$out/image-os.txt"
apptainer exec "$sif" ldd --version 2>&1 | head -n1 | scrub > "$out/image-glibc.txt"
{
  echo "$(sha256sum "$d/r6g_arms.json" | cut -c1-64)  plan r6g_arms.json (as fixed, from the commit below)"
  echo "$(cat "$d/commit")  commit (claude/twin-round6 head when fixed)"
  for f in orc.sh twin_slices.sbatch twin_orc.py twin_keep.sh; do
    echo "$(sha256sum "$R/orc-sif/hpc/byu_rc/$f" | cut -c1-64)  hpc/byu_rc/$f at $(git -C "$R/orc-sif" rev-parse HEAD)"
  done
  for f in prep.sh submit_job3.sh envlock.sh; do echo "$(sha256sum "$R/$f" | cut -c1-64)  $f"; done
  cat "$d/keep/index.tsv" 2>/dev/null | awk -F'\t' '$3 == "ckpt" {print $7 "  kept checkpoint " $8 " (" $6 " bytes)"}'
} > "$out/inputs.sha256"
( cd "$out" && sha256sum conda-explicit.txt conda-version.txt pip-freeze.txt python.txt modules.txt apptainer-version.txt image.sha256 image-os.txt image-glibc.txt inputs.sha256 > SHA256SUMS )
echo "env lock sha256: $(sha256sum "$out/SHA256SUMS" | cut -c1-64)"
ls "$out" | paste -sd' ' -

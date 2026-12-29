#!/bin/bash
# Read-only: the three-year read test of PR 427's ORC session 427-51741765495. For each line of picks.tsv, copies the
# kept save to node-local scratch, checks its sha256 against keep/index.tsv's, and reads it with ckread.py in the plan's
# own worktree and pinned environment (the twin6 image). No simulation runs; nothing in the plans is written.
#SBATCH --job-name=twin6-ckread
#SBATCH --partition=m12
#SBATCH --constraint=zen3
#SBATCH --exclude=m12-2-25
#SBATCH --time=03:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=128G
#SBATCH --output=ckread_%j.out
set -uo pipefail
S="$HOME/vcl_hpc/runs/427-51741765495"
SIF="$HOME/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif"
module purge; module load miniforge3; eval "$(conda shell.bash hook)"; conda activate twin6
module load "${APPTAINER_MODULE:-apptainer/1.4.5-hehrqcp}"
PY="$(command -v python)"
SCR="$(mktemp -d)"; trap 'rm -rf "$SCR"' EXIT
echo "node $(hostname -s), $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2)"
mkdir -p "$S/ckread"
while IFS=$'\t' read -r plan job rid day bytes sha path rowf; do
  [ "$job" = "-" ] && continue
  case "$path" in archive:*) src="/nobackup/archive/usr/$USER/${path#archive:}" ;; *) src="$HOME/${path#\~/}" ;; esac
  cp "$src" "$SCR/copy.ckpt.xz"
  got="$(sha256sum "$SCR/copy.ckpt.xz" | cut -d' ' -f1)"
  echo "== $plan job $job $rid day $day ($bytes B): copy sha256 $([ "$got" = "$sha" ] && echo matches || echo DIFFERS)"
  rf=""; [ "$rowf" != "-" ] && rf="$HOME/${rowf#\~/}"
  ( cd "$HOME/vcl_hpc/twin6/$plan/jobs/job-$job/vertical-lab" &&
    /usr/bin/time -v apptainer exec --cleanenv --env PYTHONHASHSEED=0,TWIN_PIN=portable,PYTHONDONTWRITEBYTECODE=1 "$SIF" \
      "$PY" "$S/ckread.py" "$SCR/copy.ckpt.xz" "$S/ckread/$plan.json" $rf 2> "$S/ckread/$plan.time" ) || echo "read failed: $?"
  grep -E "Maximum resident|Elapsed \(wall" "$S/ckread/$plan.time" | sed 's/^\s*//'
  rm -f "$SCR/copy.ckpt.xz"
done < "$S/picks.tsv"
echo done

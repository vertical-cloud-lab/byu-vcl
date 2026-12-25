#!/bin/bash
# ORC session 427-51705904394 (a copy of session 427-51694073321's peek.sh, writing to this folder): one stack sample of job 3's worker (the run's own process, the bench6 child with the
# most CPU time among this task's processes), with its CPU seconds and RSS, written to stacks/ in this folder.
# Run inside the task's allocation:  srun --jobid=<job> --overlap -n1 -c1 --mem=0 bash peek.sh [--locals]
set -uo pipefail
R="$HOME/vcl_hpc/runs/427-51705904394"; PYSPY="$HOME/vcl_hpc/runs/427-51694073321/tools/pyspy/bin/py-spy"
mkdir -p "$R/stacks"
# this task's processes: descendants of its slurm_script (the batch step), so another task on the node is never picked
root="$(pgrep -u "$(id -u)" -f "slurm_script" | while read -r p; do
  if tr '\0' '\n' < "/proc/$p/environ" 2>/dev/null | grep -qx "SLURM_JOB_ID=${SLURM_JOB_ID:-x}"; then echo "$p"; fi
done | head -n1)"
[ -n "$root" ] || { echo "no batch script of job ${SLURM_JOB_ID:-?} here"; exit 1; }
desc() { local p; for p in $(pgrep -P "$1"); do echo "$p"; desc "$p"; done; }
best=""; bestt=-1
for p in $(desc "$root"); do
  [ "$(cat /proc/$p/comm 2>/dev/null)" = python ] || continue
  t="$(awk '{print $14 + $15}' /proc/$p/stat 2>/dev/null)"; [ -n "$t" ] || continue
  if [ "$t" -gt "$bestt" ]; then best="$p"; bestt="$t"; fi
done
[ -n "$best" ] || { echo "no python worker under the batch script"; exit 1; }
hz="$(getconf CLK_TCK)"
cpu="$(awk -v hz="$hz" '{printf "%.1f", ($14 + $15) / hz}' /proc/$best/stat)"
rss="$(awk '/VmRSS/ {printf "%.3f", $2 / 1048576}' /proc/$best/status)"
f="$R/stacks/dump_$(date -u +%Y%m%dT%H%M%SZ)${1:+_locals}.txt"
{ echo "# $(date -u +%FT%TZ) cpu_s=$cpu rss_gb=$rss node=$(hostname -s) job=${SLURM_JOB_ID:-?}"
  "$PYSPY" dump --pid "$best" ${1:+--locals} 2>&1; } | sed -e "s#$HOME#~#g" -e "s#\b$USER\b#<user>#g" > "$f"
echo "$(basename "$f")"
head -n 1 "$f"

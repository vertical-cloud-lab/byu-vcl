#!/bin/bash
# ORC session 427-51705904394 (PR 427), 2026-12-25: `orc.sh submit twin` for one round 6 plan, less the runs named.
#
#   bash submit_except.sh PLAN RUN_ID [RUN_ID ...]      # PLAN: the plan's name under ~/vcl_hpc/twin6 (e.g. saas_orc)
#   DRY=1 bash submit_except.sh ...                     # print what it would submit, submit nothing
#
# It submits the plan's jobs that still have a run left OTHER than the runs named, and that aren't queued or running,
# with the sbatch line of `orc.sh submit twin` (hpc/byu_rc/orc.sh at 3d670d3, submit_twin) and the same settings from
# the environment (TWIN_SIF, EXCLUDE, CONSTRAINT, MEM, HOURS, TIME, CPUS, QOS). A job whose only runs left are named
# runs is never submitted, so the named runs (Sterling, PR 427, 2026-12-25: SAASBO runs that raise LinAlgError and
# start again from day 0 at every resubmit) aren't started again by themselves. A job that is submitted still runs
# every run it has left, named ones included: bench6 takes the plan's own run list. Once the plan's other runs all
# have rows, it submits nothing, which is the same as the plan's cron line being commented out.
# The plan's worktrees must already exist (orc.sh submit made them); this never makes one, and never fetches.
set -euo pipefail
PLAN="${1:?usage: submit_except.sh PLAN RUN_ID [RUN_ID ...]}"; shift
[ "$#" -ge 1 ] || { echo "name at least one run to leave out; otherwise use orc.sh submit twin"; exit 2; }
HERE="$HOME/vcl_hpc/orc-sif/hpc/byu_rc"
WORK="${VCL_HPC_DIR:-$HOME/vcl_hpc}"
TWIN_ENV="${TWIN_ENV:-twin6}"
d="$WORK/twin6/$PLAN"
[ -d "$d/jobs" ] || { echo "$PLAN: no plan directory with worktrees under ~/vcl_hpc/twin6"; exit 1; }
file="$(basename "$(ls "$d"/*.json)")"
TIME="${TIME:-24:00:00}" MEM="${MEM:-16G}" CPUS="${CPUS:-4}" QOS="${QOS-normal}"
# the image stays with the plan, as in orc.sh: set at any submit, kept for the later ones
sif="${TWIN_SIF:-}"
if [ -n "$sif" ]; then
    [ -f "$sif" ] || { echo "no image $(basename "$sif")"; exit 1; }
    [ -n "${DRY:-}" ] || echo "$sif" > "$d/sif"
elif [ -f "$d/sif" ]; then
    sif="$(cat "$d/sif")"
fi
queued="$(squeue --me -h -r -o "%j %K" | awk -v n="twin6-$PLAN" '$1 == n && $2 ~ /^[0-9]+$/ {print $2}' | paste -sd, -)"
# jobs with a run left besides the named ones, less the queued ones; and what is left out, for the log
out="$(python3 - "$HERE" "$d" "$queued" "$@" <<'PY'
import sys
from pathlib import Path
here, d, queued, skip = sys.argv[1], Path(sys.argv[2]), sys.argv[3], set(sys.argv[4:])
sys.path.insert(0, here)
import twin_orc
left = twin_orc.left_by_job(d)
q = {int(x) for x in queued.split(",") if x.strip()}
todo, only_named = [], []
for k, rs in sorted(left.items()):
    if not rs:
        continue
    if [r for r in rs if r not in skip]:
        if k not in q:
            todo.append(k)
    else:
        only_named.append(k)
print(twin_orc.array_spec(todo))
print(twin_orc.array_spec(only_named) or "none")
PY
)"
todo="$(sed -n 1p <<<"$out")"; only_named="$(sed -n 2p <<<"$out")"
if [ -z "$todo" ]; then
    echo "$PLAN: nothing to submit (queued: ${queued:-none}; left out, only named runs left: jobs $only_named)"
    exit 0
fi
# orc.sh's hours_for when HOURS isn't given: the limit less an hour for the GP check and the last day's save
hours="${HOURS:-$(python3 - "$TIME" <<'PY'
import sys
t = sys.argv[1]
if "-" in t:
    d, rest = t.split("-", 1)
    p = [int(x) for x in rest.split(":")] + [0, 0]
    secs = int(d) * 86400 + p[0] * 3600 + p[1] * 60 + p[2]
else:
    p = [int(x) for x in t.split(":")]
    secs = p[0] * 60 if len(p) == 1 else p[0] * 60 + p[1] if len(p) == 2 else p[0] * 3600 + p[1] * 60 + p[2]
print(f"{max(0.25, secs / 3600 - 1):.2f}")
PY
)}"
cd "$WORK"
echo "$PLAN: submitting jobs $todo (TIME=$TIME, --hours $hours, CPUS=$CPUS, MEM=$MEM, QOS=${QOS:-default}${CONSTRAINT:+, CONSTRAINT=$CONSTRAINT}${sif:+, image $(basename "$sif")}; left out, only named runs left: jobs $only_named)"
cmd=(sbatch --job-name="twin6-$PLAN" --array="$todo${THROTTLE:+%$THROTTLE}" --time="$TIME" --cpus-per-task="$CPUS"
     --mem="$MEM" ${QOS:+--qos="$QOS"} ${CONSTRAINT:+--constraint="$CONSTRAINT"} ${EXCLUDE:+--exclude="$EXCLUDE"}
     --export="ALL,PLAN_FILE=$d/$file,PLAN_NAME=$PLAN,TWIN_DIR=$d,TWIN_HOURS=$hours,TWIN_ENV=$TWIN_ENV,TWIN_SIF=$sif,ORC_HERE=$HERE"
     "$HERE/twin_slices.sbatch")
if [ -n "${DRY:-}" ]; then printf 'DRY: '; printf '%q ' "${cmd[@]}"; echo; exit 0; fi
"${cmd[@]}"

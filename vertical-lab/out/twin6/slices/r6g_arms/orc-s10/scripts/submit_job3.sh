#!/bin/bash
# ORC session 427-51694073321 (PR 427): submit plan r6g_arms's job 3 alone, for its one run left,
# r6g_conventional_external_pkgfn3_generous_s10 (option (a) of out/twin6/slices/r6g_arms/s10-diagnosis.md).
# It is the sbatch line of `orc.sh submit twin` (hpc/byu_rc/orc.sh at 3d670d3, submit_twin) with --array=3 and the
# settings Sterling gave for this campaign. `orc.sh submit` would also make the plan's other eleven worktrees
# (2.5 GB each), whose runs all have rows. Safe to repeat: it submits nothing while a task of this plan is queued or
# running, or once job 3 has no run left.
set -euo pipefail
R="$HOME/vcl_hpc/runs/427-51694073321"
HERE="$R/orc-sif/hpc/byu_rc"
WORK="$R"
name=r6g_arms
file=r6g_arms.json
d="$WORK/twin6/$name"
JOB=3
TIME=48:00:00 MEM=64G CPUS=4 QOS=normal CONSTRAINT=zen3 EXCLUDE=m12-2-25 HOURS=46 TWIN_ENV=twin6
sif="$(cat "$d/sif")"
[ -f "$sif" ] || { echo "no image $(basename "$sif")"; exit 1; }
queued="$(squeue --me -h -r -o "%j %i" | awk -v n="twin6-$name" '$1 == n {print $2}' | paste -sd, -)"
[ -z "$queued" ] || { echo "$name: $queued already queued or running; nothing submitted"; exit 0; }
wt="$d/jobs/job-$JOB/vertical-lab"
left="$(cd "$wt" && python3 - "$d/$file" "$JOB" <<'PY'
import json, sys
sys.path.insert(0, "ci")
import twin_slices as ts
plan = json.load(open(sys.argv[1]))
done = ts.done_ids()
job = [j for j in plan["jobs"] if int(j["job"]) == int(sys.argv[2])][0]
print(" ".join(r for r in job["runs"] if r not in done))
PY
)"
[ -n "$left" ] || { echo "$name job $JOB: every run has a row; nothing submitted"; exit 0; }
echo "$name job $JOB: commit $(cat "$d/commit"), runs left: $left"
echo "checkpoints in the worktree: $(cd "$wt/out/twin6/checkpoints" 2>/dev/null && ls -- *.ckpt.xz 2>/dev/null | paste -sd' ' -)"
cd "$WORK"
echo "submitting: TIME=$TIME --hours $HOURS CPUS=$CPUS MEM=$MEM QOS=$QOS CONSTRAINT=$CONSTRAINT EXCLUDE=$EXCLUDE image $(basename "$sif")"
sbatch --job-name="twin6-$name" --array="$JOB" --time="$TIME" --cpus-per-task="$CPUS" --mem="$MEM" --qos="$QOS" \
    --constraint="$CONSTRAINT" --exclude="$EXCLUDE" \
    --export="ALL,PLAN_FILE=$d/$file,PLAN_NAME=$name,TWIN_DIR=$d,TWIN_HOURS=$HOURS,TWIN_ENV=$TWIN_ENV,TWIN_SIF=$sif,ORC_HERE=$HERE" \
    "$HERE/twin_slices.sbatch"
date -u +"submitted %FT%TZ"

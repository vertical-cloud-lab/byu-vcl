#!/bin/bash
# ORC session 427-51694073321 (PR 427): lay out plan r6g_arms the way `orc.sh submit twin` does on a plan's first
# submit (hpc/byu_rc/orc.sh at 3d670d3, submit_twin), but make only job 3's worktree, the one job with a run left,
# so that its checkpoint is in place before anything runs. VCL_HPC_DIR is this session's folder.
set -euo pipefail
R="$HOME/vcl_hpc/runs/427-51694073321"
REPO="$HOME/byu-vcl"
HERE="$R/orc-sif/hpc/byu_rc"
BRANCH=claude/twin-round6
PLAN_REL=out/twin6/slices/r6g_arms.json
SIF="$HOME/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif"
WORK="$R"
file="$(basename "$PLAN_REL")"
date -u +"start %FT%TZ"
git -C "$REPO" fetch -q origin "$BRANCH"
commit="$(git -C "$REPO" rev-parse FETCH_HEAD)"
tmp="$(mktemp -d)"
git -C "$REPO" show "$commit:vertical-lab/$PLAN_REL" > "$tmp/$file"
name="$(python3 "$HERE/twin_orc.py" name "$tmp/$file")"
tree="$(git -C "$REPO" rev-parse "$commit:vertical-lab/twin")"
want="$(python3 "$HERE/twin_orc.py" tree "$tmp/$file")"
[ "$tree" = "$want" ] || { echo "the branch's twin tree $tree is not the plan's $want"; exit 1; }
d="$WORK/twin6/$name"
[ ! -e "$d" ] || { echo "twin6/$name exists already"; exit 1; }
mkdir -p "$d/jobs" "$d/stage" "$WORK/twin6/.plans" "$WORK/logs"
mv "$tmp/$file" "$d/$file"
rmdir "$tmp"
echo "$commit" > "$d/commit"
echo "$BRANCH" > "$d/branch"
echo "$name" > "$WORK/twin6/.plans/$file"
echo "$SIF" > "$d/sif"
echo "$name: plan fixed at $BRANCH $commit (twin tree $tree)"
git -C "$REPO" worktree add -q --detach "$d/jobs/job-3" "$commit"
echo "job-3 worktree at $(git -C "$d/jobs/job-3" rev-parse HEAD), twin tree $(git -C "$d/jobs/job-3" rev-parse HEAD:vertical-lab/twin)"
mkdir -p "$d/jobs/job-3/vertical-lab/out/twin6/checkpoints"
du -sh "$d/jobs/job-3" | cut -f1
date -u +"done %FT%TZ"

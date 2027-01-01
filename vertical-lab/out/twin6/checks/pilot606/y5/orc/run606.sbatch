#!/bin/bash
# PR 606, five years: one link of one run on ORC (y5/orc/README.md). Submitted by `orc606.sh submit`, never by hand.
# Everything it runs is simulated.
#
# A link runs `pilot606.py LAB POLICY SEED 1826 RUNDIR hours=LINK_H threads=THREADS OPTS` in the campaign's worktree
# (Y5/tree, fixed at Y5/commit) under an address-space cap (MEM_KB) with THREADS threads. pilot606.py saves the run
# every hour of wall time and stops it at LINK_H hours (inside a simulated day if need be; exit 3), so a link that
# Slurm ends at its time limit loses at most the hour since the last save. Then:
#   exit 0: the run is finished (NAME.row.pkl.xz);
#   exit 3 and status "gate": held at the gate (900 rows in a model) until approx1 is read; not resubmitted;
#   exit 3 otherwise: stopped and saved; the link resubmits itself if sbatch works on the node (SELF_RESUBMIT=1),
#     and `orc606.sh submit` (idempotent, from the login node) sends any run that is neither done, held, queued nor
#     running;
#   anything else: recorded as a failure in RUNDIR/links.jsonl; `submit` retries a run up to MAX_FAILS times.
# Every link appends its job id, node CPU model, threads, start and end, exit and the run's day to RUNDIR/links.jsonl.
# Nothing in RUNDIR is ever deleted: the rolling checkpoint, the kept states (days 120, 240, 365, 730, 1,096 for seeds
# 0-1), the fitted models every 30 days, the decision logs, traces, memory logs and every link's console log stay.
#
# The #SBATCH lines are defaults; submit passes --time, --cpus-per-task, --mem, --qos and --constraint.

#SBATCH --job-name=y5-606
#SBATCH --time=72:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=20G
#SBATCH --output=logs/%x_%j.out

set -uo pipefail
: "${Y5:?}" "${NAME:?}" "${SPEC:?}" "${THREADS:?}" "${LINK_H:?}" "${MEM_KB:?}"
TREE="$Y5/tree"
D="$Y5/runs/$NAME"
mkdir -p "$D"
unset P606_T_JOB P606_RESTARTS
want="$(cat "$Y5/commit")"
have="$(git -C "$TREE" rev-parse HEAD)"
if [ "$want" != "$have" ]; then
    echo "$NAME: the worktree is at $have, not the campaign's $want; refusing to run"
    exit 2
fi
module purge
module load miniforge3
eval "$(conda shell.bash hook)"
conda activate "${TWIN_ENV:-twin6}"
export TWIN_PIN="${TWIN_PIN:-off}" PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 MALLOC_ARENA_MAX=2
export OMP_NUM_THREADS="$THREADS" OPENBLAS_NUM_THREADS="$THREADS" MKL_NUM_THREADS="$THREADS"
cd "$TREE/vertical-lab"
link() {   # one line of links.jsonl
    python - "$D" "$NAME" "$1" "${2:-}" <<'PY'
import json, os, sys, time
d, name, event, rc = sys.argv[1:5]
st = {}
try:
    st = json.load(open(os.path.join(d, f"{name}.status.json")))
except (OSError, ValueError):
    pass
cpu = open("/proc/cpuinfo").read().split("model name")[1].split("\n")[0].strip(": \t")
rec = dict(event=event, utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), job=os.environ.get("SLURM_JOB_ID"),
           partition=os.environ.get("SLURM_JOB_PARTITION"), cpu=cpu, threads=int(os.environ["THREADS"]),
           cpus=os.environ.get("SLURM_CPUS_PER_TASK"), link_h=float(os.environ["LINK_H"]),
           mem_kb=int(os.environ["MEM_KB"]), rc=rc or None, status=st.get("status"), day=st.get("day"),
           gate=st.get("gate"), row=os.path.exists(os.path.join(d, f"{name}.row.pkl.xz")))
open(os.path.join(d, "links.jsonl"), "a").write(json.dumps(rec) + "\n")
PY
}
if [ -e "$D/$NAME.row.pkl.xz" ]; then
    echo "$NAME: already finished"
    exit 0
fi
link start
read -r LAB POL SEED DAYS OPTS <<< "$SPEC"
echo "$NAME: link $SLURM_JOB_ID on $(hostname -s | cut -c1-4)*, $THREADS threads, cap $((MEM_KB / 1048576)) GB, $LINK_H h"
( ulimit -v "$MEM_KB"; exec python out/twin6/checks/pilot606/pilot606.py "$LAB" "$POL" "$SEED" "$DAYS" "$D" \
      hours="$LINK_H" threads="$THREADS" $OPTS ) > "$D/console_${SLURM_JOB_ID}.log" 2>&1
rc=$?
link end "$rc"
gate="$(python -c 'import json,sys; print(json.load(open(sys.argv[1])).get("gate") is not None)' "$D/$NAME.status.json" 2>/dev/null || echo False)"
echo "$NAME: exit $rc (gate: $gate)"
if [ "$rc" = 4 ]; then
    # pilot606.py refused to resume: this link's options or commit are not the run's own ($NAME.pin.json; the review
    # of 2027-01-01, finding 8). Its save is untouched. Held: orc606.sh submit skips it until a person removes .refused
    date -u +%FT%TZ > "$D/.refused"
    echo "$NAME: refused by its pin; held (see $D/console_${SLURM_JOB_ID}.log)"
fi
if [ "$rc" = 3 ] && [ "$gate" != True ] && [ "${SELF_RESUBMIT:-1}" = 1 ] && command -v sbatch > /dev/null; then
    sbatch --job-name="$SLURM_JOB_NAME" --comment="$NAME" --time="$SB_TIME" --cpus-per-task="$SB_CPUS" --mem="$SB_MEM" \
        ${SB_QOS:+--qos="$SB_QOS"} ${SB_PLACE:-${SB_CONSTRAINT:+--constraint="$SB_CONSTRAINT"}} --output="$Y5/logs/%x_%j.out" \
        --export=ALL "$Y5/tree/vertical-lab/out/twin6/checks/pilot606/y5/orc/run606.sbatch" \
        && echo "$NAME: next link submitted" || echo "$NAME: could not resubmit; orc606.sh submit will"
fi
[ "$rc" = 0 ] || [ "$rc" = 3 ]

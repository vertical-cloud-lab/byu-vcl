#!/bin/bash
# One task of a round 6 plan on ORC: the plan job whose number is the array task id, in that job's own git worktree
# (~/vcl_hpc/twin6/<plan>/jobs/job-<k>, at the commit the plan was first submitted from). It takes the steps of
# twin-slices.yml's slice job:
#   1. the tree check (vertical-lab/twin is the engine the plan was made for) and Python 3.14.4;
#   2. the GP determinism check, python -m twin.gpcheck6, which reruns the committed GP rows on this node before any
#      row is made. Exit 1 is accepted only as twin-slices.yml accepts it (torch's BLAS and math probe groups alone
#      differ, every run matches; twin_orc.py accept-gpcheck); anything else stops the task;
#   3. the slice, python -m twin.bench6 ids <its run ids> --slice <plan>-<k> --workers $CPUS --hours $TWIN_HOURS: a run
#      still going at TWIN_HOURS stops at its next simulated day and is saved to out/twin6/checkpoints/;
#   4. the manifest (ci/twin_slices.py manifest), staged to ~/vcl_hpc/twin6/<plan>/stage/rows-<plan>-<k>/ in the
#      layout of the workflow's rows-<plan>-<k> artifact, so ci/twin_slices.py fold takes it unchanged. This runs on
#      every exit, as the workflow's manifest step runs always.
# Rows go to the worktree's out/twin6/runs/<experiment>.slice-<plan>-<k>.jsonl, the same file in every wave, and the
# checkpoints stay in the worktree, where the job's next task carries them on (and skips the runs with rows).
# Every save is kept too (Sterling's rule, 2026-12-11: every checkpoint, not just the last): twin_keep.sh links each
# save to ~/vcl_hpc/twin6/<plan>/keep/ckpt/job-<k>/<run id>/<save time>.ckpt.xz, where the next save can't reach it,
# and copies each wave's ids.log and gpcheck.json to keep/logs/job-<k>/<wave>/, at a task's start (before it replaces
# them) and at its exit. The login node's cron sweep (twin_keep.sh --all, every 10 minutes) does the same for tasks
# submitted before this, and for any requeued one, which runs the script it was submitted with.
#
# orc.sh submit twin is the way to submit it: it makes the worktrees on the login node, works out which jobs have
# runs left, and sets PLAN_FILE, PLAN_NAME, TWIN_DIR, TWIN_HOURS, TWIN_ENV and ORC_HERE. Its TIME, CPUS, MEM, QOS and
# CONSTRAINT override the lines below. --requeue is safe here: a requeued task starts again from step 1, on whatever
# node it lands, and loses only what its runs did since their last save.
#
# TWIN_SIF (an Apptainer image, made by orc.sh setup twin-sif) runs every Python step inside that image, with the same
# conda environment from the shared home. ORC's own glibc (RHEL 9, 2.34) gives numpy different last bits in exp2,
# cbrt, hypot, arcsinh and arctanh than the GitHub runners' (Ubuntu 26.04's amd64v3 build of glibc 2.43), so the GP
# check refuses every node natively (issue 557, 2026-12-11). The image is ubuntu:26.04 with the runners' own libc6
# and git packages, and in it the GP check matches. README.md, section 2, "The image".

#SBATCH --job-name=twin6
#SBATCH --time=24:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --requeue
#SBATCH --output=logs/%x_%A_%a.out

set -eo pipefail
: "${PLAN_FILE:?}" "${PLAN_NAME:?}" "${TWIN_DIR:?}" "${TWIN_HOURS:?}" "${ORC_HERE:?}"
JOB="$SLURM_ARRAY_TASK_ID"
WORKERS="${SLURM_CPUS_PER_TASK:-4}"
OUTD="out/twin6/slices/$PLAN_NAME/job-$JOB"
echo "plan $PLAN_NAME, job $JOB: array job $SLURM_ARRAY_JOB_ID on $(hostname), $WORKERS CPUs, --hours $TWIN_HOURS" \
    "(restart $SLURM_RESTART_COUNT)"
grep -m1 "model name" /proc/cpuinfo || true

module purge
module load miniforge3
eval "$(conda shell.bash hook)"
conda activate "${TWIN_ENV:-twin6}"
# Round 6's pin, as in twin-slices.yml (bench6 and gpcheck6 set it themselves if unset, and refuse any other)
export TWIN_PIN=portable PYTHONHASHSEED=0
if [ -n "${TWIN_SIF:-}" ]; then
    [ -f "$TWIN_SIF" ] || { echo "no image $TWIN_SIF: bash orc.sh setup twin-sif"; exit 2; }
    module load "${APPTAINER_MODULE:-apptainer/1.4.5-hehrqcp}"
    TWIN_PY="$(command -v python)"
    # --cleanenv: nothing from RHEL's environment (LD_LIBRARY_PATH above all) reaches the image. What the twin reads
    # is passed on by name: every TWIN* variable (the pin, TWIN_WORKERS, ...), PYTHONHASHSEED and XLA_FLAGS
    # (the image sees $HOME, so the environment and the worktrees, and /tmp; a job TMPDIR elsewhere is bound too)
    python() {
        local pass="" v bind=()
        for v in $(compgen -e | grep -E '^(TWIN[A-Z0-9_]*|PYTHONHASHSEED|XLA_FLAGS)$'); do pass="$pass${pass:+,}$v=${!v}"; done
        case ",$pass," in *,TWIN_WORKERS=*) ;; *) [ -z "${TWIN_WORKERS:-}" ] || pass="$pass,TWIN_WORKERS=$TWIN_WORKERS" ;; esac
        case "${TMPDIR:-/tmp}" in /tmp | /tmp/*) ;; *) bind=(--bind "$TMPDIR") ;; esac
        apptainer exec --cleanenv "${bind[@]}" --env "$pass" "$TWIN_SIF" "$TWIN_PY" "$@"
    }
    echo "image: $(basename "$TWIN_SIF"), $(apptainer exec "$TWIN_SIF" ldd --version | head -n 1), $(apptainer exec "$TWIN_SIF" git --version)"
fi
python -c 'import sys; v = "%d.%d.%d" % sys.version_info[:3]; print("python", v); sys.exit(v != "3.14.4")'

cd "$TWIN_DIR/jobs/job-$JOB/vertical-lab"
python ci/twin_slices.py check-tree "$PLAN_FILE"
mkdir -p "$OUTD"
# keep every save and the last wave's logs before this task replaces them, and again at exit; it never stops the task
keep() { bash "$ORC_HERE/twin_keep.sh" "$TWIN_DIR" "$JOB" || echo "twin_keep.sh exited $?: the cron sweep keeps them"; }
keep
# in the plan's directory if this node's /tmp refuses it (m12-2-25 on 2026-12-11: "mktemp: ... Permission denied")
TMPD="$(mktemp -d 2>/dev/null || mktemp -d "$TWIN_DIR/.tmp.XXXXXX")"
stage() {
    local st="$TWIN_DIR/stage/rows-$PLAN_NAME-$JOB"
    rm -rf "$st.tmp"
    if python ci/twin_slices.py manifest "$PLAN_FILE" "$JOB" "$OUTD/ids.log" "$st.tmp" "$TMPD/done_before.txt"; then
        rm -rf "$st"
        mv "$st.tmp" "$st"
    fi
    keep
    rm -rf "$TMPD"
}
trap stage EXIT
# A time limit or a preemption sends SIGTERM: leave through the EXIT trap, so what this task made is staged
trap 'echo "SIGTERM: staging what this task made"; exit 143' TERM
python ci/twin_slices.py done-ids >"$TMPD/done_before.txt"
echo "checkpoints to carry on: $(find out/twin6/checkpoints -name '*.ckpt.xz' 2>/dev/null | wc -l)"

set +e
TWIN_WORKERS="$WORKERS" python -m twin.gpcheck6 --out "$OUTD/gpcheck.json"
rc=$?
set -e
if [ "$rc" -eq 1 ] && python "$ORC_HERE/twin_orc.py" accept-gpcheck "$OUTD/gpcheck.json"; then
    rc=0
fi
if [ "$rc" -ne 0 ]; then
    echo "GP check exit $rc on $(hostname): no rows made here (out/twin6/slices/$PLAN_NAME/job-$JOB/gpcheck.json)"
    exit "$rc"
fi

python ci/twin_slices.py ids "$PLAN_FILE" "$JOB" >"$TMPD/ids.txt"
set +e
python -m twin.bench6 ids "$TMPD/ids.txt" --slice "$PLAN_NAME-$JOB" --workers "$WORKERS" --hours "$TWIN_HOURS" 2>&1 |
    tee "$OUTD/ids.log"
rc=${PIPESTATUS[0]}
set -e
if [ "$rc" -ne 0 ]; then
    echo "bench6 ids exited $rc: a run raised (runs/*.slice-$PLAN_NAME-$JOB.errors.jsonl); the next submit retries it"
fi
exit "$rc"

#!/bin/bash
# One task of the SAAS timing study on ORC (issue 551; saas6.md): the line of TASKS_FILE whose number is the array task
# id plus one, "<campaign> <n> [<n> ...]", run as
#   python -m twin.opt.saas6 bench --campaign <campaign> --n <n ...> --reps $REPS --source orc-$DEVICE --device $DEVICE
# in the study's worktree (SAAS_TREE, the branch at the commit setup fixed). Each fit is a row in this process's own
# shard, $SAAS_OUT/timings.d/<UTC stamp>-<node>-<pid>.jsonl: wall and CPU seconds, n, d, the NUTS settings and what
# the chain reached, the node's CPU, cores, threads and GPU, and the versions. saas_orc.sh fetch brings the shards
# back and folds them into vertical-lab/out/twin6/saas/timings.jsonl.
#
# On CPU the fit is pinned to the job's CPUs (--cpus, the first SLURM_CPUS_PER_TASK of those Slurm allowed): JAX's
# thread pool follows the affinity, not XLA's flags. On GPU, JAX computes on the one GPU (JAX_PLATFORMS=cuda) and the
# task stops if JAX finds none.
#
# saas_orc.sh submit is the way to submit it: it writes TASKS_FILE and sets SAAS_TREE, SAAS_OUT, SAAS_ENV, DEVICE and
# REPS. Its TIME, CPUS, MEM, QOS, CONSTRAINT, GPUS and EXCLUDE override the lines below.

#SBATCH --job-name=saas6
#SBATCH --time=03:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
#SBATCH --output=logs/%x_%A_%a.out

set -eo pipefail
: "${TASKS_FILE:?}" "${SAAS_TREE:?}" "${SAAS_OUT:?}" "${SAAS_ENV:?}" "${DEVICE:?}" "${REPS:?}"
read -r CAMPAIGN NS < <(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" "$TASKS_FILE") || true
[ -n "$CAMPAIGN" ] && [ -n "$NS" ] || { echo "no task $SLURM_ARRAY_TASK_ID in $(basename "$TASKS_FILE")"; exit 2; }
echo "saas6 $DEVICE: task $SLURM_ARRAY_TASK_ID ($CAMPAIGN, n = $NS, $REPS rep(s)) of array job $SLURM_ARRAY_JOB_ID" \
    "on $(hostname), ${SLURM_CPUS_PER_TASK:-1} CPU(s)"
grep -m1 "model name" /proc/cpuinfo || true
[ "$DEVICE" = gpu ] && { nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader || true; }

module purge
module load miniforge3
eval "$(conda shell.bash hook)"
conda activate "$SAAS_ENV"
export TWIN_PIN=portable PYTHONHASHSEED=0 TWIN_SAAS_OUT="$SAAS_OUT" PYTHONDONTWRITEBYTECODE=1
cd "$SAAS_TREE/vertical-lab"

read -ra NLIST <<< "$NS"
args=(--campaign "$CAMPAIGN" --n "${NLIST[@]}" --reps "$REPS" --source "orc-$DEVICE" --device "$DEVICE")
if [ "$DEVICE" = cpu ]; then
    cpus="$(python -c 'import os; c = sorted(os.sched_getaffinity(0)); print(",".join(map(str, c[:int(os.environ.get("SLURM_CPUS_PER_TASK", "1"))])))')"
    args+=(--cpus "$cpus")
    export JAX_PLATFORMS=cpu
else
    export JAX_PLATFORMS=cuda
fi
[ "${X64:-0}" = 1 ] && args+=(--x64)
python -m twin.opt.saas6 bench "${args[@]}"

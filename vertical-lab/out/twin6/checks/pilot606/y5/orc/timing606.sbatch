#!/bin/bash
# PR 606, five years: one task of ORC's timing test (y5/orc/README.md section 5). Submitted by `orc606.sh timing`.
# Everything the twin runs is simulated. Each task is one line of TASKS_FILE (array task id + 1):
#   kernels-cpu                      kernels606.py cpu at 1, 4, 8 and 16 threads (this task holds 16 CPUs)
#   kernels-gpu                      kernels606.py gpu on the task's one GPU, float64
#   state POLICY                     the automated lab's POLICY, seed 0, day 0 to day 365 on STATE_T (16) threads with
#                                    the campaign's options and DAYS=1826, keeping NAME.d365.ckpt.xz (stop_h=8760); a
#                                    state task that its 22 h ends resumes from its own save when submitted again
#                                    (year 1 of bofn7 and pkgfn3_ga is 17-74 CPU-hours at the high end)
#   segment POLICY T                 that state carried on for 20 simulated days (to hour 9,240) on T threads: wall
#                                    seconds a simulated day and a decision, the speedup over T=1
#   prof KIND N T                    prof5y.py on gpbo7_cal's day-365 state grown to N rows, KIND gpbo7 or
#                                    gpbo7_cal, parts fit (MAP refits) and acq, on T threads, timed in wall seconds
#   prunecmp KIND N                  (2027-01-01) prof5y.py on KIND's own day-365 state (gpbo7_cal or saasbo7) grown to
#                                    N rows (2,500 or 4,500), one pick's acquisition with prune606 and every pruning
#                                    checked against BoTorch's dense prune_inferior_points (lean_check=1), under
#                                    PRUNECMP_MEM less 8 GB; prune606.STATS["differ"] > 0 at either size sends the fully
#                                    Bayesian planners to BoTorch's pruning (prune=0). Memory of both is recorded
# Results go to Y5/timing/; `orc606.sh decide` reads them.

#SBATCH --job-name=y5-timing
#SBATCH --time=24:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=32G
#SBATCH --output=logs/%x_%A_%a.out

set -uo pipefail
: "${Y5:?}" "${TASKS_FILE:?}"
read -r MODE A1 A2 A3 < <(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" "$TASKS_FILE") || true
[ -n "${MODE:-}" ] || { echo "no task $SLURM_ARRAY_TASK_ID"; exit 2; }
T="$Y5/timing"
mkdir -p "$T"
[ "$(git -C "$Y5/tree" rev-parse HEAD)" = "$(cat "$Y5/commit")" ] || { echo "worktree moved"; exit 2; }
module purge
module load miniforge3
eval "$(conda shell.bash hook)"
export PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 MALLOC_ARENA_MAX=2 TWIN_PIN="${TWIN_PIN:-off}"
cd "$Y5/tree/vertical-lab"
P=out/twin6/checks/pilot606
echo "timing $MODE $A1 $A2 $A3 on $(hostname -s | cut -c1-4)*: $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2)"
opts() {   # the campaign's options for the automated lab's POLICY, seed 0 (jobs_s2.py spec), without keep
    python $P/stage2/jobs_s2.py spec "vertical_$1_s0" | cut -d' ' -f6- | tr ' ' '\n' | grep -v '^keep=' | tr '\n' ' '
}
cap_kb() {   # the campaign's address-space cap for POLICY (orc606.py MEM_GB: 8-48 GB)
    python $P/y5/orc/orc606.py runs --only "vertical_$1_s2" | python -c 'import json,sys; print(json.loads(sys.stdin.readline())["mem_kb"])'
}
case "$MODE" in
    kernels-cpu)
        conda activate "${TWIN_ENV:-twin6}"
        python $P/y5/orc/kernels606.py cpu "$T/kernels_cpu_${SLURM_JOB_ID}.json" ;;
    kernels-gpu)
        conda activate "${GPU_ENV:-vcl-gpu}"
        nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader || true
        python $P/y5/orc/kernels606.py gpu "$T/kernels_gpu_${SLURM_JOB_ID}.json" ;;
    state)
        conda activate "${TWIN_ENV:-twin6}"
        ST="${STATE_T:-16}"
        export OMP_NUM_THREADS="$ST" OPENBLAS_NUM_THREADS="$ST" MKL_NUM_THREADS="$ST"
        D="$T/state/$A1"; mkdir -p "$D"
        ( ulimit -v "$(cap_kb "$A1")"; exec python $P/pilot606.py vertical "$A1" 0 1826 "$D" hours=22 keep=365 \
              threads="$ST" stop_h=8760 $(opts "$A1") ) >> "$D/console.log" 2>&1
        echo "exit $?"; ls -la "$D" ;;
    segment)
        conda activate "${TWIN_ENV:-twin6}"
        export OMP_NUM_THREADS="$A2" OPENBLAS_NUM_THREADS="$A2" MKL_NUM_THREADS="$A2"
        S="$T/state/$A1/vertical_${A1}_s0.d365.ckpt.xz"
        [ -f "$S" ] || { echo "no state $S (run the state tasks first)"; exit 2; }
        D="$T/segment/${A1}_t$A2"; rm -rf "$D"; mkdir -p "$D"
        cp "$S" "$D/vertical_${A1}_s0.ckpt.xz"
        ( ulimit -v "$(cap_kb "$A1")"; exec python $P/pilot606.py vertical "$A1" 0 1826 "$D" hours=22 threads="$A2" \
              stop_h=9240 $(opts "$A1") ) > "$D/console.log" 2>&1
        echo "exit $?" ;;
    prof)
        conda activate "${TWIN_ENV:-twin6}"
        export OMP_NUM_THREADS="$A3" OPENBLAS_NUM_THREADS="$A3" MKL_NUM_THREADS="$A3"
        S="$T/state/gpbo7_cal/vertical_gpbo7_cal_s0.d365.ckpt.xz"
        [ -f "$S" ] || { echo "no state $S (run the state tasks first)"; exit 2; }
        mkdir -p "$T/prof"
        # the campaign's paths (2027-01-01): gpbo7 on BoTorch's own path (fast_map=0), one full call of 256 candidates
        # at every size (nbot), so the memory of a real call is measured; gpbo7_cal with prune606 and fast606
        extra="fast=0 ncand=256 nbot=256"; [ "$A1" = gpbo7_cal ] && extra="lean=1 lean_check=0"
        ( ulimit -v $((30 * 1048576)); exec python $P/y5/prof/prof5y.py "$S" "$A2" "$T/prof/${A1}_${A2}_t$A3.json" \
              parts=fit,acq kind="$A1" threads="$A3" clock=wall $extra ) > "$T/prof/${A1}_${A2}_t$A3.log" 2>&1
        echo "exit $?" ;;
    prunecmp)
        conda activate "${TWIN_ENV:-twin6}"
        export OMP_NUM_THREADS=16 OPENBLAS_NUM_THREADS=16 MKL_NUM_THREADS=16
        S="$T/state/$A1/vertical_${A1}_s0.d365.ckpt.xz"
        [ -f "$S" ] || { echo "no state $S (run the state tasks first)"; exit 2; }
        mkdir -p "$T/prunecmp"
        pm="${PRUNECMP_MEM:-300G}"; cap=$(( (${pm%G} - 8) * 1048576 ))
        ( ulimit -v "$cap"; exec python $P/y5/prof/prof5y.py "$S" "$A2" "$T/prunecmp/${A1}_${A2}.json" parts=acq \
              kind="$A1" lean=1 lean_check=1 ncand=8 nbot=8 threads=16 clock=wall ) \
              > "$T/prunecmp/${A1}_${A2}.log" 2>&1
        echo "exit $?" ;;
    *) echo "unknown mode $MODE"; exit 2 ;;
esac

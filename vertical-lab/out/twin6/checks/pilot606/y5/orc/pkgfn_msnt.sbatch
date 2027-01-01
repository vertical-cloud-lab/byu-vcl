#!/bin/bash
# PR 606, five years: one run of the authors' pKGFN at the MS&T level on ORC (y5/orc/README.md section 6), one task of
# an array over TASKS_FILE lines "KAPPA SEED". Submitted by `orc606.sh submit-pkgfn`. Everything it runs is simulated.
#
# The run is digital-alloy-lab PR 656's `pkgfn_authors.py` (copied unchanged into this repo, msnt/SOURCES.md) in the
# authors' pinned environment (PKGFN_ENV: Python 3.9, BoTorch 0.8.4, GPyTorch 1.10, torch 2.0.1 CPU), importing
# frazier-lab/partial_kgfn at 501924b with PR 656's two-line `upstream.patch` (PKGFN_SRC). EFFORT is the search:
# `reduced` (PR 656's runs: 2 restarts from 16 raw samples for the KG searches, 10 from 100 for the Thompson-sample
# maximizers) or `authors` (70 from 700 for every search). The adapter saves its whole state after every step
# (ckpt/.../latest.pt, and the node GPs every 5 steps) and resumes from it, so a task that Slurm ends loses at most
# one step. The task runs the adapter under `timeout` for LINK_H hours; if the result is still missing it resubmits
# itself (SELF_RESUBMIT=1) unless it has failed MAX_FAILS (3) times other than by that timeout, and `orc606.sh
# submit-pkgfn` sends again any run with no result that isn't queued and hasn't failed 3 times.

#SBATCH --job-name=y5-pkgfn
#SBATCH --time=72:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
#SBATCH --output=logs/%x_%A_%a.out

set -uo pipefail
: "${Y5:?}" "${TASKS_FILE:?}" "${EFFORT:?}" "${LINK_H:?}"
read -r K S < <(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" "$TASKS_FILE") || true
[ -n "${K:-}" ] && [ -n "${S:-}" ] || { echo "no task $SLURM_ARRAY_TASK_ID"; exit 2; }
[ "$(git -C "$Y5/tree" rev-parse HEAD)" = "$(cat "$Y5/commit")" ] || { echo "worktree moved"; exit 2; }
module purge
module load miniforge3
eval "$(conda shell.bash hook)"
conda activate "${PKGFN_ENV:-pkgfn39}"
export PKGFN_SRC="$Y5/pkgfn/partial_kgfn" PKGFN_EFFORT="$EFFORT" PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
LR="$Y5/tree/vertical-lab/out/twin6/checks/pilot606/msnt/src/bofn-prelim/library-reference"
OUT="$Y5/pkgfn/results/$EFFORT"
CK="$Y5/pkgfn/ckpt/$EFFORT"
KT="$(python -c "print(f'k{float(\"$K\"):g}')")"
RES="$OUT/$KT/pkgfn_ref_s$S.json"
mkdir -p "$OUT/$KT" "$Y5/pkgfn/logs"
if [ -f "$RES" ]; then echo "k=$K s=$S: done"; exit 0; fi
echo "pKGFN (authors', $EFFORT) k=$K s=$S: task $SLURM_ARRAY_TASK_ID of $SLURM_ARRAY_JOB_ID on $(hostname -s | cut -c1-4)*"
timeout --signal=TERM --kill-after=300 "$(python -c "print(int(float('$LINK_H') * 3600))")" \
    python "$LR/pkgfn_authors.py" --kappa "$K" --seed "$S" --out "$OUT" --ckpt "$CK" \
    >> "$Y5/pkgfn/logs/${KT}_s${S}_${EFFORT}.log" 2>&1
rc=$?
echo "exit $rc; result: $([ -f "$RES" ] && echo yes || echo no)"
# a failure (not the link's own timeout, 124) is counted; after MAX_FAILS (3) the run waits for a person
FAILS="$Y5/pkgfn/logs/${KT}_s${S}_${EFFORT}.fails"
if [ ! -f "$RES" ] && [ "$rc" != 124 ]; then echo "$SLURM_JOB_ID $rc" >> "$FAILS"; fi
nf="$(cat "$FAILS" 2>/dev/null | wc -l)"
if [ "$nf" -ge "${MAX_FAILS:-3}" ]; then echo "k=$K s=$S: $nf failures; not resubmitted (read its log)"; fi
if [ ! -f "$RES" ] && [ "$nf" -lt "${MAX_FAILS:-3}" ] && [ "${SELF_RESUBMIT:-1}" = 1 ] && command -v sbatch > /dev/null; then
    sbatch --job-name="$SLURM_JOB_NAME" --array="$SLURM_ARRAY_TASK_ID" --time="$SB_TIME" --cpus-per-task=1 \
        --mem="$SB_MEM" ${SB_QOS:+--qos="$SB_QOS"} ${SB_CONSTRAINT:+--constraint="$SB_CONSTRAINT"} \
        --output="$Y5/logs/%x_%A_%a.out" --export=ALL "$Y5/tree/vertical-lab/out/twin6/checks/pilot606/y5/orc/pkgfn_msnt.sbatch" \
        && echo "resubmitted" || echo "could not resubmit; orc606.sh submit-pkgfn will"
fi
[ -f "$RES" ] || [ "$rc" = 124 ]

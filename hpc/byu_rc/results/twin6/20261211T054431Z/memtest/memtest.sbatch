#!/bin/bash
#SBATCH --job-name=r6g-memtest
#SBATCH --time=00:45:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=40G
#SBATCH --constraint=zen3
#SBATCH --exclude=m12-2-25
#SBATCH --output=logs/%x_%j.out
# One run of tier1b_orc job 1 for --hours 0.35, natively (MODE=native) or in the image (MODE=image), with the run
# process's RSS sampled every 30 s: does the image change the memory the twin uses? Issue 557, 2026-12-11.
# Everything is simulated. Each mode has its own scratch worktree at dbcb303, outside every plan.
set -eo pipefail
module purge; module load miniforge3; eval "$(conda shell.bash hook)"; conda activate twin6
export TWIN_PIN=portable PYTHONHASHSEED=0
W="$HOME/vcl_hpc/r6g_memtest"
cd "$W/wt-$MODE/vertical-lab"
grep -m1 "model name" /proc/cpuinfo; echo "mode $MODE on $(hostname)"
PY="$(command -v python)"
if [ "$MODE" = image ]; then
    module load apptainer/1.4.5-hehrqcp
    run() { apptainer exec --cleanenv --env TWIN_PIN=portable,PYTHONHASHSEED=0 "$HOME/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif" "$PY" "$@"; }
else
    run() { "$PY" "$@"; }
fi
sample() {
    while true; do
        r=$(ps -u "$(id -u)" -o rss=,comm= | awk '$2 == "python" {print $1}' | sort -n | tail -1)
        echo "$(date -u +%s) ${r:-0}" >> "$W/rss-$MODE.txt"
        "$PY" -c 'import time; time.sleep(30)'
    done
}
sample &
mon=$!
run -m twin.bench6 ids "$W/ids.txt" --slice "memtest-$MODE" --workers 1 --hours 0.35 2>&1 | tail -5 || true
kill "$mon" 2>/dev/null || true
echo "max RSS KiB: $(sort -k2 -n "$W/rss-$MODE.txt" | tail -1)"

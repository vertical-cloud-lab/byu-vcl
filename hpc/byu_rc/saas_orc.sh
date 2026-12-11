#!/bin/bash
# The SAAS timing study on BYU's supercomputer (ORC), issue 551: one NUTS fit at BoTorch's default settings
# (fit_fully_bayesian_model_nuts: 512 warm-up steps, 256 samples, thinning 16) per campaign and n, on CPU
# (CONSTRAINT=zen3) and on one L40S, each fit a row of vertical-lab/out/twin6/saas/timings.jsonl, the record the
# runner's fits are in. Shaped after orc.sh next to it (on main), and self-contained: hpc/ is on main, and this
# study runs from the SAAS branch's own tree. saas6.md says how to start it, and what the results go into.
#
#   bash saas_orc.sh setup [cpu|gpu|both] [BRANCH]   on a login node (compute nodes have no internet): the study's
#                                                    worktree (BRANCH, default claude/issue-551-20261209-0414, at the
#                                                    commit it has then; later calls keep that commit) and the
#                                                    environments: SAAS_ENV (round 6's pins plus JAX, NumPyro) and
#                                                    SAAS_GPU_ENV (the same plus jax[cuda12])
#   bash saas_orc.sh submit cpu|gpu                  the job array: on CPU one task per campaign and n, for each
#                                                    CPU count in CPUS_LIST; on GPU one task per campaign, every n
#   bash saas_orc.sh status                          the study's jobs in the queue, and the fits recorded so far
#   bash saas_orc.sh pack                            the shards, the jobs' accounting and their logs as one tarball,
#                                                    home paths and the username scrubbed (fetch calls it)
#   bash saas_orc.sh fetch                           ON THE RUNNER, in this repo's checkout: pack over the open
#                                                    connection, copy, put the shards in out/twin6/saas/timings.d/,
#                                                    fold them in, and write timings.md and the cost estimate
#
# Settings come from the environment: N (default "25 50 100 200 300 400 500 600"), CAMPAIGNS ("flaime_al onr_cu"),
# REPS (2), CPUS_LIST (CPU counts for the CPU arrays, "1 4"), X64 (1: float64 in JAX; BoTorch's default, kept,
# is float32), QOS (CPU: normal; GPU: left to ORC, which puts an L40S job on m13l), TIME (CPU 03:00:00, GPU
# 04:00:00), MEM (8G, GPU 16G), GPUS (l40s:1), CONSTRAINT (CPU: zen3), EXCLUDE (GPU jobs: cs-1-2,dw-1-5,dw-2-4, as
# orc.sh), REPO (~/byu-vcl), VCL_HPC_DIR (~/vcl_hpc), SAAS_ENV (twin6-saas), SAAS_GPU_ENV (twin6-saas-gpu).
# Everything is simulated.

set -eo pipefail
ACTION="${1:-}"
WHAT="${2:-}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export REPO="${REPO:-$HOME/byu-vcl}"
export WORK="${VCL_HPC_DIR:-$HOME/vcl_hpc}"
SAAS="$WORK/saas6"                  # the study: tree/ (the worktree), out/timings.d (the shards), tasks, jobs
SAAS_BRANCH="${SAAS_BRANCH:-claude/issue-551-20261209-0414}"
export SAAS_ENV="${SAAS_ENV:-twin6-saas}"
export SAAS_GPU_ENV="${SAAS_GPU_ENV:-twin6-saas-gpu}"
N="${N:-25 50 100 200 300 400 500 600}"
CAMPAIGNS="${CAMPAIGNS:-flaime_al onr_cu}"
REPS="${REPS:-2}"
CPUS_LIST="${CPUS_LIST:-1 4}"
GPUS="${GPUS:-l40s:1}"
EXCLUDE="${EXCLUDE-cs-1-2,dw-1-5,dw-2-4}"
ORC_REPO_PATH="${ORC_REPO_PATH:-~/vcl_hpc/saas6/tree}"   # fetch: the study's tree on ORC, as the remote shell sees it
JAX_CUDA="${JAX_CUDA:-jax[cuda12]==0.9.2}"   # the CUDA build of requirements-saas.txt's JAX

die() { echo "$*" >&2; exit 1; }

# Home paths, the username and the numeric user id out of anything shown in a public thread (orc.sh's scrub).
scrub() {
    local uid; uid="$(id -u)"
    if [ -n "${USER:-}" ]; then
        sed -e "s#$HOME#~#g" -e "s#\b$USER\b#<user>#g" -e "s#\b$uid\b#<uid>#g"
    else
        sed -e "s#$HOME#~#g" -e "s#\b$uid\b#<uid>#g"
    fi
}

activate() {
    if [ "${CONDA_DEFAULT_ENV:-}" != "$1" ]; then
        module load miniforge3
        eval "$(conda shell.bash hook)"
        conda activate "$1"
    fi
}

ensure_repo() {  # a partial clone: every branch's history, file contents fetched when a checkout needs them
    [ -d "$REPO/.git" ] || git clone -q --filter=blob:none https://github.com/vertical-cloud-lab/byu-vcl.git "$REPO"
}

# The study's worktree, made once on the login node at the branch's commit then (a compute node can't fetch the files
# a checkout needs, the tier 1 event logs bench_data reads among them). Every row records the commit and twin tree.
ensure_tree() {
    local branch="${1:-$SAAS_BRANCH}" commit
    if [ -d "$SAAS/tree" ]; then
        [ -f "$SAAS/commit" ] || git -C "$SAAS/tree" rev-parse HEAD > "$SAAS/commit"   # a tree made by hand
        [ -f "$SAAS/branch" ] || echo "$branch" > "$SAAS/branch"
        mkdir -p "$SAAS/out/timings.d" "$WORK/logs"
        echo "study tree at $(cat "$SAAS/branch") $(cut -c1-7 "$SAAS/commit"); to move it: git -C ~/byu-vcl worktree remove ~/vcl_hpc/saas6/tree, then setup again" |
            scrub
        return 0
    fi
    ensure_repo
    git -C "$REPO" fetch -q origin "$branch"
    commit="$(git -C "$REPO" rev-parse FETCH_HEAD)"
    mkdir -p "$SAAS/out/timings.d" "$WORK/logs"
    git -C "$REPO" worktree add -q --detach "$SAAS/tree" "$commit"
    echo "$commit" > "$SAAS/commit"
    echo "$branch" > "$SAAS/branch"
    echo "study tree fixed at $branch ${commit:0:7}"
}

# ------------------------------------------------------------------------------------------------- setup
make_env() {  # NAME [extra pip requirement]: Python 3.14.4, torch CPU, out/twin6/requirements-saas.txt (round 6's pins
              # plus JAX and NumPyro), and the extra
    local name="$1" extra="${2:-}" req="$SAAS/tree/vertical-lab/out/twin6/requirements-saas.txt" torch_pin
    [ -f "$req" ] || die "no requirements-saas.txt in the study tree"
    module load miniforge3
    eval "$(conda shell.bash hook)"
    if [ -d "$HOME/.conda/envs/$name" ]; then
        echo "environment $name exists; remove it to rebuild: conda env remove -n $name"
    else
        mamba create -y -q -n "$name" -c conda-forge python=3.14.4
        conda activate "$name"
        export PIP_TIMEOUT=600 PIP_RETRIES=2 PIP_DISABLE_PIP_VERSION_CHECK=1
        torch_pin="$(grep -E '^torch==' "$(dirname "$req")/requirements.txt" | sed 's/+cpu$//')"
        python -m pip install -q --index-url https://download.pytorch.org/whl/cpu "${torch_pin:-torch}"
        python -m pip install -q -r "$req"
        [ -z "$extra" ] || python -m pip install -q "$extra"
        conda deactivate
    fi
    activate "$name"
    python -c 'import sys, torch, botorch, jax, numpyro; print("python", "%d.%d.%d" % sys.version_info[:3], "torch", torch.__version__, "botorch", botorch.__version__, "jax", jax.__version__, "numpyro", numpyro.__version__)'
    # the fit's defaults, read from the installed BoTorch (twin/opt/saas6.py nuts_defaults)
    (cd "$SAAS/tree/vertical-lab" && python -c 'from twin.opt import saas6; print("NUTS defaults", saas6.nuts_defaults())')
    conda deactivate
}

setup() {
    local which="${1:-both}"
    ensure_tree "${2:-}"
    case "$which" in
    cpu) make_env "$SAAS_ENV" ;;
    gpu) make_env "$SAAS_GPU_ENV" "$JAX_CUDA" ;;
    both) make_env "$SAAS_ENV"; make_env "$SAAS_GPU_ENV" "$JAX_CUDA" ;;
    *) die "usage: bash saas_orc.sh setup [cpu|gpu|both] [BRANCH]" ;;
    esac
    echo "the GPU environment can't see a GPU on a login node; its job stops if JAX finds none there"
}

# ------------------------------------------------------------------------------------------------- submit
submit() {
    local dev="$1" stamp tasks n_tasks jobs="" c k cpus
    [ -d "$SAAS/tree" ] || die "no study tree: bash saas_orc.sh setup first"
    stamp="$(date -u +%Y%m%dT%H%M%SZ)"
    mkdir -p "$SAAS/tasks" "$SAAS/out/timings.d" "$WORK/logs"
    tasks="$SAAS/tasks/$dev-$stamp.txt"
    : > "$tasks"
    case "$dev" in
    cpu)
        for c in $CAMPAIGNS; do for k in $N; do echo "$c $k" >> "$tasks"; done; done
        n_tasks="$(wc -l < "$tasks")"
        cd "$WORK"   # sbatch writes logs/ relative to here
        for cpus in $CPUS_LIST; do
            local q="${QOS-normal}" t="${TIME:-03:00:00}" m="${MEM:-8G}" con="${CONSTRAINT-zen3}" id
            id="$(sbatch --parsable --job-name="saas6-cpu$cpus" --array="0-$((n_tasks - 1))" --time="$t" \
                --cpus-per-task="$cpus" --mem="$m" ${q:+--qos="$q"} ${con:+--constraint="$con"} \
                --export="ALL,TASKS_FILE=$tasks,SAAS_TREE=$SAAS/tree,SAAS_OUT=$SAAS/out,SAAS_ENV=$SAAS_ENV,DEVICE=cpu,REPS=$REPS,X64=${X64:-0}" \
                "$HERE/saas_timing.sbatch")"
            jobs="$jobs $id"
            echo "CPU, $cpus CPU(s) a fit: array job $id, $n_tasks tasks (TIME=$t, MEM=$m, QOS=${q:-default}${con:+, CONSTRAINT=$con})"
        done
        ;;
    gpu)
        for c in $CAMPAIGNS; do echo "$c $N" >> "$tasks"; done
        n_tasks="$(wc -l < "$tasks")"
        cd "$WORK"
        local q="${QOS-}" t="${TIME:-04:00:00}" m="${MEM:-16G}" id
        id="$(sbatch --parsable --job-name=saas6-gpu --array="0-$((n_tasks - 1))" --time="$t" --cpus-per-task="${CPUS:-4}" \
            --mem="$m" --gpus="$GPUS" ${q:+--qos="$q"} ${EXCLUDE:+--exclude="$EXCLUDE"} \
            --export="ALL,TASKS_FILE=$tasks,SAAS_TREE=$SAAS/tree,SAAS_OUT=$SAAS/out,SAAS_ENV=$SAAS_GPU_ENV,DEVICE=gpu,REPS=$REPS,X64=${X64:-0}" \
            "$HERE/saas_timing.sbatch")"
        jobs="$jobs $id"
        echo "GPU ($GPUS): array job $id, $n_tasks tasks, every n in each (TIME=$t, MEM=$m, QOS=${q:-left to ORC})"
        ;;
    *) die "usage: bash saas_orc.sh submit cpu|gpu" ;;
    esac
    echo "$stamp $dev$jobs" >> "$SAAS/jobs.txt"
    echo "next: bash saas_orc.sh status; when the jobs are done, saas_orc.sh fetch from the runner"
}

# ------------------------------------------------------------------------------------------------- status
status() {
    { squeue --me -o "%.18i %.22j %.8T %.10M %.12l %.10q %R" | awk 'NR == 1 || $2 ~ /^saas6/'; } || echo "squeue failed"
    [ -d "$SAAS" ] || { echo "no study yet: bash saas_orc.sh setup"; return 0; }
    echo "study tree: $(cat "$SAAS/branch" 2>/dev/null) $(cut -c1-7 "$SAAS/commit" 2>/dev/null)"
    python3 - "$SAAS/out/timings.d" <<'PY' | scrub
import collections, json, pathlib, sys
rows = []
for f in sorted(pathlib.Path(sys.argv[1]).glob("*.jsonl")):
    rows += [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
c = collections.defaultdict(list)
for r in rows:
    if r.get("event") == "bench_fit":
        c[(r.get("source"), r["hw"].get("cpus_allowed"), r["campaign"], r["n"])].append(r["wall_s"])
print(f"{len(rows)} rows recorded")
for k, w in sorted(c.items(), key=lambda kv: (str(kv[0][0]), kv[0][1] or 0, kv[0][2], kv[0][3])):
    print(f"  {k[0]:8} {k[1]} CPU(s)  {k[2]:9}  n={k[3]:<4} fits {len(w)}  wall s " + ", ".join(f"{x:.1f}" for x in w))
PY
}

# ------------------------------------------------------------------------------------------------- pack, fetch
pack() {  # -> prints the tarball's path under the home directory
    local stamp tmp out ids
    stamp="$(date -u +%Y%m%dT%H%M%SZ)"
    mkdir -p "$WORK/fetch"
    tmp="$(mktemp -d "$WORK/fetch/.pack.XXXXXX")"
    mkdir -p "$tmp/saas6/timings.d" "$tmp/saas6/logs"
    cp "$SAAS"/out/timings.d/*.jsonl "$tmp/saas6/timings.d/" 2>/dev/null || true
    cp "$SAAS/jobs.txt" "$tmp/saas6/" 2>/dev/null || true
    cp "$SAAS/commit" "$SAAS/branch" "$tmp/saas6/" 2>/dev/null || true
    for ids in $(awk '{for (i = 3; i <= NF; i++) print $i}' "$SAAS/jobs.txt" 2>/dev/null); do
        cp "$WORK"/logs/saas6-*_"$ids"_*.out "$tmp/saas6/logs/" 2>/dev/null || true
    done
    ids="$(awk '{for (i = 3; i <= NF; i++) print $i}' "$SAAS/jobs.txt" 2>/dev/null | paste -sd, -)"
    if [ -n "$ids" ]; then
        SLURM_TIME_FORMAT=%s sacct -X -n -P -j "$ids" \
            --format=JobID,JobName,Partition,QOS,State,ExitCode,Submit,Start,End,Elapsed,NodeList,AllocTRES \
            > "$tmp/saas6/sacct.txt" 2>/dev/null || rm -f "$tmp/saas6/sacct.txt"
    fi
    # the logs and the accounting scrubbed; the rows checked (they hold no paths), and refused if one names the home
    # directory or the user
    local f
    for f in "$tmp"/saas6/logs/*.out "$tmp"/saas6/sacct.txt "$tmp"/saas6/jobs.txt; do
        [ -f "$f" ] || continue
        scrub < "$f" > "$f.s" && mv "$f.s" "$f"
    done
    for f in "$tmp"/saas6/timings.d/*.jsonl; do
        [ -f "$f" ] || continue
        if grep -qF -- "$HOME" "$f" || { [ -n "${USER:-}" ] && grep -qw -- "$USER" "$f"; }; then
            rm -rf "$tmp"
            die "a row in $(basename "$f") names the home directory or the user: not packed"
        fi
    done
    out="$WORK/fetch/saas6-$stamp.tar.gz"
    tar -czf "$out" -C "$tmp" .
    rm -rf "$tmp" 2> /dev/null || true
    echo "${out#"$HOME"/}"
}

packed_path() {  # pack's answer out of what ORC's login shell prints around it (orc.sh's packed_path)
    sed 's/\x1b\[[0-9;]*[A-Za-z]//g' | { grep -oE '[A-Za-z0-9._/~-]*fetch/[A-Za-z0-9._-]+\.tar\.gz' || true; } | tail -n1
}

fetch() {  # on the runner
    local top remote tmp stamp dest py
    ssh -O check orc 2>/dev/null || die "fetch runs on the runner, where the ORC connection is open (ssh -O check orc failed)"
    top="$(git -C "$HERE" rev-parse --show-toplevel)"
    remote="$(ssh orc "bash -lc \"bash $ORC_REPO_PATH/hpc/byu_rc/saas_orc.sh pack\"" \
        2> >(sed -E 's#/home/[^/[:space:]]+#~#g' >&2) | packed_path)" || die "pack failed on ORC"
    case "$remote" in vcl_hpc/fetch/*.tar.gz | */fetch/*.tar.gz) ;; *) die "pack failed on ORC" ;; esac
    tmp="$(mktemp -d)"
    scp -q "orc:$remote" "$tmp/fetch.tar.gz"
    mkdir -p "$tmp/x"
    tar -xzf "$tmp/fetch.tar.gz" -C "$tmp/x"
    stamp="$(basename "$remote" .tar.gz)"
    stamp="${stamp#saas6-}"
    dest="$top/hpc/byu_rc/results/saas6/$stamp"
    mkdir -p "$dest" "$top/vertical-lab/out/twin6/saas/timings.d"
    cp -r "$tmp/x/saas6/logs" "$dest/" 2>/dev/null || true
    cp "$tmp"/x/saas6/{sacct.txt,jobs.txt,commit,branch} "$dest/" 2>/dev/null || true
    cp "$tmp"/x/saas6/timings.d/*.jsonl "$top/vertical-lab/out/twin6/saas/timings.d/" 2>/dev/null || true
    py="${PYTHON:-python3}"
    (cd "$top/vertical-lab" && "$py" -m twin.opt.saas6 fold && "$py" -m twin.opt.saas6 summary &&
        "$py" -m twin.opt.saas6 estimate)
    rm -rf "$tmp"
    echo "rows folded into vertical-lab/out/twin6/saas/timings.jsonl (fold skips rows it has); the jobs' logs and"
    echo "accounting in hpc/byu_rc/results/saas6/$stamp. Review, then commit both, with timings.md and cost.md"
}

# ------------------------------------------------------------------------------------------------- main
case "$ACTION" in
setup) setup "${2:-both}" "${3:-}" ;;
submit) submit "$WHAT" ;;
status) status ;;
pack) pack ;;
fetch) fetch ;;
*)
    echo "usage: bash saas_orc.sh {setup|submit|status|pack|fetch} ...; see the top of this file" >&2
    exit 2
    ;;
esac

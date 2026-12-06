#!/bin/bash
# byu-vcl on BYU's supercomputer (ORC): the login-node entry point. A claude-orc session calls it over SSH,
#   ssh orc 'bash -lc "bash ~/byu-vcl/hpc/byu_rc/orc.sh status"'
# and it also works by hand or from a login-node crontab. Shaped after matsci-opt-benchmarks'
# scripts/crabnet_hyperparameter/byu_rc/orc.sh (its claude/byu-rc-rerun branch). See README.md next to it.
#
#   bash orc.sh setup smoke|twin [BRANCH]|lpbf REF URL   environments and downloads, on a login node (compute
#                                                        nodes have no internet)
#   bash orc.sh smoke                                    a CPU job array of 4 tasks and one GPU job (nvidia-smi,
#                                                        a PyTorch CUDA check, a headless Blender render)
#   bash orc.sh submit twin PLAN [BRANCH]                a round 6 plan's jobs with runs left, as one job array
#                                                        (PLAN relative to vertical-lab/, e.g.
#                                                        out/twin6/slices/tier1b.json; BRANCH claude/twin-round6)
#   bash orc.sh submit lpbf [SCENE ...]                  one GPU job rendering the LPBF videos in Unreal (a draft)
#   bash orc.sh status [smoke | twin PLAN]               queue, GPU types, node features, quota; then the smoke
#                                                        results, or what each of a plan's jobs has left
#   bash orc.sh pack smoke | twin PLAN                   what fetch brings back, as one tarball, home paths and
#                                                        the username scrubbed (fetch calls it)
#   bash orc.sh fetch smoke | twin PLAN                  ON THE RUNNER, in this repo's checkout: pack over the open
#                                                        connection, copy, unpack; for the twin, fold the rows in
#                                                        with vertical-lab/ci/twin_slices.py fold
#
# submit is safe to repeat and is how preempted tasks get rerun: a task that was cancelled rather than requeued,
# hit its time limit or failed still has runs to do and is no longer queued, so it goes back in. Settings come
# from the environment: QOS, TIME, MEM, CPUS, GPUS, CONSTRAINT, EXCLUDE, THROTTLE, HOURS, plus REPO (default
# ~/byu-vcl), VCL_HPC_DIR (default ~/vcl_hpc), GPU_ENV, TWIN_ENV and BLENDER_VERSION. README.md lists them.

set -eo pipefail

ACTION="${1:-}"
WHAT="${2:-}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export REPO="${REPO:-$HOME/byu-vcl}"
export WORK="${VCL_HPC_DIR:-$HOME/vcl_hpc}"
export GPU_ENV="${GPU_ENV:-vcl-gpu}"
export TWIN_ENV="${TWIN_ENV:-twin6}"
BLENDER_VERSION="${BLENDER_VERSION:-5.2.5}"
export BLENDER="${BLENDER:-$WORK/apps/blender-$BLENDER_VERSION-linux-x64/blender}"
TWIN_BRANCH="claude/twin-round6"
GPUS="${GPUS:-l40s:1}"
# A100 nodes with 7 of their 8 GPUs in Slurm. A job there also sees the eighth GPU, and CUDA picks it when its PCI
# bus id sorts first, so two jobs can share one GPU (matsci-opt-benchmarks found two tasks on one on cs-1-2). Only
# GPU jobs pass it. Set EXCLUDE= to use them anyway.
EXCLUDE="${EXCLUDE-cs-1-2,dw-1-5,dw-2-4}"
ORC_REPO_PATH="${ORC_REPO_PATH:-~/byu-vcl}"   # fetch: where the clone is on ORC, as the remote shell sees it

die() { echo "$*" >&2; exit 1; }

# Home paths and the username out of anything shown in a public thread.
scrub() {
    if [ -n "${USER:-}" ]; then sed -e "s#$HOME#~#g" -e "s#\b$USER\b#<user>#g"; else sed -e "s#$HOME#~#g"; fi
}

activate() {  # a conda environment; only the jobs and setup need one, so status works before setup
    if [ "${CONDA_DEFAULT_ENV:-}" != "$1" ]; then
        module load miniforge3
        eval "$(conda shell.bash hook)"
        conda activate "$1"
    fi
}

ensure_repo() {  # a partial clone: every branch's history, file contents fetched when a checkout needs them
    [ -d "$REPO/.git" ] || git clone -q --filter=blob:none https://github.com/vertical-cloud-lab/byu-vcl.git "$REPO"
}

hours_for() {  # a Slurm --time -> bench6 --hours: the limit less an hour for the GP check and the last day's save
    python3 - "$1" <<'PY'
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
}

plan_name() {  # a plan's name: its "name", else the file's stem (as ci/twin_slices.py does)
    python3 "$HERE/twin_orc.py" name "$1"
}

# ------------------------------------------------------------------------------------------------- setup
setup_smoke() {
    mkdir -p "$WORK/apps" "$WORK/logs"
    module load miniforge3
    eval "$(conda shell.bash hook)"
    if [ -d "$HOME/.conda/envs/$GPU_ENV" ]; then
        echo "environment $GPU_ENV exists; remove it to rebuild: conda env remove -n $GPU_ENV"
    else
        mamba create -y -q -n "$GPU_ENV" python=3.12
        conda activate "$GPU_ENV"
        # A CUDA 12 build by default, for drivers older than CUDA 13 wants (the L40S nodes' 580 driver takes either);
        # TORCH_INDEX picks another. numpy too: torch warns "Failed to initialize NumPy" without it.
        PIP_TIMEOUT=600 PIP_RETRIES=2 python -m pip install -q \
            --index-url "${TORCH_INDEX:-https://download.pytorch.org/whl/cu126}" torch
        PIP_TIMEOUT=600 PIP_RETRIES=2 python -m pip install -q numpy
        python -c 'import torch; print("torch", torch.__version__, "built for CUDA", torch.version.cuda)'
        conda deactivate
    fi
    # Blender's own Linux build, checked against the sha256 list Blender publishes beside it
    if [ -x "$BLENDER" ]; then
        echo "Blender $BLENDER_VERSION is already in ${WORK/#"$HOME"/\~}/apps"
    else
        local series="${BLENDER_VERSION%.*}" tarball="blender-$BLENDER_VERSION-linux-x64.tar.xz" tmp
        local url="https://download.blender.org/release/Blender$series"
        tmp="$(mktemp -d "$WORK/apps/.download.XXXXXX")"
        curl -fsSL -o "$tmp/$tarball" "$url/$tarball"
        curl -fsSL -o "$tmp/sha256" "$url/blender-$BLENDER_VERSION.sha256"
        (cd "$tmp" && grep " $tarball\$" sha256 | sha256sum -c -)
        tar -xJf "$tmp/$tarball" -C "$WORK/apps"
        rm -rf "$tmp"
    fi
    "$BLENDER" -b --factory-startup -noaudio --version 2>/dev/null | head -1 \
        || echo "Blender would not start on this login node; the GPU job tries again on a GPU node"
}

setup_twin() {  # the pinned environment of twin-slices.yml: Python 3.14.4, torch CPU, out/twin6/requirements.txt
    local branch="${1:-$TWIN_BRANCH}" req
    ensure_repo
    git -C "$REPO" fetch -q origin "$branch"
    req="$(mktemp)"
    git -C "$REPO" show FETCH_HEAD:vertical-lab/out/twin6/requirements.txt > "$req"
    module load miniforge3
    eval "$(conda shell.bash hook)"
    if [ -d "$HOME/.conda/envs/$TWIN_ENV" ]; then
        echo "environment $TWIN_ENV exists; remove it to rebuild: conda env remove -n $TWIN_ENV"
    else
        mamba create -y -q -n "$TWIN_ENV" -c conda-forge python=3.14.4
        conda activate "$TWIN_ENV"
        export PIP_TIMEOUT=600 PIP_RETRIES=2 PIP_DISABLE_PIP_VERSION_CHECK=1
        local torch_pin
        torch_pin="$(grep -E '^torch==' "$req" | sed 's/+cpu$//')"
        python -m pip install -q --index-url https://download.pytorch.org/whl/cpu "${torch_pin:-torch}"
        python -m pip install -q -r "$req"
        conda deactivate
    fi
    activate "$TWIN_ENV"
    # gpcheck6 compares these versions with the reference's, Python's included (twin-slices.yml checks 3.14.4)
    python -c 'import sys, numpy, scipy, torch, botorch, gpytorch; print("python", "%d.%d.%d" % sys.version_info[:3], "numpy", numpy.__version__, "scipy", scipy.__version__, "torch", torch.__version__, "botorch", botorch.__version__, "gpytorch", gpytorch.__version__); sys.exit(sys.version_info[:3] != (3, 14, 4))'
    rm -f "$req"
}

setup_lpbf() {  # PR 488's GPU computer, without root: lpbf-videos/unreal at REF, the engine from URL, the bundles
    local ref="$1" url="$2"
    [ "${#ref}" -eq 40 ] || die "usage: orc.sh setup lpbf FULL_COMMIT_HASH ENGINE_URL (a full hash, as box/setup.sh needs)"
    export LPBF_WORK="${LPBF_WORK:-$WORK/lpbf_work}"
    mkdir -p "$LPBF_WORK"
    curl -fsSL "https://raw.githubusercontent.com/vertical-cloud-lab/byu-vcl/$ref/lpbf-videos/unreal/box/setup.sh" \
        | bash -s -- "$ref"
    local box="$LPBF_WORK/lpbf/byu-vcl/lpbf-videos/unreal/box"
    if [ -n "$url" ]; then  # Epic's pre-signed download link: type it here yourself, never post it in a thread
        mkdir -p "$LPBF_WORK/ue"
        curl -fL --retry 3 -o "$LPBF_WORK/ue/engine.zip" "$url"
        echo "unpack it in a CPU job (72 GB, about 300,000 files; a login-node process gets an hour of CPU):"
        echo "  sbatch --time=02:00:00 --mem=8G --cpus-per-task=2 --wrap 'LPBF_WORK=$LPBF_WORK bash $box/engine.sh $LPBF_WORK/ue/engine.zip'" | scrub
    fi
    command -v ffmpeg >/dev/null || module load ffmpeg 2>/dev/null || echo "no ffmpeg: encode.sh needs one on the PATH"
    echo "bundles: bash $box/fetch.sh <the eleven URLs in lpbf-videos/README.md>" | scrub
}

# ------------------------------------------------------------------------------------------------- smoke
# No QOS by default: ORC puts the CPU array on normal (partition m8) and the GPU job on the L40S partition, m13l.
# The test QOS can't take this: it allows 1 running and 3 submitted jobs per user and refuses the rest outright
# (DenyOnLimit), so the 4-task array is refused, and m13l admits only the gpu, gstandby and standby QOSes.
smoke() {
    local stamp dir cpu gpu q="${QOS_SMOKE-}"
    stamp="$(date -u +%Y%m%dT%H%M%SZ)"
    dir="$WORK/smoke/$stamp"
    mkdir -p "$dir" "$WORK/logs"
    ln -sfn "$stamp" "$WORK/smoke/latest"
    cd "$WORK"  # sbatch writes logs/ relative to here
    cpu="$(sbatch --parsable --job-name=vcl-smoke-cpu --array=0-3 ${q:+--qos=$q} \
        --export="ALL,SMOKE_DIR=$dir" "$HERE/smoke_cpu.sbatch")"
    gpu="$(sbatch --parsable --job-name=vcl-smoke-gpu ${q:+--qos=$q} --gpus="$GPUS" ${EXCLUDE:+--exclude="$EXCLUDE"} \
        --export="ALL,SMOKE_DIR=$dir,GPU_ENV=$GPU_ENV,BLENDER=$BLENDER,ORC_HERE=$HERE" "$HERE/smoke_gpu.sbatch")"
    echo "$cpu $gpu" > "$dir/jobs.txt"
    echo "$stamp" > "$dir/stamp.txt"
    echo "smoke $stamp: CPU array job $cpu (4 tasks), GPU job $gpu ($GPUS, QOS ${q:-left to ORC})"
    echo "next: bash orc.sh status smoke; when both are done, fetch smoke from the runner"
}

# DIR -> DIR/sacct.txt: Slurm's accounting of the smoke jobs (partition, QOS, node, state, times as epoch seconds),
# from which the summary takes each job's queue wait
smoke_sacct() {
    local ids
    [ -f "$1/jobs.txt" ] || return 0
    ids="$(tr -s ' \n' ',' < "$1/jobs.txt" | sed 's/,$//')"
    SLURM_TIME_FORMAT=%s sacct -X -n -P -j "$ids" \
        --format=JobID,JobName,Partition,QOS,State,ExitCode,Submit,Start,End,Elapsed,NodeList > "$1/sacct.txt" \
        2>/dev/null || rm -f "$1/sacct.txt"
}

# ------------------------------------------------------------------------------------------------- twin
submit_twin() {  # PLAN [BRANCH]
    local plan_rel="$1" branch="${2:-$TWIN_BRANCH}" file name d commit tree want queued todo hours k
    [ -n "$plan_rel" ] || die "usage: orc.sh submit twin out/twin6/slices/<plan>.json [branch]"
    TIME="${TIME:-24:00:00}" MEM="${MEM:-16G}" CPUS="${CPUS:-4}" QOS="${QOS-normal}"
    ensure_repo
    file="$(basename "$plan_rel")"
    mkdir -p "$WORK/twin6" "$WORK/logs"
    if [ -f "$WORK/twin6/.plans/$file" ]; then
        name="$(cat "$WORK/twin6/.plans/$file")"
    else  # first submit: fix the commit, copy the plan, check the engine
        git -C "$REPO" fetch -q origin "$branch"
        commit="$(git -C "$REPO" rev-parse FETCH_HEAD)"
        local tmp; tmp="$(mktemp -d)"
        git -C "$REPO" show "$commit:vertical-lab/$plan_rel" > "$tmp/$file"
        name="$(plan_name "$tmp/$file")"
        tree="$(git -C "$REPO" rev-parse "$commit:vertical-lab/twin")"
        want="$(python3 "$HERE/twin_orc.py" tree "$tmp/$file")"
        [ "$tree" = "$want" ] || die "$branch's vertical-lab/twin is $tree, and $file was made for $want: re-cut the plan on this engine first"
        d="$WORK/twin6/$name"
        [ ! -e "$d" ] || die "${d/#"$HOME"/\~} exists for another plan file; move it first"
        mkdir -p "$d/jobs" "$d/stage" "$WORK/twin6/.plans"
        mv "$tmp/$file" "$d/$file"
        rmdir "$tmp"
        echo "$commit" > "$d/commit"
        echo "$branch" > "$d/branch"
        echo "$name" > "$WORK/twin6/.plans/$file"
        echo "$name: plan fixed at $branch ${commit:0:7} (twin tree ${tree:0:7})"
    fi
    d="$WORK/twin6/$name"
    commit="$(cat "$d/commit")"
    # One worktree a job, made here on the login node: a compute node can't fetch the files a checkout needs.
    for k in $(python3 "$HERE/twin_orc.py" jobs "$d/$file"); do
        [ -d "$d/jobs/job-$k" ] || git -C "$REPO" worktree add -q --detach "$d/jobs/job-$k" "$commit"
    done
    # the plan's jobs pending, running or requeued (awk rather than grep, which exits 1 when nothing is queued)
    queued="$(squeue --me -h -r -o "%j %K" | awk -v n="twin6-$name" '$1 == n && $2 ~ /^[0-9]+$/ {print $2}' |
        paste -sd, -)"
    todo="$(python3 "$HERE/twin_orc.py" todo "$d" --exclude "$queued")"
    if [ -z "$todo" ]; then
        echo "$name: nothing to submit (queued: ${queued:-none}); bash orc.sh status twin $plan_rel"
        return 0
    fi
    hours="${HOURS:-$(hours_for "$TIME")}"
    cd "$WORK"
    echo "$name: submitting jobs $todo (TIME=$TIME, --hours $hours, CPUS=$CPUS, MEM=$MEM, QOS=${QOS:-default}${CONSTRAINT:+, CONSTRAINT=$CONSTRAINT})"
    sbatch --job-name="twin6-$name" --array="$todo${THROTTLE:+%$THROTTLE}" --time="$TIME" --cpus-per-task="$CPUS" \
        --mem="$MEM" ${QOS:+--qos="$QOS"} ${CONSTRAINT:+--constraint="$CONSTRAINT"} \
        --export="ALL,PLAN_FILE=$d/$file,PLAN_NAME=$name,TWIN_DIR=$d,TWIN_HOURS=$hours,TWIN_ENV=$TWIN_ENV,ORC_HERE=$HERE" \
        "$HERE/twin_slices.sbatch"
}

twin_dir() {  # PLAN (relative to vertical-lab/, or the file name) -> its directory under ~/vcl_hpc/twin6
    local file; file="$(basename "$1")"
    [ -f "$WORK/twin6/.plans/$file" ] || die "no plan $file submitted from this account yet"
    echo "$WORK/twin6/$(cat "$WORK/twin6/.plans/$file")"
}

# ------------------------------------------------------------------------------------------------- lpbf
submit_lpbf() {  # the scenes, in PR 488's two lanes unless named
    export LPBF_WORK="${LPBF_WORK:-$WORK/lpbf_work}"
    [ -d "$LPBF_WORK/lpbf/byu-vcl/lpbf-videos/unreal/box" ] || die "no lpbf-videos/unreal yet: bash orc.sh setup lpbf REF URL"
    TIME="${TIME:-04:00:00}" QOS="${QOS-}"   # none: m13l admits only gpu, gstandby and standby; ORC picks gpu
    mkdir -p "$WORK/logs"
    cd "$WORK"
    sbatch --job-name=lpbf-render --time="$TIME" --gpus="$GPUS" ${QOS:+--qos="$QOS"} ${EXCLUDE:+--exclude="$EXCLUDE"} \
        --export="ALL,LPBF_WORK=$LPBF_WORK" "$HERE/lpbf_render.sbatch" "$@"
}

# ------------------------------------------------------------------------------------------------- status
status() {
    squeue --me -o "%.18i %.22j %.8T %.10M %.12l %.10q %R"
    echo "GPU types (for GPUS=<type>:1):"
    sinfo -h -o "%G" | tr ',' '\n' | grep -oE 'gpu:[a-z][a-z0-9_]*' | sort -u | sed 's/^gpu:/  /'
    echo "node features (for CONSTRAINT=<feature>, e.g. to keep a plan on one CPU family):"
    sinfo -h -o "%f" | tr ',' '\n' | sort -u | paste -sd' ' | fold -s -w 110 | sed 's/^/  /'
    echo "orcquota:"
    orcquota 2>&1 | scrub || true
    case "$WHAT" in
    smoke)
        smoke_sacct "$WORK/smoke/latest"
        python3 "$HERE/twin_orc.py" smoke-summary "$WORK/smoke/latest" | scrub
        ;;
    twin) python3 "$HERE/twin_orc.py" status "$(twin_dir "$3")" | scrub ;;
    esac
}

# ------------------------------------------------------------------------------------------------- pack, fetch
pack() {  # smoke | twin PLAN -> prints the tarball's path under the home directory
    local stamp tmp out ids
    stamp="$(date -u +%Y%m%dT%H%M%SZ)"
    mkdir -p "$WORK/fetch"
    tmp="$(mktemp -d "$WORK/fetch/.pack.XXXXXX")"
    case "$WHAT" in
    smoke)
        [ -e "$WORK/smoke/latest" ] || die "no smoke test yet"
        smoke_sacct "$WORK/smoke/latest"
        mkdir -p "$tmp/smoke/logs"
        cp -rL "$WORK/smoke/latest/." "$tmp/smoke/"
        for ids in $(cat "$WORK/smoke/latest/jobs.txt"); do
            cp "$WORK"/logs/vcl-smoke-*_"$ids"*.out "$tmp/smoke/logs/" 2>/dev/null || true
        done
        ;;
    twin)
        mkdir -p "$tmp/rows"
        cp -r "$(twin_dir "$3")/stage/." "$tmp/rows/"
        ;;
    *) die "usage: orc.sh pack smoke | twin PLAN" ;;
    esac
    python3 "$HERE/twin_orc.py" scrub "$tmp" >&2
    out="$WORK/fetch/$WHAT-$stamp.tar.gz"
    tar -czf "$out" -C "$tmp" .
    rm -rf "$tmp"
    echo "${out#"$HOME"/}"
}

# pack's answer, the tarball's path, out of what ORC's login shell prints around it. The shell prints a banner
# whose color codes run into the next line, so `tail -n1` alone gave scp "\033[0m\033[0mvcl_hpc/fetch/...".
packed_path() {
    sed 's/\x1b\[[0-9;]*[A-Za-z]//g' | { grep -oE '[A-Za-z0-9._/~-]*fetch/[A-Za-z0-9._-]+\.tar\.gz' || true; } | tail -n1
}

fetch() {  # on the runner
    local top remote tmp name plan="$3"
    ssh -O check orc 2>/dev/null || die "fetch runs on the runner, where the ORC connection is open (ssh -O check orc failed)"
    top="$(git -C "$HERE" rev-parse --show-toplevel)"
    case "$WHAT" in
    smoke) remote="$(ssh orc "bash -lc \"bash $ORC_REPO_PATH/hpc/byu_rc/orc.sh pack smoke\"" | packed_path)" ;;
    twin)
        [ -f "$top/vertical-lab/$plan" ] || die "usage: orc.sh fetch twin out/twin6/slices/<plan>.json (on the plan's branch)"
        remote="$(ssh orc "bash -lc \"bash $ORC_REPO_PATH/hpc/byu_rc/orc.sh pack twin $plan\"" | packed_path)"
        ;;
    *) die "usage: orc.sh fetch smoke | twin PLAN" ;;
    esac
    case "$remote" in vcl_hpc/fetch/*.tar.gz | */fetch/*.tar.gz) ;; *) die "pack failed on ORC" ;; esac
    tmp="$(mktemp -d)"
    scp -q "orc:$remote" "$tmp/fetch.tar.gz"
    mkdir -p "$tmp/x"
    tar -xzf "$tmp/fetch.tar.gz" -C "$tmp/x"
    local stamp; stamp="$(basename "$remote" .tar.gz)"
    stamp="${stamp#*-}"
    case "$WHAT" in
    smoke)
        local own; own="$(cat "$tmp/x/smoke/stamp.txt" 2>/dev/null || true)"   # the smoke test's own time
        [[ $own =~ ^[0-9]{8}T[0-9]{6}Z$ ]] && stamp="$own"
        mkdir -p "$top/hpc/byu_rc/results/smoke/$stamp"
        cp -r "$tmp/x/smoke/." "$top/hpc/byu_rc/results/smoke/$stamp/"
        python3 "$HERE/twin_orc.py" smoke-summary "$top/hpc/byu_rc/results/smoke/$stamp" \
            > "$top/hpc/byu_rc/results/smoke/$stamp/summary.md"
        cat "$top/hpc/byu_rc/results/smoke/$stamp/summary.md"
        echo "in hpc/byu_rc/results/smoke/$stamp: review, then commit"
        ;;
    twin)
        name="$(python3 "$HERE/twin_orc.py" name "$top/vertical-lab/$plan")"
        (cd "$top/vertical-lab" && python3 ci/twin_slices.py fold "$tmp/x/rows" "$plan" "orc-$stamp")
        python3 "$HERE/twin_orc.py" orc-status "$top/vertical-lab/out/twin6/slices/$name/status.md" "$plan"
        echo "then, in vertical-lab: git add -f out/twin6/runs/*.slice-$name-*.jsonl out/twin6/slices/$name out/twin6/events"
        ;;
    esac
    rm -rf "$tmp"
}

# ------------------------------------------------------------------------------------------------- main
case "$ACTION" in
setup)
    case "$WHAT" in
    smoke | "") setup_smoke ;;
    twin) setup_twin "${3:-}" ;;
    lpbf) setup_lpbf "${3:-}" "${4:-}" ;;
    *) die "usage: bash orc.sh setup smoke|twin [BRANCH]|lpbf REF URL" ;;
    esac
    ;;
smoke) smoke ;;
submit)
    case "$WHAT" in
    twin) submit_twin "${3:-}" "${4:-}" ;;
    lpbf) shift 2; submit_lpbf "$@" ;;
    *) die "usage: bash orc.sh submit twin PLAN [BRANCH] | submit lpbf [SCENE ...]" ;;
    esac
    ;;
status) status "$@" ;;
pack) pack "$@" ;;
fetch) fetch "$@" ;;
*)
    echo "usage: bash orc.sh {setup|smoke|submit|status|pack|fetch} ...; see the top of this file" >&2
    exit 2
    ;;
esac

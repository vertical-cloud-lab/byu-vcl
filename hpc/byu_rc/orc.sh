#!/bin/bash
# byu-vcl on BYU's supercomputer (ORC): the login-node entry point. A claude-orc session calls it over SSH,
#   ssh orc 'bash -lc "bash ~/byu-vcl/hpc/byu_rc/orc.sh status"'
# and it also works by hand or from a login-node crontab. Shaped after matsci-opt-benchmarks'
# scripts/crabnet_hyperparameter/byu_rc/orc.sh (its claude/byu-rc-rerun branch). See README.md next to it.
#
#   bash orc.sh setup smoke|twin [BRANCH]                environments and downloads, on a login node (compute
#                                                        nodes have no internet)
#   bash orc.sh setup twin-sif                           the Apptainer image twin tasks run in when TWIN_SIF is set:
#                                                        ubuntu:26.04 with the GitHub runners' own glibc and git
#   bash orc.sh setup lpbf REF [CURL_CONFIG]             PR 488's lpbf-videos/unreal at REF and its eleven bundles;
#                                                        with CURL_CONFIG (a mode-600 curl config holding Epic's
#                                                        link, never the link itself), the engine download and the
#                                                        CPU job that unpacks it
#   bash orc.sh handoff key | open BLOCK                 the engine link's encrypted handoff: a one-time key pair
#                                                        (prints the certificate to post), then the posted CMS block
#                                                        (a file, or - for stdin) decrypted to ~/vcl_hpc/handoff/ue.curl
#   bash orc.sh unpack lpbf [ZIP]                        the CPU job that unzips the engine (setup lpbf submits it)
#   bash orc.sh keep lpbf                                a CPU job copying engine.zip and the unpacked engine to the
#                                                        group directory (UE_KEEP), checked with sha256sum and a
#                                                        file count; setup lpbf and the render use that copy when
#                                                        ~/vcl_hpc/lpbf_work has no engine, before asking for a link
#   bash orc.sh smoke                                    a CPU job array of 4 tasks and one GPU job (nvidia-smi,
#                                                        a PyTorch CUDA check, a headless Blender render)
#   bash orc.sh submit twin PLAN [BRANCH]                a round 6 plan's jobs with runs left, as one job array
#                                                        (PLAN relative to vertical-lab/, e.g.
#                                                        out/twin6/slices/tier1b.json; BRANCH claude/twin-round6)
#   bash orc.sh submit lpbf [SCENE ...]                  one GPU job rendering the LPBF videos in Unreal: with no
#                                                        scenes, both lanes less the scenes already in out/
#   bash orc.sh status [smoke | twin PLAN | lpbf]        queue, GPU types, node features, quota; then the smoke
#                                                        results, what each of a plan's jobs has left, or where the
#                                                        engine and the renders stand
#   bash orc.sh pack smoke | twin PLAN | lpbf [SCENE ...]   what fetch brings back, as one tarball, home paths
#                                                        and the username scrubbed (fetch calls it)
#   bash orc.sh fetch smoke | twin PLAN | lpbf [SCENE ...]  ON THE RUNNER, in this repo's checkout: pack over the
#                                                        open connection, copy, unpack; for the twin, fold the rows
#                                                        in with vertical-lab/ci/twin_slices.py fold; for lpbf, this
#                                                        run's jobs and timings, and per scene a contact sheet and
#                                                        the video's size and sha256 (no video)
#
# submit is safe to repeat and is how preempted tasks get rerun: a task that was cancelled rather than requeued,
# hit its time limit or failed still has runs to do and is no longer queued, so it goes back in. Settings come
# from the environment: QOS, TIME, MEM, CPUS, GPUS, CONSTRAINT, EXCLUDE, THROTTLE, HOURS, plus REPO (default
# ~/byu-vcl), VCL_HPC_DIR (default ~/vcl_hpc), GPU_ENV, TWIN_ENV, TWIN_SIF, APPTAINER_MODULE, BLENDER_VERSION,
# VCL_GROUP and UE_KEEP. README.md lists them.

set -eo pipefail

ACTION="${1:-}"
WHAT="${2:-}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export REPO="${REPO:-$HOME/byu-vcl}"
export WORK="${VCL_HPC_DIR:-$HOME/vcl_hpc}"
export GPU_ENV="${GPU_ENV:-vcl-gpu}"
export TWIN_ENV="${TWIN_ENV:-twin6}"
export APPTAINER_MODULE="${APPTAINER_MODULE:-apptainer/1.4.5-hehrqcp}"
# setup twin-sif: the image's base, by digest (Docker Hub's ubuntu:26.04 for amd64 on 2026-12-11), and two packages
# of the GitHub runners' Ubuntu 26.04, their amd64v3 builds, from Launchpad, checked against the sha256 in Ubuntu's
# index: libc6 (glibc 2.43 built for x86-64-v3, whose libm the GP check's references were made with) and git
# (bench6 records the commit and twin tree in every row, and check-tree compares the tree)
TWIN_SIF_BASE="docker://ubuntu@sha256:59ece4bf6b7ecc5850550e13c2703fd252715fa4b0108bddb402651f68274c4c"
TWIN_SIF_DEBS="libc6_2.43-2ubuntu2.7_amd64v3.deb b6b335d6b9aedb0df54b717ce05fafda6908d4d4b8beeebd11a586a05eb58972
               git_2.53.0-1ubuntu1.1_amd64v3.deb 979dbbc796e153b3f679691209b637139ccebaf68c4fe416f68651f97f3f6d33"
BLENDER_VERSION="${BLENDER_VERSION:-5.2.5}"
export BLENDER="${BLENDER:-$WORK/apps/blender-$BLENDER_VERSION-linux-x64/blender}"
TWIN_BRANCH="claude/twin-round6"
GPUS="${GPUS:-l40s:1}"
# A100 nodes with 7 of their 8 GPUs in Slurm. A job there also sees the eighth GPU, and CUDA picks it when its PCI
# bus id sorts first, so two jobs can share one GPU (matsci-opt-benchmarks found two tasks on one on cs-1-2). Only
# GPU jobs pass it. Set EXCLUDE= to use them anyway.
EXCLUDE="${EXCLUDE-cs-1-2,dw-1-5,dw-2-4}"
ORC_REPO_PATH="${ORC_REPO_PATH:-~/byu-vcl}"   # fetch: where the clone is on ORC, as the remote shell sees it
# PR 488's eleven cooked scenes, public on Hugging Face (the URLs in lpbf-videos/README.md)
LPBF_BUNDLES_URL="${LPBF_BUNDLES_URL:-https://huggingface.co/datasets/byu-vcl/lpbf-videos-stage2/resolve/main/unreal}"
export FFMPEG_MODULE="${FFMPEG_MODULE:-ffmpeg/7.0.1-3nxkwho}"   # the one of ORC's two ffmpeg builds with libx264
# The engine's lasting copy (keep lpbf): in the lab's group directory, which ORC links at ~/groups/<group>
VCL_GROUP="${VCL_GROUP:-grp_vertical_cloud_lab}"
export UE_KEEP="${UE_KEEP:-$HOME/groups/$VCL_GROUP/unreal/5.8.4}"
LPBF_SCENES="${LPBF_SCENES:-video1_intro video1_kit video1_chamber video1_parts video1_module video1_process video1_tray
             video2_install video3_robots video4a_powder video4b_print}"

die() { echo "$*" >&2; exit 1; }

# Home paths, the username and the numeric user id out of anything shown in a public thread.
scrub() {
    local uid; uid="$(id -u)"
    if [ -n "${USER:-}" ]; then
        sed -e "s#$HOME#~#g" -e "s#\b$USER\b#<user>#g" -e "s#\b$uid\b#<uid>#g"
    else
        sed -e "s#$HOME#~#g" -e "s#\b$uid\b#<uid>#g"
    fi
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

setup_twin_sif() {  # the image of twin_slices.sbatch's TWIN_SIF; README.md, section 2, "The image"
    local out="${TWIN_SIF:-$WORK/apps/twin6-ubuntu26.04-amd64v3.sif}" tmp f sum
    if [ -f "$out" ]; then
        echo "image ${out/#"$HOME"/\~} exists; remove it to rebuild"
    else
        mkdir -p "$WORK/apps"
        module load "$APPTAINER_MODULE"
        tmp="$(mktemp -d "$WORK/apps/.sif.XXXXXX")"
        while read -r f sum; do
            curl -fsSL -o "$tmp/$f" "https://launchpad.net/ubuntu/+archive/primary/+files/$f"
            echo "$sum  $tmp/$f" | sha256sum -c --quiet - || die "$f: sha256 differs from Ubuntu's index"
        done <<< "$TWIN_SIF_DEBS"
        apptainer -q pull "$tmp/base.sif" "$TWIN_SIF_BASE"
        apptainer -q build --sandbox "$tmp/root" "$tmp/base.sif"
        # unpacked by the base image's own dpkg-deb, over the sandbox (not from inside it: libc6 replaces its libc)
        for f in "$tmp"/*.deb; do apptainer exec "$tmp/base.sif" dpkg-deb -x "$f" "$tmp/root"; done
        apptainer -q build "$tmp/out.sif" "$tmp/root"
        mv "$tmp/out.sif" "$out"
        rm -rf "$tmp"
    fi
    module load "$APPTAINER_MODULE"
    apptainer exec "$out" bash -c 'ldd --version | head -n 1; git --version' | sed 's/^/image: /'
    echo "sha256 $(sha256sum "$out" | cut -c1-64)  ${out/#"$HOME"/\~}"
    echo "use it: TWIN_SIF=${out/#"$HOME"/\~} bash orc.sh submit twin <plan> (the plan keeps it for later submits)"
}

# Every lpbf step sets LPBF_WORK first: without it, PR 488's box/common.sh falls back to $HOME and puts its
# lpbf/ and ue/ folders there (on 2026-12-06 the bundles landed in ~/lpbf/bundles, where the render can't see them).
lpbf_env() {
    export LPBF_WORK="${LPBF_WORK:-$WORK/lpbf_work}"
    BOX="$LPBF_WORK/lpbf/byu-vcl/lpbf-videos/unreal/box"
    ZIP="$LPBF_WORK/ue/engine.zip"
    UE_EDITOR="$LPBF_WORK/ue/UnrealEngine/Engine/Binaries/Linux/UnrealEditor-Cmd"
    KEPT_EDITOR="$UE_KEEP/UnrealEngine/Engine/Binaries/Linux/UnrealEditor-Cmd"
}

kept() {  # PATH -> the same, with the group directory and home as the thread may see them
    local g; g="$(dirname "$(dirname "$UE_KEEP")")"
    echo "$1" | sed -e "s#$(readlink -f "$g" 2>/dev/null || echo "$g")#<group dir>#g" -e "s#$g#<group dir>#g" -e "s#$HOME#~#g"
}

lpbf_job() {  # KIND JOBID: remembered for status and pack
    mkdir -p "$LPBF_WORK"
    echo "$2 $1 $(date -u +%Y%m%dT%H%M%SZ)" >> "$LPBF_WORK/jobs.txt"
}

setup_lpbf() {  # PR 488's GPU computer, without root: lpbf-videos/unreal at REF, the bundles, the engine from CONF
    local ref="$1" conf="$2" s urls=()
    [ "${#ref}" -eq 40 ] || die "usage: orc.sh setup lpbf FULL_COMMIT_HASH [CURL_CONFIG] (a full hash, as box/setup.sh needs)"
    case "$conf" in *://*) die "pass Epic's link in a curl config file (one line: url = \"...\", mode 600), never as an argument, where the process list and the shell's history would keep it" ;; esac
    lpbf_env
    mkdir -p "$LPBF_WORK" "$WORK/logs"
    curl -fsSL "https://raw.githubusercontent.com/vertical-cloud-lab/byu-vcl/$ref/lpbf-videos/unreal/box/setup.sh" \
        | bash -s -- "$ref" | scrub
    for s in $LPBF_SCENES; do urls+=("$LPBF_BUNDLES_URL/$s.tar.zst"); done
    bash "$BOX/fetch.sh" "${urls[@]}" | scrub          # about 1.1 GB; a bundle already there is kept
    # the unversioned "module load ffmpeg" is 7.0.1-pzg5pll, which has no libx264; the render job loads this one too
    # grep -c, not -q: -q stops reading at the first match, ffmpeg dies of SIGPIPE, and pipefail calls that a failure
    if module load "$FFMPEG_MODULE" 2>/dev/null && ffmpeg -hide_banner -encoders 2>/dev/null | grep -c libx264 > /dev/null; then
        echo "ffmpeg: $FFMPEG_MODULE, with libx264"
    else
        echo "no ffmpeg with libx264 in $FFMPEG_MODULE: encode.sh will fail; set FFMPEG_MODULE"
    fi
    # the engine: one already unpacked here, else the kept copy (used in place), else the kept zip (unpacked here),
    # and only then Epic's link
    if [ -x "$UE_EDITOR" ] || [ -x "$KEPT_EDITOR" ] || [ -s "$UE_KEEP/engine.zip" ]; then
        if [ -x "$UE_EDITOR" ]; then
            echo "engine: already unpacked in ${LPBF_WORK/#"$HOME"/\~}/ue/UnrealEngine"
        elif [ -x "$KEPT_EDITOR" ]; then
            echo "engine: the kept copy, $(kept "$UE_KEEP")/UnrealEngine; the render uses it in place (no link needed)"
        else
            echo "engine: unpacking the kept $(kept "$UE_KEEP")/engine.zip (no link needed)"
            unpack_lpbf "$UE_KEEP/engine.zip"
        fi
        if [ -n "$conf" ]; then
            rm -f "$conf"
            case "$conf" in "$WORK/handoff/"*) rm -f "$WORK/handoff/key.pem" "$WORK/handoff/block.pem" ;; esac
            echo "the link wasn't needed: its curl config is deleted"
        fi
    elif [ -n "$conf" ]; then
        download_lpbf "$conf"
        unpack_lpbf
    else
        echo "no engine yet, here or kept in $(kept "$UE_KEEP"): hand the link over (README, section 3) and run setup lpbf $ref ~/vcl_hpc/handoff/ue.curl"
    fi
}

# CONF holds Epic's pre-signed link as a curl config (url = "..."), so the link never reaches a command line, the
# process list or a log. It is deleted as soon as the download has started (with the handoff's key and block, when
# it came from there); if the download never starts, the key stays, so the same block can be opened again.
download_lpbf() {
    local conf="$1" pid rc=0
    [ -f "$conf" ] || die "no curl config $conf"
    case "$(stat -c %a "$conf")" in 600 | 400) ;; *) die "$conf can be read by others: chmod 600 it first" ;; esac
    lpbf_env
    mkdir -p "$LPBF_WORK/ue"
    if [ -s "$ZIP" ] && unzip -Z1 "$ZIP" > /dev/null 2>&1; then
        echo "engine.zip is already here and whole ($(du -h "$ZIP" | cut -f1)); delete it to download again"
        rm -f "$conf"
        return 0
    fi
    rm -f "$ZIP"
    echo "engine download from $(date -u +%H:%M:%S) UTC, to ${ZIP/#"$HOME"/\~}"
    # -C - so curl's own retries carry on where they broke off
    curl -fL -sS --retry 5 --retry-delay 10 --retry-all-errors -C - -K "$conf" -o "$ZIP" &
    pid=$!
    for _ in $(seq 1 60); do
        sleep 2
        [ -s "$ZIP" ] && break
        kill -0 "$pid" 2>/dev/null || break
    done
    if [ -s "$ZIP" ]; then
        rm -f "$conf"
        case "$conf" in "$WORK/handoff/"*) rm -f "$WORK/handoff/key.pem" "$WORK/handoff/block.pem" ;; esac
        echo "download started; the curl config is deleted$(case "$conf" in "$WORK/handoff/"*) echo ", and the handoff's key and block" ;; esac)"
    fi
    wait "$pid" || rc=$?
    if [ "$rc" -ne 0 ] || [ ! -s "$ZIP" ]; then
        rm -f "$conf"
        case "$conf" in "$WORK/handoff/"*) rm -f "$WORK/handoff/block.pem" ;; esac
        die "the engine download failed (curl exit $rc); a link lasts under an hour, so a new one may be needed"
    fi
    echo "engine download done at $(date -u +%H:%M:%S) UTC: $(du -h "$ZIP" | cut -f1), $(unzip -Z1 "$ZIP" | wc -l) files listed"
}

# Unzipping is a CPU job (72 GB, about 300,000 files, 16 minutes on one thread on 12-01; a login-node process may
# use an hour of CPU). The unzip runs in the job itself: box/engine.sh ZIP detaches it, and Slurm ends a job's
# processes when its script ends, which would have killed the unzip the moment the job began.
unpack_lpbf() {  # [ZIP]: by default ~/vcl_hpc/lpbf_work/ue/engine.zip
    lpbf_env
    ZIP="${1:-$ZIP}"
    [ -s "$ZIP" ] || die "no $(kept "$ZIP"): setup lpbf REF CURL_CONFIG first"
    [ -d "$BOX" ] || die "no lpbf-videos/unreal yet: setup lpbf REF first"
    mkdir -p "$WORK/logs"
    cd "$WORK"
    local job
    job="$(sbatch --parsable --job-name=lpbf-unpack --time="${TIME:-02:00:00}" --mem=8G --cpus-per-task=2 \
        --output=logs/%x_%j.out --export="ALL,LPBF_WORK=$LPBF_WORK" --wrap "set -e
mkdir -p '$LPBF_WORK/ue/UnrealEngine' && cd '$LPBF_WORK/ue/UnrealEngine'
echo \"unzip from \$(date -u +%T) UTC on \$(hostname -s)\"
unzip -q -o '$ZIP'
echo \"unzip done at \$(date -u +%T) UTC: \$(du -sh . | cut -f1)\"
bash '$BOX/engine.sh'")"
    lpbf_job unpack "$job"
    echo "unpack job $job (logs/lpbf-unpack_$job.out); then: bash orc.sh submit lpbf [SCENE ...]"
}

# The lasting copy: engine.zip and the unpacked engine copied to UE_KEEP in a CPU job (keep_engine.sbatch), checked
# with sha256sum (the zip) and a file count and listing (the engine), and made group-readable.
keep_lpbf() {
    local job g
    lpbf_env
    g="$(dirname "$(dirname "$UE_KEEP")")"
    [ -s "$ZIP" ] || die "no ${ZIP/#"$HOME"/\~} to keep"
    [ -x "$UE_EDITOR" ] || die "no unpacked engine in ${LPBF_WORK/#"$HOME"/\~}/ue to keep"
    [ -d "$g" ] && [ -w "$g" ] || die "no group directory to write to at $(kept "$g") (ls ~/groups; set VCL_GROUP or UE_KEEP)"
    mkdir -p "$WORK/logs"
    cd "$WORK"
    job="$(sbatch --parsable ${QOS:+--qos="$QOS"} \
        --export="ALL,KEEP_SRC=$LPBF_WORK/ue,KEEP_DEST=$UE_KEEP,KEEP_GROUP_DIR=$g" "$HERE/keep_engine.sbatch")"
    lpbf_job keep "$job"
    echo "keep job $job: engine.zip and UnrealEngine/ to $(kept "$UE_KEEP") (logs/lpbf-keep_$job.out)"
}

# The engine link's handoff, for a session that must never see the link: the session posts the certificate, the
# person posts the link encrypted to it (openssl cms -encrypt) in the thread, and only ORC can open it. ORC's login
# nodes run in FIPS mode, whose OpenSSL refuses RSA PKCS#1 v1.5 key transport, the default of openssl cms -encrypt
# everywhere else ("rsa_decrypt: illegal or unsupported padding mode", or just "bad decrypt"): encrypt with OAEP.
handoff() {
    local h="$WORK/handoff"
    case "${1:-}" in
    key)
        mkdir -p "$h" && chmod 700 "$h"
        rm -f "$h/key.pem" "$h/cert.pem" "$h/ue.curl" "$h/block.pem"
        (umask 077 && openssl req -x509 -newkey rsa:3072 -nodes -days 1 -subj /CN=ue-link \
            -keyout "$h/key.pem" -out "$h/cert.pem" 2> /dev/null)
        openssl x509 -in "$h/cert.pem" -noout -fingerprint -sha256 -enddate
        cat "$h/cert.pem"
        echo "encrypt to it with OAEP (FIPS refuses the default padding):"
        echo "  openssl cms -encrypt -aes256 -in ue.curl -outform PEM -out ue.cms -recip cert.pem -keyopt rsa_padding_mode:oaep -keyopt rsa_oaep_md:sha256"
        ;;
    open)
        local block="${2:?usage: orc.sh handoff open BLOCK_FILE (or - for stdin)}"
        [ -f "$h/key.pem" ] || die "no handoff key: orc.sh handoff key first"
        # the block lives in handoff/ from here on, and goes with the key once the download has started
        if [ "$block" = - ]; then
            (umask 077 && cat > "$h/block.pem")
        elif [ "$block" != "$h/block.pem" ]; then
            (umask 077 && cp "$block" "$h/block.pem") && rm -f "$block"
        fi
        (umask 077 && openssl cms -decrypt -inform PEM -inkey "$h/key.pem" -recip "$h/cert.pem" -in "$h/block.pem" \
            -out "$h/ue.curl" 2> /dev/null) ||
            { rm -f "$h/ue.curl"; die "the block would not decrypt with this key (encrypted with OAEP? FIPS refuses PKCS#1 v1.5)"; }
        chmod 600 "$h/ue.curl"
        sed -i 's/\r$//' "$h/ue.curl"   # CMS's text mode turns LF into CRLF
        if [ "$(grep -cE '^[[:space:]]*url[[:space:]]*=[[:space:]]*"https://[^"]+"[[:space:]]*$' "$h/ue.curl")" = 1 ] &&
            [ "$(grep -cv '^[[:space:]]*$' "$h/ue.curl")" = 1 ]; then
            echo "opened: ${h/#"$HOME"/\~}/ue.curl holds one https link (not shown); next: setup lpbf REF ${h/#"$HOME"/\~}/ue.curl"
        else
            rm -f "$h/ue.curl"
            die "the block opened, but it is not a one-line curl config (url = \"https://...\"); nothing kept"
        fi
        ;;
    *) die "usage: orc.sh handoff key | open BLOCK_FILE" ;;
    esac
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
    # The image (TWIN_SIF), like the commit, stays with the plan: set at any submit, it is kept for the later ones
    local sif="${TWIN_SIF:-}"
    if [ -n "$sif" ]; then
        [ -f "$sif" ] || die "no image $sif: bash orc.sh setup twin-sif"
        echo "$sif" > "$d/sif"
    elif [ -f "$d/sif" ]; then
        sif="$(cat "$d/sif")"
    fi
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
    echo "$name: submitting jobs $todo (TIME=$TIME, --hours $hours, CPUS=$CPUS, MEM=$MEM, QOS=${QOS:-default}${CONSTRAINT:+, CONSTRAINT=$CONSTRAINT}${sif:+, image $(basename "$sif")})"
    # EXCLUDE too: e.g. a node whose /tmp is broken (m12-2-25 on 2026-12-11); its default, the A100 nodes, is harmless here
    sbatch --job-name="twin6-$name" --array="$todo${THROTTLE:+%$THROTTLE}" --time="$TIME" --cpus-per-task="$CPUS" \
        --mem="$MEM" ${QOS:+--qos="$QOS"} ${CONSTRAINT:+--constraint="$CONSTRAINT"} ${EXCLUDE:+--exclude="$EXCLUDE"} \
        --export="ALL,PLAN_FILE=$d/$file,PLAN_NAME=$name,TWIN_DIR=$d,TWIN_HOURS=$hours,TWIN_ENV=$TWIN_ENV,TWIN_SIF=$sif,ORC_HERE=$HERE" \
        "$HERE/twin_slices.sbatch"
}

twin_dir() {  # PLAN (relative to vertical-lab/, or the file name) -> its directory under ~/vcl_hpc/twin6
    local file; file="$(basename "$1")"
    [ -f "$WORK/twin6/.plans/$file" ] || die "no plan $file submitted from this account yet"
    echo "$WORK/twin6/$(cat "$WORK/twin6/.plans/$file")"
}

# ------------------------------------------------------------------------------------------------- lpbf
submit_lpbf() {  # the scenes, in PR 488's two lanes unless named
    local job dep="" last
    lpbf_env
    [ -d "$BOX" ] || die "no lpbf-videos/unreal yet: bash orc.sh setup lpbf REF"
    # an unpack still queued or running: start after it
    last="$(awk '$2 == "unpack" {j = $1} END {print j}' "$LPBF_WORK/jobs.txt" 2> /dev/null)"
    if [ -n "$last" ] && squeue -h -j "$last" 2> /dev/null | grep -q .; then dep="afterok:$last"; fi
    [ -n "$dep" ] || [ -x "$UE_EDITOR" ] || [ -x "$KEPT_EDITOR" ] ||
        die "no engine in ${LPBF_WORK/#"$HOME"/\~}/ue/UnrealEngine or kept in $(kept "$UE_KEEP") yet: README, section 3"
    TIME="${TIME:-04:00:00}" QOS="${QOS-}"   # none: m13l admits only gpu, gstandby and standby; ORC picks gpu
    mkdir -p "$WORK/logs"
    cd "$WORK"
    job="$(sbatch --parsable --job-name=lpbf-render --time="$TIME" --gpus="$GPUS" ${QOS:+--qos="$QOS"} \
        ${EXCLUDE:+--exclude="$EXCLUDE"} ${CONSTRAINT:+--constraint="$CONSTRAINT"} ${CPUS:+--cpus-per-task="$CPUS"} \
        ${MEM:+--mem="$MEM"} ${dep:+--dependency="$dep"} --export="ALL,LPBF_WORK=$LPBF_WORK" \
        "$HERE/lpbf_render.sbatch" "$@")"
    lpbf_job render "$job"
    echo "render job $job: ${*:-both lanes}; $GPUS, TIME=$TIME${CONSTRAINT:+, CONSTRAINT=$CONSTRAINT}${dep:+, after unpack job $last}"
    echo "log: ~/vcl_hpc/logs/lpbf-render_$job.out; bash orc.sh status lpbf"
}

status_lpbf() {
    lpbf_env
    local ids
    if [ -s "$LPBF_WORK/jobs.txt" ]; then
        ids="$(awk '{print $1}' "$LPBF_WORK/jobs.txt" | paste -sd, -)"
        echo "lpbf jobs:"
        sacct -X -j "$ids" --format=JobID,JobName%12,Partition,QOS,State,Elapsed,NodeList%12 2> /dev/null | sed 's/^/  /'
    fi
    if [ -e "$ZIP" ]; then
        echo "engine.zip: $(du -h "$ZIP" | cut -f1)$(pgrep -u "$(id -u)" -f "curl .*-o $ZIP" > /dev/null && echo ', downloading')"
    fi
    # no du over the engine or the work folder: its 300,000 files take minutes to walk on NFS (2026-12-09: over 90 s for
    # the engine alone, and status lpbf did it twice). The orcquota above has the home's total.
    if [ -x "$UE_EDITOR" ]; then echo "engine: unpacked in ${LPBF_WORK/#"$HOME"/\~}/ue/UnrealEngine"; fi
    if [ -s "$UE_KEEP/MANIFEST.txt" ]; then
        echo "kept copy, $(kept "$UE_KEEP"):"
        kept "$(cat "$UE_KEEP/MANIFEST.txt")" | sed 's/^/  /'
    elif [ -d "$UE_KEEP" ]; then
        echo "kept copy, $(kept "$UE_KEEP"): being made, or not checked yet (no MANIFEST.txt)"
    fi
    if [ -d "$BOX" ]; then
        # box/status.sh checks each step's pid with kill -0, which only answers on the node the render runs on: from the
        # login node every running step read "gone without an exit code" (2026-12-09), and the GPU line was empty
        local run
        run="$(squeue --me -h -t R -n lpbf-render -o %i 2> /dev/null | head -n 1)"
        # || true: under set -e and pipefail, a job that ends between squeue and srun would end status here
        if [ -n "$run" ]; then
            srun --jobid="$run" --overlap bash "$BOX/status.sh" 4 2>&1 | scrub || true
        else
            bash "$BOX/status.sh" 4 2>&1 | scrub || true
        fi
    fi
    echo "videos: $(ls "$LPBF_WORK"/lpbf/out/*.mp4 2> /dev/null | wc -l), $(du -ch "$LPBF_WORK"/lpbf/out/*.mp4 2> /dev/null |
        tail -n 1 | cut -f1) in ${LPBF_WORK/#"$HOME"/\~}/lpbf/out (orcquota above has the home's total)"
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
    lpbf) status_lpbf ;;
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
    lpbf) pack_lpbf "$tmp/lpbf" "$stamp" "${@:3}" ;;
    *) die "usage: orc.sh pack smoke | twin PLAN | lpbf [SCENE ...]" ;;
    esac
    python3 "$HERE/twin_orc.py" scrub "$tmp" >&2
    out="$WORK/fetch/$WHAT-$stamp.tar.gz"
    tar -czf "$out" -C "$tmp" .
    rm -rf "$tmp" 2> /dev/null || true   # NFS can refuse at first ("Directory not empty"); it is only clean-up
    echo "${out#"$HOME"/}"
}

# DIR STAMP [SCENE ...]: a render brought back without its videos. This run's jobs, which are those submitted since
# LPBF_SINCE (YYYYMMDD; by default the UTC day of the newest job in jobs.txt): their accounting and logs, chain.sh's
# timing rows and log since then, and the kept engine's MANIFEST.txt. Then for each scene (by default each one
# timing.tsv has a row for since then): a contact sheet of 6 evenly spaced frames (contact.jpg, 640x360 each), when
# the first and last frame were written, the video's size, sha256 and stream (it stays on ORC), the build's result,
# and the head, notes and tail of each Unreal log (the whole logs run to megabytes). FRAMES=1 adds the 6 frames as
# full-size PNGs (about 2.5 MB each, so not by default).
pack_lpbf() {
    local d="$1" stamp="$2" since since_epoch ids id last
    shift 2
    lpbf_env
    LPBF_ROOT="$LPBF_WORK/lpbf"
    [ -d "$LPBF_ROOT" ] || die "no ${LPBF_ROOT/#"$HOME"/\~}: setup lpbf first"
    mkdir -p "$d/logs"
    since="${LPBF_SINCE:-$(awk 'END {print substr($3, 1, 8)}' "$LPBF_WORK/jobs.txt" 2> /dev/null)}"
    [[ $since =~ ^[0-9]{8}$ ]] || since=19700101
    since_epoch="$(date -u -d "${since:0:4}-${since:4:2}-${since:6:2}" +%s)"
    if [ -s "$LPBF_WORK/jobs.txt" ]; then
        awk -v s="$since" 'substr($3, 1, 8) >= s' "$LPBF_WORK/jobs.txt" > "$d/jobs.txt"
        # the results' folder is named for this run's newest render submission, so fetching again refreshes it
        last="$(awk '$2 == "render" {s = $3} END {print s}' "$d/jobs.txt")"
        [[ $last =~ ^[0-9]{8}T[0-9]{6}Z$ ]] && stamp="$last"
        ids="$(awk '{print $1}' "$d/jobs.txt" | paste -sd, -)"
        if [ -n "$ids" ]; then
            # Eligible too: a render submitted behind the unpack waits for it, which isn't time in the queue
            SLURM_TIME_FORMAT=%s sacct -X -n -P -j "$ids" \
                --format=JobID,JobName,Partition,QOS,State,ExitCode,Submit,Start,End,Elapsed,NodeList,Eligible \
                > "$d/sacct.txt" 2> /dev/null || rm -f "$d/sacct.txt"
            for id in $(awk '{print $1}' "$d/jobs.txt"); do
                cp "$WORK"/logs/lpbf-*_"$id".out "$d/logs/" 2> /dev/null || true
            done
        fi
    fi
    echo "$stamp" > "$d/stamp.txt"
    echo "$since" > "$d/since.txt"
    awk -F'\t' -v e="$since_epoch" '$3 >= e' "$LPBF_ROOT/out/timing.tsv" > "$d/timing.tsv" 2> /dev/null || true
    cp "$LPBF_ROOT/out/status.txt" "$d/" 2> /dev/null || true
    tail -n 600 "$LPBF_ROOT/logs/chain.log" > "$d/logs/chain.log" 2> /dev/null || true
    if [ -s "$UE_KEEP/MANIFEST.txt" ]; then kept "$(cat "$UE_KEEP/MANIFEST.txt")" > "$d/engine_kept.txt"; fi
    if [ "$#" -eq 0 ]; then   # every scene with a timing row since then, in the order they started
        # shellcheck disable=SC2046  # scene names have no spaces
        set -- $(awk -F'\t' '!seen[$2]++ {print $2}' "$d/timing.tsv")
    fi
    [ "$#" -gt 0 ] || die "no scene has run since $since (LPBF_SINCE=YYYYMMDD, or name the scenes)"
    module load "$FFMPEG_MODULE" 2> /dev/null || true
    for id in "$@"; do pack_scene "$d/$id" "$id"; done
    printf '%s\n' "$@" > "$d/scenes.txt"
}

# DIR SCENE: one scene's part of pack lpbf
pack_scene() {
    local o="$1" s="$2" f id n i lay filt inputs=() pk=()
    mkdir -p "$o/logs"
    cp "$LPBF_ROOT/bundles/$s/build_result.json" "$o/" 2> /dev/null || true
    cp "$LPBF_ROOT/bundles/$s/scene.json" "$o/.scene.json" 2> /dev/null || true
    if [ -s "$o/.scene.json" ]; then   # the record's frame count and rate, not its meshes and keys
        python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); json.dump({k: d.get(k) for k in ("name", "fps", "size", "n_frames", "meshes", "triangles", "materials") if not isinstance(d.get(k), (list, dict))}, open(sys.argv[2], "w"))' \
            "$o/.scene.json" "$o/record.json" 2> /dev/null || true
        rm -f "$o/.scene.json"
    fi
    if [ -f "$LPBF_ROOT/logs/build_$s.log" ]; then cp "$LPBF_ROOT/logs/build_$s.log" "$o/logs/"; fi
    for f in "$LPBF_ROOT/logs/ue_build_$s.log" "$LPBF_ROOT/logs/ue_render_$s.log"; do
        [ -f "$f" ] || continue
        id="$(basename "$f" .log)"
        head -n 400 "$f" | cut -c1-400 > "$o/logs/$id.head.txt"
        grep -anE "Error|Fatal|Warning: .*(RHI|Vulkan|GPU|Lumen|Ray)|LogVulkanRHI|LogRHI|RayTracing|LogMovieRenderPipeline: (Display|Warning|Error)" "$f" \
            | grep -v "LogMovieRenderPipeline: Display: .*Frame:" | tail -n 300 | cut -c1-400 > "$o/logs/$id.notes.txt" || true
        tail -n 300 "$f" | cut -c1-400 > "$o/logs/$id.tail.txt"
        echo "$(wc -l < "$f") lines, $(du -h "$f" | cut -f1)" > "$o/logs/$id.size.txt"
    done
    # 6 evenly spaced frames, and when the first and last were written: the render's own pace, without the editor's
    # start-up
    mapfile -t pk < <(python3 - "$LPBF_ROOT/frames/$s" "$o" << 'PY'
import json, os, re, sys
src, dst = sys.argv[1:3]
fr = {}
for r, _, fs in os.walk(src):
    for f in fs:
        m = re.search(r"(\d+)\.png$", f)
        if m:
            fr[int(m.group(1))] = os.path.join(r, f)
ks = sorted(fr)
if ks:
    pick = sorted({ks[round(i * (len(ks) - 1) / 5)] for i in range(6)})
    t = sorted(os.path.getmtime(p) for p in fr.values())
    json.dump({"count": len(t), "first": round(t[0], 1), "last": round(t[-1], 1), "picked": pick},
              open(os.path.join(dst, "frames.json"), "w"))
    for k in pick:
        print(fr[k])
PY
    )
    n="${#pk[@]}"
    if [ "$n" -gt 0 ]; then
        # a 3-wide grid of 640x360 tiles with a 4 px gap, as the 2026-12-06 contact sheet (1936x732 for 6)
        lay=""
        filt=""
        for i in "${!pk[@]}"; do
            inputs+=(-i "${pk[$i]}")
            filt+="[$i:v]scale=640:360,pad=644:364:2:2:black[t$i];"
            lay+="${lay:+|}$(( (i % 3) * 644 ))_$(( (i / 3) * 364 ))"
            if [ -n "${FRAMES:-}" ]; then cp "${pk[$i]}" "$o/frame_$(basename "${pk[$i]}")"; fi
        done
        for i in "${!pk[@]}"; do filt+="[t$i]"; done
        if [ "$n" -gt 1 ]; then
            filt+="xstack=inputs=$n:layout=$lay:fill=black,pad=iw+4:ih+4:2:2:black"
        else
            filt+="pad=iw+4:ih+4:2:2:black"
        fi
        ffmpeg -nostdin -v error -y "${inputs[@]}" -filter_complex "$filt" -frames:v 1 -q:v 3 "$o/contact.jpg" ||
            echo "$s: no contact sheet (ffmpeg failed)" >&2
    fi
    f="$LPBF_ROOT/out/$s.mp4"
    if [ -f "$f" ]; then
        { echo "path: ${f/#"$HOME"/\~}"; echo "bytes: $(stat -c %s "$f")"; echo "sha256: $(sha256sum "$f" | cut -c1-64)"
          ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames \
              -show_entries format=duration -of default=nw=1 "$f" 2> /dev/null || true; } > "$o/video.txt"
    fi
}

# pack's answer, the tarball's path, out of what ORC's login shell prints around it. The shell prints a banner
# whose color codes run into the next line, so `tail -n1` alone gave scp "\033[0m\033[0mvcl_hpc/fetch/...".
packed_path() {
    sed 's/\x1b\[[0-9;]*[A-Za-z]//g' | { grep -oE '[A-Za-z0-9._/~-]*fetch/[A-Za-z0-9._-]+\.tar\.gz' || true; } | tail -n1
}

# pack ARGS on ORC over the connection, printing the tarball's path. Its messages come back on stderr with home paths
# scrubbed: on 2026-12-06 a failed clean-up there printed the home directory, username included, in full.
orc_pack() {
    ssh orc "bash -lc \"bash $ORC_REPO_PATH/hpc/byu_rc/orc.sh pack $*\"" 2> >(sed -E 's#/home/[^/[:space:]]+#~#g' >&2) |
        packed_path
}

fetch() {  # on the runner
    local top remote tmp name plan="$3"
    ssh -O check orc 2>/dev/null || die "fetch runs on the runner, where the ORC connection is open (ssh -O check orc failed)"
    top="$(git -C "$HERE" rev-parse --show-toplevel)"
    case "$WHAT" in
    smoke) remote="$(orc_pack smoke)" || die "pack failed on ORC" ;;
    twin)
        [ -f "$top/vertical-lab/$plan" ] || die "usage: orc.sh fetch twin out/twin6/slices/<plan>.json (on the plan's branch)"
        remote="$(orc_pack twin "$plan")" || die "pack failed on ORC"
        ;;
    lpbf) remote="$(orc_pack lpbf "${@:3}")" || die "pack failed on ORC" ;;
    *) die "usage: orc.sh fetch smoke | twin PLAN | lpbf [SCENE ...]" ;;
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
    lpbf)
        local own dest; own="$(cat "$tmp/x/lpbf/stamp.txt" 2>/dev/null || true)"
        [[ $own =~ ^[0-9]{8}T[0-9]{6}Z$ ]] && stamp="$own"
        dest="$top/hpc/byu_rc/results/lpbf/$stamp"
        mkdir -p "$dest"
        cp -r "$tmp/x/lpbf/." "$dest/"
        python3 "$HERE/twin_orc.py" lpbf-summary "$dest" > "$dest/summary.md"
        cat "$dest/summary.md"
        echo "in hpc/byu_rc/results/lpbf/$stamp: review, then commit"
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
    twin-sif) setup_twin_sif ;;
    lpbf) setup_lpbf "${3:-}" "${4:-}" ;;
    *) die "usage: bash orc.sh setup smoke|twin [BRANCH]|twin-sif|lpbf REF [CURL_CONFIG]" ;;
    esac
    ;;
handoff) handoff "${2:-}" "${3:-}" ;;
unpack)
    case "$WHAT" in
    lpbf) unpack_lpbf "${3:-}" ;;
    *) die "usage: bash orc.sh unpack lpbf [ZIP]" ;;
    esac
    ;;
keep)
    case "$WHAT" in
    lpbf) keep_lpbf ;;
    *) die "usage: bash orc.sh keep lpbf" ;;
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
    echo "usage: bash orc.sh {setup|handoff|unpack|keep|smoke|submit|status|pack|fetch} ...; see the top of this file" >&2
    exit 2
    ;;
esac

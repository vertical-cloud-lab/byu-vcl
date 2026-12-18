#!/bin/bash
# v2 of the Dec 18 video's lab and close-up shots in Unreal Engine 5.8.4 on ORC (issue 577), with v1's route: PR 488's
# LPBF pipeline vendored in ../../video-dec18/unreal/lpbf (box/build.sh, render.sh, encode.sh, ue/build_scene.py),
# fed with record_v2.py's record of ProgramV2, cooked by lpbf/cook.py, and lit by make_look_v2.py's look_v2.json.
#
#   MODE=all     build the level and Level Sequence (one render queue per v2 shot, PARTS below, and a stills queue),
#                render and encode the stills, then render and encode every part, all in this one job (the account's
#                gpu QOS allows 20 nodes per user, so a node once held is kept rather than queued for again). With more
#                than one GPU, the parts are dealt round-robin to the GPUs (-graphicsadapter=N), each in a copy of the
#                project of its own
#   MODE=build   only the build and the stills
#   MODE=render  render and encode the parts named in TAGS (e.g. "_L1 _L2") from a build
#   CLAIMS=<dir> (optional) a folder shared by jobs that each have a work dir of their own and split the parts between
#                them, e.g. two standby jobs on different partitions: every GPU walks the whole list (ALL_TAGS, which
#                the second job can give in reverse) and renders a part only if it is the first to mkdir <dir>/v2<TAG>
#
#   sbatch --export=ALL,W=<work dir>,MODE=all,STILLS=120:400:600:800:1480:1900:2300:2800 render_v2.sbatch
#   (frames of the record, which starts at global frame 2265, separated by colons: --export splits on commas)
#
# W holds work/ (LPBF_WORK: lpbf/byu-vcl/lpbf-videos/unreal = v1's lpbf/ + look_v2.json, lpbf/project,
# lpbf/bundles/v2, frames, out, logs), epic_config.tar (the account's ~/.config/Epic with the compiled shaders) and
# logs/. HOME is moved to the node's own disk, as in v1 (the ORC home is at its file quota).

#SBATCH --job-name=vlab577v2
#SBATCH --time=03:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --gpus=h200:1

set -eo pipefail
: "${W:?W, the work dir}"
MODE="${MODE:-all}"
STILLS="${STILLS//:/,}"
UE_KEEP_ABS="${UE_KEEP_ABS:-/grphome/grp_vertical_cloud_lab/unreal/5.8.4}"
export LPBF_WORK="$W/work"
U="$LPBF_WORK/lpbf/byu-vcl/lpbf-videos/unreal"
B="$U/box"
LOOK="$U/look_v2.json"
NAME=v2
# the v2 shots in the record's frames (record frame = global frame - 2265; L6c, the real SEM image, is 2D). L6 is
# two parts, split where the camera cuts from the EDM to the tensile set (record frame 1089, 111.8 s): Movie Render
# Queue rendered the second camera cut of one queue a frame early (cut at 3353, not 3354), and every cut that
# starts a queue lands on its frame
PARTS='{"_L1":"0:192","_L2":"192:330","_L3":"330:540","_L4":"540:690","_L5":"690:990","_L6a":"990:1089","_L6b":"1089:1194","_Y1":"1350:1590","_Y2":"1590:2160","_Y3":"2160:2400","_C1":"2400:2730","_C2":"2730:2850"}'
ALL_TAGS="${ALL_TAGS:-_L5 _L3 _L1 _L2 _L4 _L6a _L6b _Y2 _Y1 _Y3 _C1 _C2}"
T0=$(date -u +%Y-%m-%dT%H:%M:%SZ)
echo "job $SLURM_JOB_ID ($MODE ${TAGS:-}) on $(hostname) from $(date -u +%T) UTC, partition $SLURM_JOB_PARTITION, QOS $SLURM_JOB_QOS"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
NG=$(nvidia-smi -L | wc -l)
ICD="$(ls /usr/share/vulkan/icd.d/nvidia_icd*.json /etc/vulkan/icd.d/nvidia_icd*.json 2>/dev/null | head -1 || true)"
[ -n "$ICD" ] || { echo "no NVIDIA Vulkan ICD on $(hostname)"; exit 1; }
export VK_ICD_FILENAMES="$ICD" VK_DRIVER_FILES="$ICD"
unset DISPLAY WAYLAND_DISPLAY
LOCAL="${TMPDIR:-/tmp}/vlab577v2-$SLURM_JOB_ID"
mkdir -p "$LOCAL/home" "$LOCAL/xdg" && chmod 700 "$LOCAL/xdg"
export XDG_RUNTIME_DIR="$LOCAL/xdg"
ulimit -c 0
ulimit -n "$(ulimit -Hn)" 2>/dev/null || true
module load "${FFMPEG_MODULE:-ffmpeg/7.0.1-3nxkwho}" 2>/dev/null || true
export LPBF_UE="$UE_KEEP_ABS/UnrealEngine"
EPIC="$W/epic_config.tar"
[ -s "$W/epic_config_built.tar" ] && [ "$MODE" != build ] && EPIC="$W/epic_config_built.tar"
tar -xf "$EPIC" -C "$LOCAL/home" && echo "user folder: $(basename "$EPIC") unpacked on the node"
export HOME="$LOCAL/home"
bash "$B/engine.sh" | sed -e "s#$UE_KEEP_ABS#<kept copy>#g" -e "s#$W#<work>#g"

RUN="$LPBF_WORK/lpbf/run"
TIMING="$W/timing.tsv"
stamp() { date -u +%H:%M:%S; }
wait_step() {
    local f="$RUN/$1.exit"
    while [ ! -f "$f" ]; do
        if [ -f "$RUN/$1.pid" ] && ! kill -0 "$(cat "$RUN/$1.pid")" 2>/dev/null && [ ! -f "$f" ]; then
            sleep 5; [ -f "$f" ] || { echo "[$(stamp)] $1 gone without an exit code"; return 99; }
        fi
        sleep 10
    done
    return "$(cat "$f")"
}
step() {
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$SLURM_JOB_ID" "$(hostname)" "$1" "$2" "$3" "$(date +%s)" "$4" >> "$TIMING"
}
render_tags() {  # ADAPTER TAG...: render and encode each part on one GPU, in a project copy of its own
    local ad="$1"; shift
    local P="$LPBF_WORK/lpbf/project_job${SLURM_JOB_ID}_g$ad"
    if [ ! -d "$P" ]; then
        mkdir -p "$P" && cp -a "$LPBF_WORK/lpbf/project/Lpbf.uproject" "$LPBF_WORK/lpbf/project/Config" "$LPBF_WORK/lpbf/project/Content" "$P/"
        [ -d "$LPBF_WORK/lpbf/project/DerivedDataCache" ] && cp -a "$LPBF_WORK/lpbf/project/DerivedDataCache" "$P/" || true
    fi
    for TAG in "$@"; do
        if [ -s "$LPBF_WORK/lpbf/out/$NAME$TAG.mp4" ]; then echo "[$(stamp)] $NAME$TAG already encoded: kept"; continue; fi
        if [ -n "${CLAIMS:-}" ]; then  # jobs sharing CLAIMS split the parts: mkdir is the claim, the first GPU to make it wins
            local me="$SLURM_JOB_ID g$ad"
            if mkdir "$CLAIMS/$NAME$TAG" 2>/dev/null; then echo "$me" > "$CLAIMS/$NAME$TAG/by"
            elif [ "$(cat "$CLAIMS/$NAME$TAG/by" 2>/dev/null)" != "$me" ]; then
                echo "[$(stamp)] $NAME$TAG claimed by $(cat "$CLAIMS/$NAME$TAG/by" 2>/dev/null || echo another GPU): skipped"; continue
            fi
        fi
        local t=$(date +%s)
        echo "[$(stamp)] render $NAME$TAG on GPU $ad"
        LPBF_PROJ="$P" UE_EXTRA_FLAGS="-graphicsadapter=$ad" bash "$B/render.sh" "$NAME" --tag "$TAG"
        set +e; wait_step "render_$NAME$TAG"; local rc=$?; set -e
        step render "$TAG" "$t" "$rc"
        echo "[$(stamp)] render $NAME$TAG exit $rc, $(find "$LPBF_WORK/lpbf/frames/$NAME$TAG" -name '*.png' | wc -l) frames"
        t=$(date +%s)
        set +e; bash "$B/encode.sh" "$NAME" --tag "$TAG"; rc=$?; set -e
        step encode "$TAG" "$t" "$rc"
    done
}

# a standby job that was preempted and requeued keeps what it finished: a build whose result says ok (and its
# stills), and every shot already encoded, are not done again
BUILT=0
python3 -c "import json,sys; sys.exit(0 if json.load(open(sys.argv[1])).get('ok') else 1)" \
    "$LPBF_WORK/lpbf/bundles/$NAME/build_result_stills.json" 2>/dev/null && [ -s "$W/epic_config_built.tar" ] && BUILT=1
[ "$BUILT" = 1 ] && [ "$MODE" = all ] && echo "[$(stamp)] the build is already done (an earlier attempt of this job): keeping it"
if { [ "$MODE" = build ] || [ "$MODE" = all ]; } && [ "$BUILT" = 0 ]; then
    export LPBF_MATERIAL_KEYS=1
    export LPBF_QUEUES="$PARTS"
    ST=_stills
    t=$(date +%s); echo "[$(stamp)] build $NAME (stills ${STILLS:-none})"
    bash "$B/build.sh" "$NAME" --look "$LOOK" --tag "$ST" --stills "${STILLS:-120}"
    set +e; wait_step "build_${NAME}$ST"; rc=$?; set -e
    step build "$ST" "$t" "$rc"
    python3 -c "import json,sys; r=json.load(open(sys.argv[1])); print('build ok:', r.get('ok'), 'stage', r.get('stage'), 'seconds', r.get('seconds'), 'objects', r.get('objects'), 'dof', r.get('dof'), 'light_keys', r.get('light_keys'), 'extra queues', sorted(r.get('extra_queues') or {})); [print('fallback:', x[:200]) for x in r.get('fallbacks', [])[:30]]; print('error:', (r.get('error') or '')[-1500:])" \
        "$LPBF_WORK/lpbf/bundles/$NAME/build_result$ST.json" || true
    t=$(date +%s); echo "[$(stamp)] render stills $ST"
    bash "$B/render.sh" "$NAME" --tag "$ST"
    set +e; wait_step "render_${NAME}$ST"; rc=$?; set -e
    step render "$ST" "$t" "$rc"
    bash "$B/encode.sh" "$NAME" --tag "$ST" --stills || true
    tar -cf "$W/epic_config_built.tar.tmp" -C "$LOCAL/home" . && mv -f "$W/epic_config_built.tar.tmp" "$W/epic_config_built.tar"
    touch "$W/stills_ready_$SLURM_JOB_ID"
fi
if [ "$MODE" = all ] || [ "$MODE" = render ]; then
    TAGLIST="${TAGS:-$ALL_TAGS}"
    read -r -a TL <<< "$TAGLIST"
    G="${NG:-1}"; [ "$G" -ge 1 ] || G=1
    echo "[$(stamp)] rendering ${#TL[@]} parts on $G GPU(s)"
    pids=()
    for ((a = 0; a < G; a++)); do
        mine=()
        if [ -n "${CLAIMS:-}" ]; then  # a shared queue: every GPU walks the whole list (from its own offset), claiming as it goes
            for ((i = 0; i < ${#TL[@]}; i++)); do mine+=("${TL[$(( (i + a) % ${#TL[@]} ))]}"); done
        else
            for ((i = a; i < ${#TL[@]}; i += G)); do mine+=("${TL[$i]}"); done
        fi
        [ ${#mine[@]} -gt 0 ] || continue
        ( render_tags "$a" "${mine[@]}" ) > "$W/logs/render_${SLURM_JOB_ID}_g$a.log" 2>&1 &
        pids+=($!)
        sleep 20
    done
    for p in "${pids[@]}"; do wait "$p" || true; done
    cat "$W/logs/render_${SLURM_JOB_ID}"_g*.log | grep -E "exit|frames" || true
fi

python3 - "$W" "$SLURM_JOB_ID" "$MODE" "${TAGS:-$ALL_TAGS}" "$T0" <<'PY'
import hashlib, json, os, platform, subprocess, sys, time
w, job, mode, tags, t0 = sys.argv[1:6]
lp = os.path.join(w, "work", "lpbf")
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 22), b""):
            h.update(c)
    return h.hexdigest()
def entry(p):
    return dict(path=os.path.relpath(p, w), bytes=os.path.getsize(p), sha256=sha(p))
ins = [os.path.join(lp, "bundles", "v2", f) for f in ("scene.json", "anim.bin", "meshes.glb")]
ins += [os.path.join(lp, "byu-vcl", "lpbf-videos", "unreal", f) for f in ("look_v2.json", "ue/build_scene.py", "cook.py")]
outs = []
for tag in ["_stills"] + tags.split():
    p = os.path.join(lp, "out", "v2%s.mp4" % tag)
    if os.path.exists(p):
        outs.append(entry(p))
    st = os.path.join(lp, "out", "stills")
    if tag.startswith("_stills") and os.path.isdir(st):
        outs += [entry(os.path.join(st, f)) for f in sorted(os.listdir(st)) if f.startswith("v2%s_" % tag)]
    fr = os.path.join(lp, "frames", "v2%s" % tag)
    n = len([f for f in os.listdir(fr) if f.endswith(".png")]) if os.path.isdir(fr) else 0
    outs.append(dict(path=os.path.relpath(fr, w), png_frames=n))
gpu = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
rec = dict(job_id=job, mode=mode, tags=tags, node=platform.node(), partition=os.environ.get("SLURM_JOB_PARTITION"),
           qos=os.environ.get("SLURM_JOB_QOS"), gpu=gpu, utc_start=t0, utc_end=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           commit=open(os.path.join(w, "commit")).read().strip() if os.path.exists(os.path.join(w, "commit")) else None,
           engine="Unreal Engine 5.8.4 (the lab's kept copy, MANIFEST.txt in the group directory)",
           command="sbatch render_v2.sbatch MODE=%s TAGS=%s" % (mode, tags),
           inputs=[entry(p) for p in ins if os.path.exists(p)], outputs=outs)
os.makedirs(os.path.join(w, "provenance"), exist_ok=True)
json.dump(rec, open(os.path.join(w, "provenance", "PROVENANCE_%s.json" % job), "w"), indent=1)
print("provenance: %d inputs, %d outputs" % (len(rec["inputs"]), len(outs)))
PY
rm -rf "$LOCAL"
echo "job $SLURM_JOB_ID done at $(date -u +%T) UTC"

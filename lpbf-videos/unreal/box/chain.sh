#!/usr/bin/env bash
# Runs build -> render -> encode for one scene after another, detached, so that a whole video is one command for
# the agent and the operator can follow it over the results server instead of through the chat.
#
#   bash chain.sh [--tag TAG] [--stills F1,F2,...] [--range A:B] [--relight] [--look FILE] [--join1] NAME [NAME ...]
#   bash chain.sh --watch            only keep the status file fresh (for a build or render started by hand)
#
#   --join1   after the last scene, join video 1's seven chapters (join_video1.sh) and encode nothing else
#   --lane X  a second (third...) chain that runs beside the others: its own queue, named X in the log, and its
#             own copy of the Unreal project (lpbf/project_X: the same settings, its own Content and Saved), so
#             that two editors never save into one project at once. The shader cache is shared, so a lane's first
#             start compiles nothing again. On 2026-12-01 a render used a quarter to a half of the GPU and a few
#             of the cores, which is what makes a second lane worth having.
#   --proj Y  work in lane Y's copy of the project (for a relight or a re-render of a scene that lane Y built)
#             while queueing in this chain's own lane. Two chains on one project must not build at the same time:
#             start the second a couple of minutes after the first.
#   --matkeys ask for the fade and colour keys (LPBF_MATERIAL_KEYS=1). If a build dies with them on, that build is
#             done again without them, and the rest of the chain goes without them too.
#
# While it runs, and for as long as anything of ours is running, status.sh's screen is written every 15 s to
# /outputs/lpbf/status.txt, and each step's start, end and exit code to /outputs/lpbf/timing.tsv (also in out/).
# The chain stops at the first step that fails; logs/chain.log says where. A second chain started while one is
# running waits for it, so scenes can be queued.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/common.sh"
PUB=/outputs/lpbf
mkdir -p "$PUB" 2>/dev/null || PUB="$OUT"
if [[ "${1:-}" != "--inner" ]]; then
  # detach: the agent's command returns at once
  nohup bash "$HERE/chain.sh" --inner "$@" >>"$LOGS/chain.log" 2>&1 &
  echo "chain: started (pid $!), log $LOGS/chain.log, status in $PUB/status.txt"
  exit 0
fi
shift
set +e
TAG="" STILLS="" RANGE="" RELIGHT="" LOOK="" JOIN1="" WATCH="" LANE="" PROJ_OF=""
NAMES=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --tag) TAG="$2"; shift 2 ;;
    --stills) STILLS="$2"; shift 2 ;;
    --range) RANGE="$2"; shift 2 ;;
    --look) LOOK="$2"; shift 2 ;;
    --relight) RELIGHT=1; shift ;;
    --join1) JOIN1=1; shift ;;
    --watch) WATCH=1; shift ;;
    --lane) LANE="$2"; shift 2 ;;
    --proj) PROJ_OF="$2"; shift 2 ;;
    --matkeys) export LPBF_MATERIAL_KEYS=1; shift ;;
    *) NAMES+=("$1"); shift ;;
  esac
done

stamp() { date -u +%H:%M:%S; }
say() { echo "[$(stamp)] chain${LANE:+[$LANE]}: $*"; }
publish() {
  # a temporary file of this chain's own: two lanes writing one file cut each other's status short (2026-12-01)
  local tmp="$PUB/.status.$$"
  bash "$HERE/status.sh" 6 >"$tmp" 2>&1
  { echo "--- chain.log"; tail -n 12 "$LOGS/chain.log" 2>/dev/null | cut -c1-300; } >>"$tmp"
  mv -f "$tmp" "$PUB/status.txt"
  cp -f "$OUT/timing.tsv" "$PUB/timing.tsv" 2>/dev/null || true
}
timing() { printf '%s\t%s\t%s\t%s\t%s\n' "$1" "$2" "$3" "$4" "$5" >>"$OUT/timing.tsv"; }   # step name start end exit
# wait_for STEP: until run/STEP.exit exists; publishes the status as it waits; returns the step's exit code
wait_for() {
  local step="$1" f="$RUN/$1.exit"
  while [[ ! -f "$f" ]]; do
    if [[ -f "$RUN/$step.pid" ]] && ! kill -0 "$(<"$RUN/$step.pid")" 2>/dev/null && [[ ! -f "$f" ]]; then
      sleep 3
      [[ -f "$f" ]] || { say "$step is gone without an exit code"; return 99; }
    fi
    publish
    sleep 15
  done
  return "$(<"$f")"
}

if [[ -n "$WATCH" ]]; then
  say "watching"
  while pgrep -f "UnrealEditor|unzip|ffmpeg" >/dev/null; do publish; sleep 15; done
  publish
  exit 0
fi

# one chain at a time in each lane; a lane other than the first works in its own copy of the project
LOCK="$RUN/chain${LANE:+_$LANE}.lock"
if [[ -n "${PROJ_OF:-$LANE}" ]]; then
  export LPBF_PROJ="$ROOT/project_${PROJ_OF:-$LANE}"
  if [[ ! -f "$LPBF_PROJ/Lpbf.uproject" ]]; then
    mkdir -p "$LPBF_PROJ"
    cp -r "$ROOT/project/Lpbf.uproject" "$ROOT/project/Config" "$LPBF_PROJ/"
  fi
fi
while [[ -f "$LOCK" ]] && kill -0 "$(<"$LOCK")" 2>/dev/null; do sleep 10; done
echo $$ >"$LOCK"
say "scenes: ${NAMES[*]:-} tag='$TAG' stills='$STILLS' range='$RANGE' relight='$RELIGHT'"
FAILED=""
for NAME in ${NAMES[@]+"${NAMES[@]}"}; do
  OPTS=()
  [[ -n "$TAG" ]] && OPTS+=(--tag "$TAG")
  [[ -n "$STILLS" ]] && OPTS+=(--stills "$STILLS")
  [[ -n "$RANGE" ]] && OPTS+=(--range "$RANGE")
  [[ -n "$RELIGHT" ]] && OPTS+=(--relight)
  [[ -n "$LOOK" ]] && OPTS+=(--look "$LOOK")
  t0="$(date +%s)"
  say "build $NAME$TAG"
  bash "$HERE/build.sh" "$NAME" ${OPTS[@]+"${OPTS[@]}"} || { say "build.sh $NAME refused"; FAILED="build $NAME"; break; }
  wait_for "build_$NAME$TAG"; rc=$?
  timing build "$NAME$TAG" "$t0" "$(date +%s)" "$rc"
  ok="$(python3 -c "import json,sys; print(int(bool(json.load(open(sys.argv[1])).get('ok'))))" "$BUNDLES/$NAME/build_result$TAG.json" 2>/dev/null || echo 0)"
  cp -f "$BUNDLES/$NAME/build_result$TAG.json" "$PUB/build_result_$NAME$TAG.json" 2>/dev/null || true
  cp -f "$LOGS/build_$NAME$TAG.log" "$PUB/build_$NAME$TAG.log" 2>/dev/null || true
  if [[ "$ok" != "1" && "${LPBF_MATERIAL_KEYS:-}" == "1" ]]; then
    say "build $NAME$TAG did not finish (exit $rc) with the material keys on: building it again without them"
    tail -n 150 "$LOGS/ue_build_$NAME$TAG.log" | cut -c1-400 >"$PUB/ue_build_$NAME${TAG}_matkeys_tail.txt" 2>/dev/null
    export LPBF_MATERIAL_KEYS=0
    t0="$(date +%s)"
    bash "$HERE/build.sh" "$NAME" ${OPTS[@]+"${OPTS[@]}"} || { say "build.sh $NAME refused"; FAILED="build $NAME"; break; }
    wait_for "build_$NAME$TAG"; rc=$?
    timing rebuild "$NAME$TAG" "$t0" "$(date +%s)" "$rc"
    ok="$(python3 -c "import json,sys; print(int(bool(json.load(open(sys.argv[1])).get('ok'))))" "$BUNDLES/$NAME/build_result$TAG.json" 2>/dev/null || echo 0)"
    cp -f "$BUNDLES/$NAME/build_result$TAG.json" "$PUB/build_result_$NAME$TAG.json" 2>/dev/null || true
    cp -f "$LOGS/build_$NAME$TAG.log" "$PUB/build_$NAME$TAG.log" 2>/dev/null || true
  fi
  if [[ "$ok" != "1" ]]; then
    say "build $NAME$TAG did not finish (exit $rc): see build_result"
    grep -aE "Error:|Fatal|LogPython: Error" "$LOGS/ue_build_$NAME$TAG.log" | tail -n 60 | cut -c1-400 >"$PUB/ue_build_$NAME${TAG}_errors.txt" 2>/dev/null
    tail -n 150 "$LOGS/ue_build_$NAME$TAG.log" | cut -c1-400 >"$PUB/ue_build_$NAME${TAG}_tail.txt" 2>/dev/null
    FAILED="build $NAME"; break
  fi
  t0="$(date +%s)"
  say "render $NAME$TAG"
  bash "$HERE/render.sh" "$NAME" --tag "$TAG" || { say "render.sh $NAME refused"; FAILED="render $NAME"; break; }
  wait_for "render_$NAME$TAG"; rc=$?
  timing render "$NAME$TAG" "$t0" "$(date +%s)" "$rc"
  nframes="$(find "$FRAMES/$NAME$TAG" -name '*.png' 2>/dev/null | wc -l)"
  say "render $NAME$TAG ended with exit $rc, $nframes frames"
  grep -aE "Error:|Fatal|LogMovieRenderPipeline" "$LOGS/ue_render_$NAME$TAG.log" | tail -n 60 | cut -c1-400 >"$PUB/ue_render_$NAME${TAG}_notes.txt" 2>/dev/null
  if [[ "$nframes" == "0" ]]; then
    tail -n 150 "$LOGS/ue_render_$NAME$TAG.log" | cut -c1-400 >"$PUB/ue_render_$NAME${TAG}_tail.txt" 2>/dev/null
    FAILED="render $NAME"; break
  fi
  t0="$(date +%s)"
  EOPTS=()
  [[ -n "$TAG" ]] && EOPTS+=(--tag "$TAG")
  [[ -n "$STILLS" ]] && EOPTS+=(--stills)
  bash "$HERE/encode.sh" "$NAME" ${EOPTS[@]+"${EOPTS[@]}"}; rc=$?
  timing encode "$NAME$TAG" "$t0" "$(date +%s)" "$rc"
  if [[ "$rc" != "0" ]]; then say "encode $NAME$TAG failed (exit $rc)"; FAILED="encode $NAME"; break; fi
  publish
done
if [[ -z "$FAILED" && -n "$JOIN1" ]]; then
  t0="$(date +%s)"
  bash "$HERE/join_video1.sh"; rc=$?
  timing join video1_build "$t0" "$(date +%s)" "$rc"
  cp -ru "$OUT"/. "$PUB"/ 2>/dev/null || true
fi
if [[ -n "$FAILED" ]]; then say "STOPPED at $FAILED"; else say "ALL DONE: ${NAMES[*]:-}"; fi
rm -f "$LOCK"
publish

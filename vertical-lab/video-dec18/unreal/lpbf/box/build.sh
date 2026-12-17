#!/usr/bin/env bash
# Builds one video's level and Level Sequence in Unreal from its bundle, detached. Check with status.sh.
#
#   bash build.sh NAME [--stills F1,F2,...] [--range A:B] [--tag TAG] [--relight] [--look FILE]
#
#   --stills   the render job renders only these frames (each with its own warm-up); pair with --tag
#   --range    the render job renders frames A to B-1
#   --tag      suffix for this job's queue asset, frames folder and logs (e.g. _stills), so a test and the full
#              render can sit side by side
#   --relight  keep the level and its keys; redo only the light, the materials' look values and the render job
#   --look     a look.json to use in place of the one cooked into the bundle
#
# LPBF_MATERIAL_KEYS=1 in the environment asks build_scene.py for the fade and colour keys (see its docstring).
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/common.sh"
NAME="${1:?usage: build.sh NAME [options]}"; shift
TAG="" STILLS="" RANGE="" RELIGHT="" LOOK=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --stills) STILLS="$2"; shift 2 ;;
    --range) RANGE="$2"; shift 2 ;;
    --tag) TAG="$2"; shift 2 ;;
    --relight) RELIGHT=1; shift ;;
    --look) LOOK="$2"; shift 2 ;;
    *) echo "build: unknown option $1"; exit 2 ;;
  esac
done
[[ -f "$BUNDLES/$NAME/scene.json" ]] || { echo "build: no bundle $BUNDLES/$NAME"; exit 1; }
[[ -x "$EDITOR" ]] || { echo "build: no engine at $UE"; exit 1; }
RES="$BUNDLES/$NAME/build_result$TAG.json"
if [[ -e "$RES" ]]; then mv -f "$RES" "$RES.prev"; fi
# A full build starts from nothing. The files of an earlier build are removed here, before the editor starts: a
# build that died (2026-12-01) left its new level on disk, and the next editor's own delete, half a second after
# start-up, did not see it yet, so making the level again failed with "an asset already exists at this location".
if [[ -z "$RELIGHT" && -d "$PROJ/Content/Lpbf/$NAME" ]]; then
  rm -rf "$PROJ/Content/Lpbf/$NAME"
  echo "build: removed the previous build of $NAME"
fi
start "build_$NAME$TAG" "$LOGS/ue_build_$NAME$TAG.log" \
  "$UE_ENV LPBF_BUNDLE='$BUNDLES/$NAME' LPBF_FRAMES='$FRAMES/$NAME$TAG' LPBF_LOG='$LOGS/build_$NAME$TAG.log' LPBF_TAG='$TAG' LPBF_STILLS='$STILLS' LPBF_RANGE='$RANGE' LPBF_RELIGHT='$RELIGHT' LPBF_LOOK='$LOOK' LPBF_MATERIAL_KEYS='${LPBF_MATERIAL_KEYS:-}' '$EDITOR' '$PROJ/Lpbf.uproject' -ExecutePythonScript='$UNREAL_DIR/ue/build_scene.py' $UE_FLAGS"

#!/usr/bin/env bash
# Renders the job that build.sh made for NAME (and TAG) with Movie Render Queue, detached. Check with status.sh.
#
#   bash render.sh NAME [--tag TAG]
#
# Frames go to frames/NAME<TAG>/ as PNG. The process ends by itself when the job is done.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/common.sh"
NAME="${1:?usage: render.sh NAME [--tag TAG]}"; shift
TAG=""
if [[ "${1:-}" == "--tag" ]]; then TAG="$2"; fi
RES="$BUNDLES/$NAME/build_result$TAG.json"
[[ -f "$RES" ]] || { echo "render: no $RES: run build.sh first"; exit 1; }
read -r OK QUEUE SIZE < <(python3 - "$RES" "$BUNDLES/$NAME/scene.json" <<'PY'
import json, sys
r = json.load(open(sys.argv[1]))
s = json.load(open(sys.argv[2]))
q = r.get("queue") or {}
print(int(bool(r.get("ok"))), q.get("asset") or q.get("manifest") or "-", "%dx%d" % tuple(s["size"]))
PY
)
[[ "$OK" == "1" && "$QUEUE" != "-" ]] || { echo "render: the build did not finish (see $RES)"; exit 1; }
mkdir -p "$FRAMES/$NAME$TAG"
start "render_$NAME$TAG" "$LOGS/ue_render_$NAME$TAG.log" \
  "$UE_ENV '$EDITOR' '$PROJ/Lpbf.uproject' '/Game/Lpbf/$NAME/L_$NAME' -game -MoviePipelineConfig='$QUEUE' -windowed -resx=${SIZE%x*} -resy=${SIZE#*x} -NoLoadingScreen -notexturestreaming -log $UE_FLAGS"

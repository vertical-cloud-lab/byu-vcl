#!/usr/bin/env bash
# One screen on where things stand: what is running, what has finished and how, frames written, the GPU.
#
#   bash status.sh [N]      N: lines of each log's tail to show (default 4)
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/common.sh"
N="${1:-4}"
date -u +"status at %H:%M:%S UTC"
for p in "$RUN"/*.pid; do
  [[ -e "$p" ]] || continue
  name="$(basename "$p" .pid)"
  if [[ -f "$RUN/$name.exit" ]]; then echo "$name: finished, exit $(<"$RUN/$name.exit")"
  elif kill -0 "$(<"$p")" 2>/dev/null; then echo "$name: RUNNING"
  else echo "$name: gone without an exit code"; fi
done
for l in "$LOGS"/build_*.log; do
  [[ -e "$l" ]] || continue
  echo "--- $(basename "$l")"
  tail -n "$N" "$l" | cut -c1-300
done
for l in "$LOGS"/ue_render_*.log "$LOGS"/ue_build_*.log "$LOGS"/engine.log; do
  [[ -e "$l" ]] || continue
  echo "--- $(basename "$l") ($(wc -l <"$l") lines)"
  grep -aE "Error:|Fatal|LogMovieRenderPipeline|LogPython: Error|unpacked|Shaders left|Compiling shaders" "$l" | tail -n "$N" | cut -c1-300 || true
done
for d in "$FRAMES"/*/; do
  [[ -d "$d" ]] || continue
  echo "frames $(basename "$d"): $(find "$d" -name '*.png' | wc -l)"
done
ls -la "$OUT" 2>/dev/null | awk 'NR>1 && $5 ~ /^[0-9]+$/ && $9 ~ /mp4$/ {printf "out %s %.1f MB\n", $9, $5/1e6}'
nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | sed 's/^/gpu /' || true
echo "disk $(df -BG --output=avail "$LPBF_WORK" | tail -1 | tr -d ' ') free; load $(cut -d' ' -f1-3 /proc/loadavg)"

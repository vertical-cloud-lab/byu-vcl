#!/usr/bin/env bash
# Throwaway headed Chromium on the CubXL Pi for web research (issue 561), kept apart from the
# Higgsfield browser: its own display (:91), DevTools port (9223) and a profile that is deleted
# on stop. Copy to the Pi's /tmp and run there:
#
#   pibrowse.sh start [URL]   preflight checks, Xvfb :91, Chromium, and a memory watchdog
#   pibrowse.sh stop          close Chromium, stop Xvfb, delete the profile
#   pibrowse.sh status
#
# The Pi has 1 GB of RAM and also runs the deck camera and a livestream (ffmpeg), so Chromium
# runs under choom -n 1000 (the OOM killer takes it first) and nice -n 19, with images off,
# autoplay blocked and audio muted, and the watchdog kills it if MemAvailable drops below 150 MiB.
set -euo pipefail

DISP=":91"           # not :90 (Higgsfield) and never :99 (EZware Remote Desktop)
PORT=9223            # not 9222 (Higgsfield)
GEOM="1280x900"
PROFILE="$HOME/.cache/issue561-chromium"
RUN="$HOME/.cache/issue561-run"
MIN_AVAIL_MIB="${MIN_AVAIL_MIB:-400}"
KILL_BELOW_MIB=150

avail() { awk '/^MemAvailable/ {print int($2/1024)}' /proc/meminfo; }
devtools_up() { curl -fsS --max-time 2 "http://127.0.0.1:$PORT/json/version" >/dev/null 2>&1; }
# By PID and session, not pgrep -f: a pattern would also match the watchdog's own command line.
mine() {
  local pid; [[ -s "$RUN/chromium.pid" ]] || return 1; pid=$(<"$RUN/chromium.pid")
  [[ -r "/proc/$pid/cmdline" ]] && tr '\0' ' ' <"/proc/$pid/cmdline" | grep -qF -- "--user-data-dir=$PROFILE"
}
kill_session() { [[ -s "$RUN/chromium.pid" ]] && pkill "-$1" -s "$(<"$RUN/chromium.pid")" 2>/dev/null || true; }

case "${1:-}" in
start)
  url="${2:-about:blank}"
  pgrep -x xfreerdp3 >/dev/null && { echo "refusing: xfreerdp3 is running" >&2; exit 2; }
  for d in /dev/serial/by-id/*; do
    [[ -e "$d" ]] && fuser "$d" >/dev/null 2>&1 && { echo "refusing: something holds $(basename "$d")" >&2; exit 2; }
  done
  a=$(avail); (( a >= MIN_AVAIL_MIB )) || { echo "refusing: only ${a} MiB available" >&2; exit 3; }
  devtools_up && { echo "refusing: port $PORT already serves DevTools" >&2; exit 4; }
  n="${DISP#:}"
  [[ -e "/tmp/.X11-unix/X$n" || -e "/tmp/.X$n-lock" ]] && { echo "refusing: display $DISP exists" >&2; exit 4; }
  mkdir -p "$RUN" "$PROFILE"; chmod 700 "$PROFILE"
  setsid Xvfb "$DISP" -screen 0 "${GEOM}x24" -nolisten tcp </dev/null >"$RUN/xvfb.log" 2>&1 &
  echo $! >"$RUN/xvfb.pid"
  for _ in $(seq 1 50); do [[ -e "/tmp/.X11-unix/X$n" ]] && break; sleep 0.2; done
  w="${GEOM%x*}"; h="${GEOM#*x}"
  DISPLAY="$DISP" setsid choom -n 1000 -- nice -n 19 chromium \
    --user-data-dir="$PROFILE" \
    --remote-debugging-address=127.0.0.1 --remote-debugging-port="$PORT" \
    --window-position=0,0 --window-size="$w,$h" \
    --no-first-run --no-default-browser-check --password-store=basic \
    --disable-features=Translate,MediaRouter --renderer-process-limit=2 \
    --blink-settings=imagesEnabled=false --autoplay-policy=user-gesture-required --mute-audio \
    --disk-cache-size=33554432 \
    "$url" </dev/null >"$RUN/chromium.log" 2>&1 &
  echo $! >"$RUN/chromium.pid"
  # Watchdog: kill this browser's session (and nothing else) if memory gets tight.
  cpid=$!
  setsid bash -c '
    while kill -0 '"$cpid"' 2>/dev/null; do
      a=$(awk "/^MemAvailable/ {print int(\$2/1024)}" /proc/meminfo)
      if (( a < '"$KILL_BELOW_MIB"' )); then
        echo "$(date -u +%FT%TZ) MemAvailable ${a} MiB: killed research chromium" >>"'"$RUN"'/watchdog.log"
        pkill -KILL -s '"$cpid"'; break
      fi
      sleep 2
    done' </dev/null >/dev/null 2>&1 &
  for _ in $(seq 1 60); do devtools_up && break; sleep 0.5; done
  devtools_up || { echo "DevTools did not come up; see $RUN/chromium.log" >&2; exit 6; }
  echo "started on $DISP, DevTools 127.0.0.1:$PORT; MemAvailable $(avail) MiB"
  ;;
stop)
  if mine; then
    python3 "$(dirname "$0")/pibrowse.py" close >/dev/null 2>&1 || true
    for _ in $(seq 1 20); do mine || break; sleep 0.5; done
    mine && kill_session TERM; sleep 1; mine && kill_session KILL
  fi
  [[ -s "$RUN/xvfb.pid" ]] && kill -TERM "$(<"$RUN/xvfb.pid")" 2>/dev/null || true
  [[ -s "$RUN/watchdog.log" ]] && cat "$RUN/watchdog.log"
  rm -rf "$PROFILE" "$RUN"
  echo "stopped; profile deleted; MemAvailable $(avail) MiB"
  ;;
status)
  mine && echo "chromium: running" || echo "chromium: not running"
  echo "MemAvailable $(avail) MiB"; uptime
  ;;
*) sed -n '2,12p' "$0" >&2; exit 1 ;;
esac

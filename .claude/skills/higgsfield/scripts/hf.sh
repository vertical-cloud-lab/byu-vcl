#!/usr/bin/env bash
# Higgsfield browser on the CubXL Pi: Xvfb + headed Chromium with the persistent profile.
#
#   ~/higgsfield/hf.sh start [URL]   preflight checks, then Xvfb :90 and Chromium (DevTools on 127.0.0.1:9222)
#   HF_PROFILE=~/.config/epic-chromium ~/higgsfield/hf.sh start URL
#                                    the same with another profile (the Epic sign-in for Unreal keeps its own);
#                                    stop and status find the running profile by themselves
#   ~/higgsfield/hf.sh stop          close Chromium cleanly (flushes cookies), then stop Xvfb
#   ~/higgsfield/hf.sh status        what is running, and memory
#   ~/higgsfield/hf.sh shot OUT.png  raw screenshot of the display (may show the account e-mail;
#                                    use shot.py --redact for anything that will be posted)
#
# Checked into byu-vcl as .claude/skills/higgsfield/scripts/hf.sh; the copy on the Pi is not
# version-controlled, so change it there and here together.
set -euo pipefail

HF_DIR="$HOME/higgsfield"
RUN="$HF_DIR/run"
PROFILE="${HF_PROFILE:-$HOME/.config/higgsfield-chromium}"
# Not :99. ~/ezrdp/x on this Pi drives the potentiostat PC's Remote Desktop session on :99, and
# sharing it would let Higgsfield's clicks land in EZware.
DISP="${HF_DISPLAY:-:90}"
GEOM="${HF_GEOMETRY:-1440x900}"
PORT=9222
# The Pi has 1 GB of RAM and boots with cgroup_disable=memory, so there is no MemoryMax cap.
MIN_AVAIL_MIB="${HF_MIN_AVAIL_MIB:-450}"

mkdir -p "$RUN"
# stop and status act on whichever profile start launched
if [[ "${1:-}" != "start" && -s "$RUN/chromium.profile" ]]; then PROFILE="$(<"$RUN/chromium.profile")"; fi

# alive PIDFILE NEEDLE: the recorded PID is running and its command line contains NEEDLE.
# Matching on the command line guards against a recycled PID.
alive() {
  local f="$1" needle="$2" pid
  [[ -s "$f" ]] || return 1
  pid=$(<"$f")
  [[ -r "/proc/$pid/cmdline" ]] || return 1
  tr '\0' ' ' <"/proc/$pid/cmdline" | grep -qF -- "$needle"
}

devtools_up() {
  curl -fsS --max-time 2 "http://127.0.0.1:$PORT/json/version" >/dev/null 2>&1
}

mem() { free -m | awk 'NR==2 {printf "mem: %s MiB available of %s MiB\n", $7, $2} NR==3 {printf "swap: %s MiB used of %s MiB\n", $3, $2}'; }

case "${1:-}" in
start)
  url="${2:-about:blank}"
  if pgrep -x xfreerdp3 >/dev/null; then
    echo "refusing: xfreerdp3 is running (the potentiostat PC's Remote Desktop is in use)" >&2; exit 2
  fi
  if alive "$RUN/chromium.pid" "--user-data-dir=$PROFILE"; then
    echo "already running: chromium pid $(<"$RUN/chromium.pid"), display $DISP"; exit 0
  fi
  avail=$(awk '/^MemAvailable/ {print int($2/1024)}' /proc/meminfo)
  if (( avail < MIN_AVAIL_MIB )); then
    echo "refusing: only ${avail} MiB available (need ${MIN_AVAIL_MIB})" >&2; exit 3
  fi
  if devtools_up; then
    echo "refusing: something else already serves DevTools on 127.0.0.1:$PORT" >&2; exit 4
  fi
  n="${DISP#:}"
  if ! alive "$RUN/xvfb.pid" "Xvfb $DISP"; then
    if [[ -e "/tmp/.X11-unix/X$n" || -e "/tmp/.X$n-lock" ]]; then
      echo "refusing: display $DISP exists and was not started by this script" >&2; exit 4
    fi
    setsid Xvfb "$DISP" -screen 0 "${GEOM}x24" -nolisten tcp </dev/null >"$RUN/xvfb.log" 2>&1 &
    echo $! >"$RUN/xvfb.pid"
    for _ in $(seq 1 50); do [[ -e "/tmp/.X11-unix/X$n" ]] && break; sleep 0.2; done
    [[ -e "/tmp/.X11-unix/X$n" ]] || { echo "Xvfb did not come up; see $RUN/xvfb.log" >&2; exit 5; }
  fi
  w="${GEOM%x*}"; h="${GEOM#*x}"
  mkdir -p "$PROFILE"; chmod 700 "$PROFILE"
  # choom -n 1000: if memory runs out, the OOM killer takes Chromium first, never deckcam or
  # tailscaled. Children inherit it. nice -n 10 keeps it behind anything the lab is running.
  # --password-store=basic: no keyring daemon here; a fixed store keeps the cookies readable
  # on the next launch, which is what keeps the session signed in.
  DISPLAY="$DISP" setsid choom -n 1000 -- nice -n 10 chromium \
    --user-data-dir="$PROFILE" \
    --remote-debugging-address=127.0.0.1 --remote-debugging-port="$PORT" \
    --window-position=0,0 --window-size="$w,$h" \
    --no-first-run --no-default-browser-check --password-store=basic \
    --disable-features=Translate,MediaRouter --renderer-process-limit=2 \
    --autoplay-policy=user-gesture-required \
    "$url" </dev/null >"$RUN/chromium.log" 2>&1 &
  echo $! >"$RUN/chromium.pid"
  echo "$PROFILE" >"$RUN/chromium.profile"
  for _ in $(seq 1 60); do devtools_up && break; sleep 0.5; done
  devtools_up || { echo "DevTools did not come up; see $RUN/chromium.log" >&2; exit 6; }
  echo "started: chromium pid $(<"$RUN/chromium.pid"), display $DISP ($GEOM), DevTools 127.0.0.1:$PORT"
  mem
  ;;
stop)
  if alive "$RUN/chromium.pid" "--user-data-dir=$PROFILE"; then
    pid=$(<"$RUN/chromium.pid")
    # Browser.close is a clean shutdown: it writes the cookie store, so the next launch is
    # still signed in. A SIGKILL can lose the last few minutes of cookies.
    python3 "$HF_DIR/cdp.py" close >/dev/null 2>&1 || kill -TERM "$pid" 2>/dev/null || true
    for _ in $(seq 1 40); do alive "$RUN/chromium.pid" "--user-data-dir=$PROFILE" || break; sleep 0.5; done
    if alive "$RUN/chromium.pid" "--user-data-dir=$PROFILE"; then
      kill -TERM "$pid" 2>/dev/null || true
      for _ in $(seq 1 20); do alive "$RUN/chromium.pid" "--user-data-dir=$PROFILE" || break; sleep 0.5; done
    fi
    if alive "$RUN/chromium.pid" "--user-data-dir=$PROFILE"; then
      echo "chromium did not exit cleanly; sending SIGKILL" >&2
      kill -KILL "$pid" 2>/dev/null || true
    fi
    echo "chromium stopped"
  else
    echo "chromium not running"
  fi
  rm -f "$RUN/chromium.pid" "$RUN/chromium.profile"
  if alive "$RUN/xvfb.pid" "Xvfb $DISP"; then
    kill -TERM "$(<"$RUN/xvfb.pid")" 2>/dev/null || true
    echo "Xvfb $DISP stopped"
  fi
  rm -f "$RUN/xvfb.pid"
  mem
  ;;
status)
  if alive "$RUN/chromium.pid" "--user-data-dir=$PROFILE"; then
    echo "chromium: running, pid $(<"$RUN/chromium.pid"), profile ${PROFILE##*/}"
  else
    echo "chromium: not running"
  fi
  if alive "$RUN/xvfb.pid" "Xvfb $DISP"; then echo "Xvfb $DISP: running"; else echo "Xvfb $DISP: not running"; fi
  pgrep -x xfreerdp3 >/dev/null && echo "xfreerdp3: RUNNING (potentiostat Remote Desktop in use)" || echo "xfreerdp3: not running"
  mem
  uptime
  ;;
shot)
  out="${2:?usage: hf.sh shot OUT.png}"
  DISPLAY="$DISP" import -window root "$out"
  echo "$out"
  ;;
*)
  sed -n '2,10p' "$0" >&2
  exit 1
  ;;
esac

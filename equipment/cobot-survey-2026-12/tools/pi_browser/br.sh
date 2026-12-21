#!/usr/bin/env bash
# Survey browser on this Pi: Xvfb :91 + headed Chromium, DevTools on 127.0.0.1:9223.
# Adapted from byu-vcl .claude/skills/higgsfield/scripts/hf.sh (PR 578, issue 55).
#   ~/survey-browser/br.sh start [URL] | stop | status | shot OUT.png
set -euo pipefail
D="$HOME/survey-browser"; RUN="$D/run"; PROFILE="${BR_PROFILE:-$HOME/.config/survey-chromium}"
DISP="${BR_DISPLAY:-:91}"; GEOM="${BR_GEOMETRY:-1440x900}"; PORT="${BR_PORT:-9223}"; MIN_AVAIL_MIB=800
mkdir -p "$RUN"
alive() { local f="$1" needle="$2" pid; [[ -s "$f" ]] || return 1; pid=$(<"$f"); [[ -r "/proc/$pid/cmdline" ]] || return 1; tr '\0' ' ' <"/proc/$pid/cmdline" | grep -qF -- "$needle"; }
devtools_up() { curl -fsS --max-time 2 "http://127.0.0.1:$PORT/json/version" >/dev/null 2>&1; }
mem() { free -m | awk 'NR==2 {printf "mem: %s MiB available of %s MiB\n", $7, $2}'; }
case "${1:-}" in
start)
  url="${2:-about:blank}"
  if alive "$RUN/chromium.pid" "--user-data-dir=$PROFILE"; then echo "already running"; exit 0; fi
  avail=$(awk '/^MemAvailable/ {print int($2/1024)}' /proc/meminfo)
  (( avail >= MIN_AVAIL_MIB )) || { echo "refusing: only ${avail} MiB available" >&2; exit 3; }
  devtools_up && { echo "refusing: something already serves DevTools on $PORT" >&2; exit 4; }
  n="${DISP#:}"
  if ! alive "$RUN/xvfb.pid" "Xvfb $DISP"; then
    if [[ -e "/tmp/.X11-unix/X$n" || -e "/tmp/.X$n-lock" ]]; then echo "refusing: display $DISP exists" >&2; exit 4; fi
    setsid Xvfb "$DISP" -screen 0 "${GEOM}x24" -nolisten tcp </dev/null >"$RUN/xvfb.log" 2>&1 &
    echo $! >"$RUN/xvfb.pid"
    for _ in $(seq 1 50); do [[ -e "/tmp/.X11-unix/X$n" ]] && break; sleep 0.2; done
  fi
  w="${GEOM%x*}"; h="${GEOM#*x}"
  mkdir -p "$PROFILE"; chmod 700 "$PROFILE"
  read -r -a EXTRA <<< "${BR_EXTRA:-}"
  DISPLAY="$DISP" LANG=en_US.UTF-8 setsid choom -n 1000 -- nice -n 10 chromium \
    --user-data-dir="$PROFILE" --remote-debugging-address=127.0.0.1 --remote-debugging-port="$PORT" \
    --window-position=0,0 --window-size="$w,$h" --lang=en-US \
    --no-first-run --no-default-browser-check --password-store=basic \
    --disable-features=Translate,MediaRouter --autoplay-policy=user-gesture-required "${EXTRA[@]}" \
    "$url" </dev/null >"$RUN/chromium.log" 2>&1 &
  echo $! >"$RUN/chromium.pid"
  for _ in $(seq 1 60); do devtools_up && break; sleep 0.5; done
  devtools_up || { echo "DevTools did not come up" >&2; exit 6; }
  echo "started: chromium on $DISP ($GEOM), DevTools 127.0.0.1:$PORT"; mem ;;
stop)
  if alive "$RUN/chromium.pid" "--user-data-dir=$PROFILE"; then
    pid=$(<"$RUN/chromium.pid")
    python3 "$D/cdp.py" close >/dev/null 2>&1 || kill -TERM "$pid" 2>/dev/null || true
    for _ in $(seq 1 40); do alive "$RUN/chromium.pid" "--user-data-dir=$PROFILE" || break; sleep 0.5; done
    alive "$RUN/chromium.pid" "--user-data-dir=$PROFILE" && kill -KILL "$pid" 2>/dev/null || true
    echo "chromium stopped"
  else echo "chromium not running"; fi
  rm -f "$RUN/chromium.pid"
  if alive "$RUN/xvfb.pid" "Xvfb $DISP"; then kill -TERM "$(<"$RUN/xvfb.pid")" 2>/dev/null || true; echo "Xvfb $DISP stopped"; fi
  rm -f "$RUN/xvfb.pid"; mem ;;
socks-start)
  # SOCKS exit through another lab Pi (arg: user@host). Only the browser's own traffic goes this way.
  if alive "$RUN/socks.pid" "-D 127.0.0.1:1081"; then echo "socks already up"; exit 0; fi
  setsid ssh -N -D 127.0.0.1:1081 -o BatchMode=yes -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 "${2:?user@host}" </dev/null >"$RUN/socks.log" 2>&1 &
  echo $! >"$RUN/socks.pid"; sleep 3
  alive "$RUN/socks.pid" "-D 127.0.0.1:1081" && echo "socks up on 127.0.0.1:1081" || { echo "socks failed"; exit 7; } ;;
socks-stop)
  if alive "$RUN/socks.pid" "-D 127.0.0.1:1081"; then kill -TERM "$(<"$RUN/socks.pid")"; echo "socks stopped"; else echo "socks not running"; fi
  rm -f "$RUN/socks.pid" ;;
status)
  alive "$RUN/chromium.pid" "--user-data-dir=$PROFILE" && echo "chromium: running" || echo "chromium: not running"
  alive "$RUN/xvfb.pid" "Xvfb $DISP" && echo "Xvfb $DISP: running" || echo "Xvfb $DISP: not running"
  mem; uptime ;;
shot)
  out="${2:?usage: br.sh shot OUT.png}"; DISPLAY="$DISP" import -window root "$out"; echo "$out" ;;
*) sed -n '2,4p' "$0" >&2; exit 1 ;;
esac

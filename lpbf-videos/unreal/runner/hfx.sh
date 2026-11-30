#!/usr/bin/env bash
# Runner-side shorthand for driving Higgsfield's Supercomputer chat in the browser on the CubXL Pi, through the
# higgsfield skill's own scripts there (~/higgsfield/: hf.sh, cdp.py, status.py, shot.py). Nothing new is installed
# on the Pi. Source it, then:
#
#   hfx start [URL]          hf.sh start (preflight checks, Xvfb :90, Chromium)
#   hfx stop                 hf.sh stop (clean shutdown, keeps the session)
#   hfx status               status.py: signed in or not, credits left
#   hfx url | text [N] | inputs | clickables [FILTER] | click SELECTOR [TEXT] | key KEYS...     cdp.py
#   hfx shot NAME            a redacted, cropped screenshot fetched to $HFX_SHOTS/NAME.png and removed from the Pi
#   hfx type                 types stdin into whatever has the keyboard focus (xdotool), without echoing it
#   hfx say 'text'           types one line of text into the focused field and presses Return
#   hfx js 'expression'      evaluates a JavaScript expression in the page and prints the result (read-only use)
#
# Secrets go through `hfx type` on stdin only, e.g.  printenv EPIC_PASSWORD | hfx type
# Every command is one ssh call, so it is slow by design: wait for the page between steps, as a person would.
HFX_PI="${CUBXL_PI_USERNAME:?}@${CUBXL_PI_HOSTNAME:?}"
HFX_SHOTS="${HFX_SHOTS:-/tmp/work/shots}"
HFX_SSH=(ssh -o BatchMode=yes -o ConnectTimeout=20 -o ServerAliveInterval=15)

hfx() {
  local cmd="${1:?hfx: which command?}"; shift
  case "$cmd" in
    start) "${HFX_SSH[@]}" "$HFX_PI" "~/higgsfield/hf.sh start $(printf '%q' "${1:-https://higgsfield.ai/}")" ;;
    stop) "${HFX_SSH[@]}" "$HFX_PI" '~/higgsfield/hf.sh stop' ;;
    hfstatus) "${HFX_SSH[@]}" "$HFX_PI" '~/higgsfield/hf.sh status' ;;
    status) "${HFX_SSH[@]}" "$HFX_PI" "python3 ~/higgsfield/status.py $*" ;;
    url | text | inputs | clickables | click | key | nav | box)
      local q=""
      for a in "$@"; do q+=" $(printf '%q' "$a")"; done
      "${HFX_SSH[@]}" "$HFX_PI" "python3 ~/higgsfield/cdp.py $cmd$q" ;;
    shot)
      local name="${1:?hfx shot NAME}" crop="${2:-1440x813+0+87}"
      mkdir -p "$HFX_SHOTS"
      "${HFX_SSH[@]}" "$HFX_PI" "python3 ~/higgsfield/shot.py /tmp/hfx_shot.png --crop $crop >/dev/null" &&
        scp -q -o BatchMode=yes "$HFX_PI:/tmp/hfx_shot.png" "$HFX_SHOTS/$name.png" &&
        "${HFX_SSH[@]}" "$HFX_PI" 'shred -u /tmp/hfx_shot.png 2>/dev/null || true' &&
        echo "$HFX_SHOTS/$name.png" ;;
    type) "${HFX_SSH[@]}" "$HFX_PI" 'DISPLAY=:90 xdotool type --delay 60 --file -' ;;
    say)
      printf '%s' "${1:?hfx say TEXT}" | "${HFX_SSH[@]}" "$HFX_PI" 'DISPLAY=:90 xdotool type --delay 35 --file - && sleep 0.4 && DISPLAY=:90 xdotool key Return' ;;
    js)
      printf '%s' "${1:?hfx js EXPRESSION}" | "${HFX_SSH[@]}" "$HFX_PI" 'python3 -c "
import sys, json
sys.path.insert(0, \"/home/\" + __import__(\"os\").environ[\"USER\"] + \"/higgsfield\")
from cdp import CDP, redact
v = CDP().eval(sys.stdin.read())
print(redact(v if isinstance(v, str) else json.dumps(v)))
"' ;;
    *) echo "hfx: unknown command $cmd" >&2; return 2 ;;
  esac
}

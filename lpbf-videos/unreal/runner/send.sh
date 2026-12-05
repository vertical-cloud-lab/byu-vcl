#!/usr/bin/env bash
# Sends one message to Higgsfield's agent in the rental's Supercomputer chat, and prints its reply.
#
#   send.sh 'one-line message' [WAIT_SECONDS=90] [REPLY_LINES=25]
#
# It opens the browser on the Pi, dismisses whatever promotion covers the page, opens the chat named by
# LPBF_CHAT (default "Unreal GPU Rental"), checks that the page really is a chat before typing (typed into the home
# page's box, a message starts a NEW chat with a new agent), types the message, waits for the agent's turn to end,
# prints the reply with links, long tokens and passwords masked, and closes the browser again.
#
# The browser is closed between messages on purpose. The CubXL Pi has 1 GB of RAM and a 1-minute hardware watchdog
# (systemd RuntimeWatchdogSec): on 2026-12-01, after 75 minutes with the long chat open, the Pi restarted itself.
# A message takes under a minute this way, and renders are followed over the results server (results.sh), which
# does not involve the Pi at all.
set -u
MSG="${1:?message}"; WAIT="${2:-90}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="${LPBF_REPO:-/home/runner/work/byu-vcl/byu-vcl}"
CHAT="${LPBF_CHAT:-Unreal GPU Rental}"
source "$REPO/lpbf-videos/unreal/runner/hfx.sh"
hfx start https://higgsfield.ai/supercomputer 2>&1 | tail -2
python3 -c "import time; time.sleep(9)"
for try in 1 2 3; do
  hfx key Escape >/dev/null 2>&1
  python3 -c "import time; time.sleep(1.2)"
  hfx click button "$CHAT" >/dev/null 2>&1
  python3 -c "import time; time.sleep(8)"
  ok="$(hfx js "JSON.stringify({chat: /\/supercomputer\/.+/.test(location.pathname), input: (() => { const e = document.querySelector('[contenteditable=\"true\"]'); return e ? Math.round(e.getBoundingClientRect().top) : -1; })()})" 2>/dev/null)"
  echo "page: $ok"
  if echo "$ok" | grep -q '"chat":true' && ! echo "$ok" | grep -q '"input":-1'; then break; fi
  if [[ "$try" == 3 ]]; then echo "send: could not open the chat; nothing typed"; hfx stop | tail -1; exit 1; fi
done
MARK="$(printf '%s' "$MSG" | cut -c1-40)"
hfx click '[contenteditable="true"]' >/dev/null 2>&1
hfx say "$MSG" >/dev/null 2>&1
echo "sent at $(date -u +%H:%M:%S)"
python3 "$HERE/agent_wait.py" "$WAIT" "$MARK" | tail -n "${3:-25}"
hfx stop 2>&1 | tail -1

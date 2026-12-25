#!/usr/bin/env bash
# Fetch YouTube 3WKcYYatWO4 (metadata, comments, automatic captions, audio, 720p video) through a lab Pi.
#
# Why a Pi: YouTube refuses player requests from GitHub's runners ("Sign in to confirm you're not a
# bot"), even though the watch page itself loads. The runner opens an SSH SOCKS tunnel to a Pi on the
# tailnet and yt-dlp goes out through it, so YouTube sees the lab's network (BYU, AS6510) instead of
# Microsoft's (AS8075). The Pi only relays: nothing is installed or written on it, and every file
# lands on the runner, where all the processing happens.
#
# On 2026-12-23 the only lab Pi online was the atomizer-room Zero 2 W (picam-ot2), which carries a
# live stream. Hence the read-only check first, the 1 MiB/s cap and one download at a time.
#
# Usage:  PI_USER=... PI_HOST=... OUT=/tmp/yt_dl bash fetch_via_pi.sh
#   PI_HOST is a tailnet name. Don't print it, commit it or post it.
# Needs:  yt-dlp[default] 2026.12.12 (pip; includes the yt-dlp-ejs challenge solver), node >= 20.
set -euo pipefail
: "${PI_USER:?set PI_USER}" "${PI_HOST:?set PI_HOST}"
OUT=${OUT:-/tmp/yt_dl}; RATE=${RATE:-1M}; PORT=${PORT:-1080}
URL="https://www.youtube.com/watch?v=3WKcYYatWO4"
mkdir -p "$OUT" && cd "$OUT"

# 1. Read-only look at the Pi before using it: load, memory, the stream service, Wi-Fi.
ssh -o BatchMode=yes -o ConnectTimeout=20 "$PI_USER@$PI_HOST" \
  'uptime; free -m | sed -n 2p; systemctl is-active device.service stream-watchdog.timer; tail -n +3 /proc/net/wireless'

# 2. The tunnel. Kill it by PID: a `pkill -f` on its command line also matches the shell running
#    this script, and kills that instead (it happened in this session).
ssh -N -D "127.0.0.1:$PORT" -o BatchMode=yes -o ExitOnForwardFailure=yes \
    -o ServerAliveInterval=30 -o ServerAliveCountMax=4 "$PI_USER@$PI_HOST" &
TUNNEL=$!
trap 'kill $TUNNEL 2>/dev/null || true' EXIT
for _ in $(seq 1 20); do ss -ltn | grep -q "127.0.0.1:$PORT " && break; sleep 1; done
echo "exit network via the Pi: $(curl -sS -m 30 --socks5-hostname 127.0.0.1:$PORT https://ipinfo.io/org)"

# 3. Downloads, one at a time, each capped.
Y=(yt-dlp --proxy "socks5h://127.0.0.1:$PORT" --js-runtimes node --no-playlist --limit-rate "$RATE"
   --retries 5 --fragment-retries 5 --no-progress)
"${Y[@]}" --skip-download --dump-json "$URL" > info.json
"${Y[@]}" --skip-download --write-auto-subs --sub-langs "en-orig,en" --sub-format json3 -o "%(id)s.%(ext)s" "$URL"
"${Y[@]}" --skip-download --write-auto-subs --sub-langs "en-orig" --sub-format vtt -o "%(id)s.%(ext)s" "$URL"
"${Y[@]}" -f 250 -o "%(id)s.f%(format_id)s.%(ext)s" "$URL"   # Opus audio, 63 kbps, 35 MB
"${Y[@]}" -f 247 -o "%(id)s.f%(format_id)s.%(ext)s" "$URL"   # VP9 video, 1280x720, 230 MB, no audio
"${Y[@]}" --skip-download --write-comments --no-write-info-json -o "%(id)s.%(ext)s" \
          --print-to-file "%(comments)j" comments.json "$URL"
sha256sum 3WKcYYatWO4.* comments.json

# 4. Afterwards, check the Pi's own workload is still healthy.
ssh -o BatchMode=yes "$PI_USER@$PI_HOST" \
  'cat /proc/loadavg; systemctl is-active device.service; systemctl show device.service -p NRestarts --value'

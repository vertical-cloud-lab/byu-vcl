#!/bin/bash
# Download YouTube videos through a lab Pi, because YouTube refuses player extraction from
# datacentre IPs ("Sign in to confirm you're not a bot" on GitHub runners).
#
# Nothing is installed on the Pi: an SSH SOCKS tunnel makes YouTube see the Pi's network
# (BYU, AS6510, for the CubXL Pi) while yt-dlp, node (its JS challenge solver) and ffmpeg run here.
# Rate-capped, because the Pi is on Wi-Fi and may be doing other work.
#
#   PI_USER="$CUBXL_PI_USERNAME" PI_HOST="$CUBXL_PI_HOSTNAME" ./fetch_youtube_via_pi.sh OUTDIR ID[:FORMATS] ...
#   e.g. ./fetch_youtube_via_pi.sh /tmp/yt meBXuTIPJQk:135,140 1RwJbhkCA58:137,140
#
# Writes ID.json (metadata incl. licence, chapters, description), ID.fNNN.* media, and English
# captions (ID.en.vtt = human-made if they exist; ID.en-orig.vtt = auto).
set -euo pipefail
OUT=$1; shift
mkdir -p "$OUT"
PORT=${SOCKS_PORT:-1080}
if ! curl -s --max-time 5 --socks5-hostname 127.0.0.1:$PORT https://www.youtube.com -o /dev/null; then
  ssh -f -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o BatchMode=yes \
      -D 127.0.0.1:$PORT "$PI_USER@$PI_HOST"
fi
Y=(yt-dlp --proxy socks5://127.0.0.1:$PORT --js-runtimes node)
for spec in "$@"; do
  id=${spec%%:*}; fmt=${spec#*:}; [ "$fmt" = "$spec" ] && fmt="bv*[height<=720]+ba"
  "${Y[@]}" --skip-download --dump-json "https://www.youtube.com/watch?v=$id" > "$OUT/$id.json"
  "${Y[@]}" --skip-download --write-subs --write-auto-subs --sub-langs "en,en-orig" --sub-format vtt \
     -o "$OUT/$id" "https://www.youtube.com/watch?v=$id" || true
  "${Y[@]}" --limit-rate 4M --no-progress -f "$fmt" -o "$OUT/%(id)s.f%(format_id)s.%(ext)s" \
     "https://www.youtube.com/watch?v=$id"
done
# Close the tunnel yourself when done (in a separate command):  pkill -f "ssh -f -N .* -D 127.0.0.1:$PORT"

#!/bin/bash
# Fetch the seven electrical shorts (and take 2's walk videos, for the camera poses) into $WORK (default /tmp/elec).
# YouTube refuses player extraction from CI runners, so yt-dlp goes through a lab Pi's network over an SSH SOCKS
# tunnel (nothing is installed on the Pi), capped at 2 MB/s. Open the tunnel first, e.g. through the CubXL Pi:
#   ssh -o ExitOnForwardFailure=yes -D 127.0.0.1:1080 -N -f "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME"
# Formats: 137 = 1080 x 1920 H.264 (the highest-bitrate progressive DASH stream), 140 = AAC audio for Whisper.
set -u
WORK=${WORK:-/tmp/elec}
Y="${YTDLP:-yt-dlp} --proxy socks5://127.0.0.1:1080 --js-runtimes node --limit-rate 2M --no-progress -q --no-warnings"
mkdir -p "$WORK/dl" "$WORK/walk"
cd "$WORK/dl"
for id in UXc_xKFjJfM BdAqLFg46QE tiKVW2-SjcM lg9oMclvZug HlfalkyseHk UZ6DOAEWNPg MBqK8GPwsic; do
  $Y --write-info-json --skip-download -o "$id" "https://youtu.be/$id" || echo "INFO FAIL $id"
  $Y -f 140 -o "$id.a.m4a" "https://youtu.be/$id" || echo "AUDIO FAIL $id"
  $Y -f 137 -o "$id.v.mp4" "https://youtu.be/$id" || echo "VIDEO FAIL $id"
  echo "done $id $(date -u +%H:%M:%S)"
done
cd "$WORK/walk"
for id in ThrgsDuzFO0 TAVhYo-cam0; do   # take 2: right hand (phone A), left hand (phone B)
  $Y -f 137 -o "$id.v.mp4" "https://youtu.be/$id" || echo "VIDEO FAIL $id"
  echo "done $id $(date -u +%H:%M:%S)"
done
echo ALL DONE

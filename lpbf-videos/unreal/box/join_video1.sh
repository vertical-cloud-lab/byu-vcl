#!/usr/bin/env bash
# Joins video 1's seven chapter renders into out/video1_build.mp4 with a 0.4 s cross-fade between chapters,
# exactly as video1_build.join() joins the stage-1 chapter clips.
#
#   bash join_video1.sh
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/common.sh"
python3 - "$OUT" "$BUNDLES" <<'PY'
import json, os, subprocess, sys
out, bundles = sys.argv[1:3]
chapters = ("intro", "kit", "chamber", "parts", "module", "process", "tray")
clips = [os.path.join(out, "video1_%s.mp4" % c) for c in chapters]
missing = [c for c in clips if not os.path.exists(c)]
if missing:
    sys.exit("join: missing " + ", ".join(missing))
scs = [json.load(open(os.path.join(bundles, "video1_%s" % c, "scene.json"))) for c in chapters]
fps = scs[0]["fps"]
secs = [s["n_frames"] / fps for s in scs]
fade = 0.4
cmd = ["ffmpeg", "-y", "-loglevel", "error"]
for c in clips:
    cmd += ["-i", c]
filt, prev, off = [], "[0:v]", 0.0
for k in range(1, len(clips)):
    off += secs[k - 1] - fade
    o = "[x%d]" % k
    filt.append("%s[%d:v]xfade=transition=fade:duration=%s:offset=%.3f%s" % (prev, k, fade, off, o))
    prev = o
dst = os.path.join(out, "video1_build.mp4")
cmd += ["-filter_complex", ";".join(filt), "-map", prev, "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
        "-pix_fmt", "yuv420p", "-r", str(fps), "-movflags", "+faststart", dst]
subprocess.run(cmd, check=True)
print("join: %s, %.1f s, %.1f MB" % (dst, sum(secs) - fade * (len(clips) - 1), os.path.getsize(dst) / 1e6))
PY

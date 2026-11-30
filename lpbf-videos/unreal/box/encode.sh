#!/usr/bin/env bash
# Turns a render's PNG frames into out/NAME<TAG>.mp4 (h264, yuv420p, the record's frame rate), or, for a stills
# job, into JPEGs under out/stills/. Says how many frames there are against how many the record has, and refuses
# to encode a video with a frame missing.
#
#   bash encode.sh NAME [--tag TAG] [--stills]
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/common.sh"
NAME="${1:?usage: encode.sh NAME [--tag TAG] [--stills]}"; shift
TAG="" STILLS=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --tag) TAG="$2"; shift 2 ;;
    --stills) STILLS=1; shift ;;
    *) echo "encode: unknown option $1"; exit 2 ;;
  esac
done
python3 - "$FRAMES/$NAME$TAG" "$BUNDLES/$NAME/scene.json" "$OUT" "$NAME$TAG" "$STILLS" <<'PY'
import json, os, re, subprocess, sys
d, scene, out, name, stills = sys.argv[1:6]
sc = json.load(open(scene))
frames = {}
for root, _, files in os.walk(d):
    for f in files:
        m = re.search(r"(\d+)\.png$", f)
        if m:
            frames[int(m.group(1))] = os.path.join(root, f)
print("encode: %d PNG frames in %s; the record has %d" % (len(frames), d, sc["n_frames"]))
if not frames:
    sys.exit(1)
if stills == "1":
    os.makedirs(os.path.join(out, "stills"), exist_ok=True)
    for n, p in sorted(frames.items()):
        dst = os.path.join(out, "stills", "%s_%05d.jpg" % (name, n))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-q:v", "2", dst], check=True)
        print("encode:", dst, os.path.getsize(dst) // 1024, "KB")
    sys.exit(0)
lo, hi = min(frames), max(frames)
missing = [n for n in range(lo, hi + 1) if n not in frames]
if missing:
    print("encode: MISSING frames, e.g. %s (%d in all): not encoding" % (missing[:8], len(missing)))
    sys.exit(1)
lst = os.path.join(out, name + ".txt")
with open(lst, "w") as fh:
    for n in range(lo, hi + 1):
        fh.write("file '%s'\nduration %.8f\n" % (frames[n], 1.0 / sc["fps"]))
mp4 = os.path.join(out, name + ".mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-vf", "fps=%d" % sc["fps"],
                "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4],
               check=True)
print("encode: %s, frames %d..%d, %.1f s, %.1f MB" % (mp4, lo, hi, (hi - lo + 1) / sc["fps"], os.path.getsize(mp4) / 1e6))
PY
# Only /outputs comes back from the rented computer; everything else on it is gone when it stops.
if [[ -d /outputs && -w /outputs ]]; then
  mkdir -p /outputs/lpbf
  cp -ru "$OUT"/. /outputs/lpbf/ 2>/dev/null || true
  echo "encode: copied to /outputs/lpbf ($(du -sh /outputs/lpbf | cut -f1))"
fi

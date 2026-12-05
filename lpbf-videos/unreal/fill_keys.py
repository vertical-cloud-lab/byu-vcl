#!/usr/bin/env python3
"""The weight (0 to 1) over time of the camera fill light (look.json, "fill"), from a scene's first Unreal render.

    python unreal/fill_keys.py SCENE.mp4 [FRAME_OFFSET N_FRAMES] > keys.json      [[frame, weight], ...]

Reads the render's mean brightness frame by frame (ffmpeg, a 96 x 54 grey copy): full weight where a frame came out
at 55 of 255 or darker, none at 100 or brighter, eased over a second, then reduced to a few linear keys (within
0.03). The keys of a scene go under look.json's fill.keys, cut to the shots that need them: a hard edge at a camera
cut cannot be seen, and a re-render that begins and ends on cuts splices into the first render exactly."""
import json, subprocess, sys
import numpy as np
video = sys.argv[1]
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", video, "-vf", "scale=96:54,format=gray", "-f", "rawvideo", "-"],
                     capture_output=True).stdout
d = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 54 * 96).mean(axis=1).astype(float)
if len(sys.argv) > 3:
    off, n = int(sys.argv[2]), int(sys.argv[3]); d = d[off:off + n]
LO, HI = 55.0, 100.0                      # mean brightness (0..255): at or below LO full fill, at or above HI none
w = np.clip((HI - d) / (HI - LO), 0.0, 1.0)
k = 31                                    # ease over about a second
pad = np.pad(w, (k // 2, k // 2), mode="edge")
w = np.convolve(pad, np.ones(k) / k, mode="valid")
w[w < 0.03] = 0.0
# piecewise-linear simplification (Douglas-Peucker, 0.03)
def simplify(lo, hi, keep):
    if hi - lo < 2: return
    x = np.arange(lo, hi + 1); line = w[lo] + (w[hi] - w[lo]) * (x - lo) / (hi - lo)
    e = np.abs(w[lo:hi + 1] - line); i = int(e.argmax())
    if e[i] > 0.03:
        keep.add(lo + i); simplify(lo, lo + i, keep); simplify(lo + i, hi, keep)
sys.setrecursionlimit(10000)
keep = {0, len(w) - 1}; simplify(0, len(w) - 1, keep)
keys = [[int(f), round(float(w[f]), 3)] for f in sorted(keep)]
on = [f for f in range(len(w)) if w[f] > 0]
sys.stderr.write("%s: %d frames, fill on for %d (%d..%d), %d keys, mean weight when on %.2f\n" % (
    video.split("/")[-1], len(w), len(on), on[0] if on else -1, on[-1] if on else -1, len(keys), float(w[on].mean()) if on else 0))
print(json.dumps(keys))

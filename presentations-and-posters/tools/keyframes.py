"""Key frames v2: shots -> settled representative -> optional 'slides only' filter -> merge builds."""
import json, sys
import numpy as np

npz, out = sys.argv[1], sys.argv[2]
CHANGE, MIN_DUR, MERGE, MAXMOT = (float(x) for x in sys.argv[3:7])  # MAXMOT: max median motion in shot (slides only), 99 = off
d = np.load(npz); F = d["frames"].astype(np.float32); T = d["t"]
B = F.reshape(len(F), 45, 2, 80, 2).mean(axis=(2, 4))
def mad(a, b): return float(np.abs(a - b).mean())
motion = np.zeros(len(B)); motion[1:] = np.abs(B[1:] - B[:-1]).mean(axis=(1, 2))
shots, start = [], 0
for i in range(1, len(B)):
    if mad(B[i], B[start]) > CHANGE:
        shots.append((start, i - 1)); start = i
shots.append((start, len(B) - 1))
keys = []
for s, e in shots:
    if (e - s + 1) / 2.0 < MIN_DUR:
        continue
    m = motion[s + 1:e + 1]
    if len(m) and np.median(m) > MAXMOT:
        continue
    best = None
    for i in range(e, s - 1, -1):
        nxt = motion[i + 1] if i + 1 <= e else 0
        if motion[i] < 2.0 and nxt < 2.0:
            best = i; break
    if best is None:
        best = s + int(np.argmin(motion[s:e + 1]))
    if keys and mad(B[best], B[keys[-1]["i"]]) < MERGE:
        keys[-1].update(i=int(best), t=float(T[best]), shot_end=float(T[e]))
        continue
    keys.append({"i": int(best), "t": float(T[best]), "shot_start": float(T[s]), "shot_end": float(T[e])})
json.dump(keys, open(out, "w"), indent=1)
print(npz, "shots", len(shots), "keys", len(keys))

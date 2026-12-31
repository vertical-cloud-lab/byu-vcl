"""Round-1 collision check: is the tool tip inside any obstacle at any frame?"""
from arm import CELL, keyframes, frames, fk

K = keyframes()
ts, q = frames(K)
tip_z = CELL["arm"]["tool"]["z"][0]
hits = []
for t, (a, b) in zip(ts, q):
    _, p2 = fk(a, b)
    for name, o in CELL["obstacles"].items():
        if o["top"] > tip_z and o["x"][0] <= p2[0] <= o["x"][1] and o["y"][0] <= p2[1] <= o["y"][1]:
            hits.append((t, name))
print(f"checked {len(ts)} frames at {CELL['fps']} fps")
print("PASS: no collisions" if not hits else f"FAIL: {len(hits)} frames, first {hits[0]}")

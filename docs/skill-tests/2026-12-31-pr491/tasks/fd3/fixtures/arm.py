"""Shared helpers: load the cell and the motion, and give joint angles and link positions per frame."""
import csv, json, math
import numpy as np

CELL = json.load(open("cell.json"))
A = CELL["arm"]
FPS = CELL["fps"]

def keyframes(path="motion.csv"):
    with open(path) as fh:
        return [(float(r["t_s"]), float(r["q1_deg"]), float(r["q2_deg"]), r["label"]) for r in csv.DictReader(fh)]

def frames(K):
    """Joint angles at every frame: linear interpolation in joint space between keyframes."""
    T = K[-1][0]
    ts = np.arange(int(round(T * FPS)) + 1) / FPS
    q = np.zeros((len(ts), 2))
    for i, t in enumerate(ts):
        for (t0, a0, b0, _), (t1, a1, b1, _) in zip(K, K[1:]):
            if t0 <= t <= t1:
                u = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
                q[i] = (a0 + (a1 - a0) * u, b0 + (b1 - b0) * u)
                break
    return ts, q

def fk(q1, q2):
    a, b = math.radians(q1), math.radians(q2)
    p1 = np.array([A["L1"] * math.cos(a), A["L1"] * math.sin(a)])
    p2 = p1 + np.array([A["L2"] * math.cos(a + b), A["L2"] * math.sin(a + b)])
    return p1, p2

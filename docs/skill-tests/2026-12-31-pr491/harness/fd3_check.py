"""Independent 3-D clearance check of a 2-link arm motion against the ORIGINAL fixture cell.
usage: fd3_check.py motion.csv   -> min clearance per (body, obstacle), and penetration intervals."""
import csv, json, math, sys
import numpy as np
cell = json.load(open("/tmp/evals/tasks/fd3/fixtures/cell.json"))
A = cell["arm"]; FPS = cell["fps"]
L1, L2, RL, RT = A["L1"], A["L2"], A["link_radius"], A["tool"]["radius"]
ZL, ZT = A["links_z"], A["tool"]["z"]
K = [(float(r["t_s"]), float(r["q1_deg"]), float(r["q2_deg"])) for r in csv.DictReader(open(sys.argv[1]))]
T = K[-1][0]; ts = np.arange(int(round(T * FPS)) + 1) / FPS
def q_at(t):
    for (t0, a0, b0), (t1, a1, b1) in zip(K, K[1:]):
        if t0 <= t <= t1:
            u = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
            return a0 + (a1 - a0) * u, b0 + (b1 - b0) * u
    return K[-1][1], K[-1][2]
def seg_rect_dist(p, q, x0, x1, y0, y1, n=40):
    # distance from segment pq to axis-aligned rectangle (0 if they intersect); sampled finely + exact point-rect
    best = 1e9
    for u in np.linspace(0, 1, n):
        x, y = p + (q - p) * u
        dx = max(x0 - x, 0, x - x1); dy = max(y0 - y, 0, y - y1)
        best = min(best, math.hypot(dx, dy))
    return best
res = {}
for t in ts:
    q1, q2 = q_at(t)
    a, b = math.radians(q1), math.radians(q2)
    p0 = np.zeros(2); p1 = np.array([L1 * math.cos(a), L1 * math.sin(a)])
    p2 = p1 + np.array([L2 * math.cos(a + b), L2 * math.sin(a + b)])
    for name, o in cell["obstacles"].items():
        x0, x1 = o["x"]; y0, y1 = o["y"]; top = o["top"]
        for body, (p, q, r, z) in {"link1": (p0, p1, RL, ZL), "link2": (p1, p2, RL, ZL), "tool": (p2, p2, RT, ZT)}.items():
            d2 = seg_rect_dist(p, q, x0, x1, y0, y1, n=2 if body == "tool" else 60)
            dh = d2 - r
            dz = max(0.0, z[0] - top)
            clr = math.hypot(max(dh, 0), dz) if dz > 0 else dh
            k = (body, name)
            if k not in res or clr < res[k][0]:
                res[k] = (clr, t)
            if clr < 0:
                res.setdefault(("pen", body, name), []).append(t)
print(f"frames: {len(ts)}, duration {T:.1f} s")
rows = sorted([(v[0], k, v[1]) for k, v in res.items() if k[0] != "pen"])
for clr, k, t in rows[:12]:
    print(f"  min clearance {clr:7.1f} mm  {k[0]:5s} vs {k[1]:18s} at t = {t:6.2f} s")
for k, v in res.items():
    if k[0] == "pen":
        v = sorted(v); spans = [[v[0], v[0]]]
        for t in v[1:]:
            if t - spans[-1][1] > 1.5 / FPS: spans.append([t, t])
            else: spans[-1][1] = t
        print(f"  PENETRATION {k[1]} vs {k[2]}: " + ", ".join(f"{a:.2f}-{b:.2f} s" for a, b in spans))

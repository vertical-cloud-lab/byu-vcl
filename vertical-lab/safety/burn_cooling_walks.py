"""Walks from each hot station to the burn-cooling point, on PR #318's floor (#463, fire-blanket-burn-kit.md).

The same rules as safety_render.walk_field (the Class D walks in notes/safety.md): a 100 mm grid over BOUNDS, every
machine in out/tray_plan.json's floor grown by 250 mm for a body (the MiR chargers are low and stepped round, so they
don't block), Dijkstra on 8 neighbours. Also: how far each spot of the floor is from the nearest machine that holds
powder, against NFPA 51B's and OSHA 1910.252's 35 ft for hot work. Pure numpy; nothing from the scene is imported.

    cd vertical-lab && python3 safety/burn_cooling_walks.py
"""
import heapq
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent          # vertical-lab/
GRID, BODY = 100.0, 250.0
BOUNDS = (-12500.0, 12500.0, -13000.0, 2500.0)       # safety_render.BOUNDS
WALK_M_S = 1.2                                        # a brisk walk (ours)
FT35 = 35 * 304.8                                     # NFPA 51B / OSHA 1910.252(a)(2)(vii)'s 35 ft, mm

# where a person stands at each hot station: safety.HAZARDS where it has one, the rest ours, at the working face
HOT = {
    "rePowder (the melt)": (-3500.0, -1950.0),
    "Shuttle 1 opening (tray F furnace and quench; tray C printers)": (0.0, -1650.0),
    "Shuttle 2 opening (tray I SnowPods; tray H reflow)": (3630.0, -1650.0),
    "Aconity MIDI": (6950.0, -1650.0),
    "MX-Lab DED": (3900.0, -6150.0),
    "Instron 68FM-100 hot chamber": (-6400.0, -6150.0),
    "EOS M 400-4 (scale-up)": (-9450.0, -9650.0),
    "Meltio cell (scale-up; its door side isn't modelled)": (9600.0, -8800.0),
}
# the burn-cooling point: the fume hood's Guardian G1902 (out/safety_other.json, its column at (450, -7300)), where a
# person stands at a hand spray on the column, in front of it
COOL = ("the fume hood's shower (a hand spray on its column)", (450.0, -6900.0))
# the machines that hold powder (the stations notes/safety.md gives a Class D unit, and the powder point)
POWDER = ["glovebox", "powder_point", "repowder", "sieve_cell", "vlm", "vlm2", "aconity", "packaging", "ded",
          "eos_m400"]


def grid():
    x0, x1, y0, y1 = BOUNDS
    nx, ny = int((x1 - x0) / GRID) + 1, int((y1 - y0) / GRID) + 1
    return np.meshgrid(x0 + np.arange(nx) * GRID, y0 + np.arange(ny) * GRID, indexing="ij")


def field(machines, src):
    """Walking distance (mm) from src to every cell, round the machines grown by BODY."""
    X, Y = grid()
    x0, y0 = BOUNDS[0], BOUNDS[2]
    block = np.zeros(X.shape, bool)
    for k, (a, b, c, d) in machines.items():
        if not k.startswith("charger"):
            block |= (X > a - BODY) & (X < b + BODY) & (Y > c - BODY) & (Y < d + BODY)
    dist = np.full(X.shape, np.inf)
    i, j = int(round((src[0] - x0) / GRID)), int(round((src[1] - y0) / GRID))
    block[i, j], dist[i, j] = False, 0.0
    pq = [(0.0, i, j)]
    nb = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142),
          (-1, -1, 1.4142)]
    while pq:
        dd, i, j = heapq.heappop(pq)
        if dd > dist[i, j]:
            continue
        for di, dj, w in nb:
            a, b = i + di, j + dj
            if 0 <= a < X.shape[0] and 0 <= b < X.shape[1] and not block[a, b] and dd + w * GRID < dist[a, b]:
                dist[a, b] = dd + w * GRID
                heapq.heappush(pq, (dist[a, b], a, b))
    return dist


def at(dist, p):
    """The walk to p; if p is inside a grown machine (the rePowder's rectangle takes in its floor plates), from the
    nearest free cell within 2 m, plus the straight line to it."""
    x0, y0 = BOUNDS[0], BOUNDS[2]
    i, j = int(round((p[0] - x0) / GRID)), int(round((p[1] - y0) / GRID))
    best = dist[i, j]
    if not np.isfinite(best):
        for di in range(-20, 21):
            for dj in range(-20, 21):
                a, b = i + di, j + dj
                if 0 <= a < dist.shape[0] and 0 <= b < dist.shape[1] and np.isfinite(dist[a, b]):
                    best = min(best, dist[a, b] + math.hypot(di, dj) * GRID)
    return float(best)


def gap(p, r):
    """Straight-line distance (mm) from point p to rectangle r = (x0, x1, y0, y1)."""
    return math.hypot(max(r[0] - p[0], 0.0, p[0] - r[1]), max(r[2] - p[1], 0.0, p[1] - r[3]))


def main(plan=HERE / "out" / "tray_plan.json"):
    m = json.loads(Path(plan).read_text())["floor"]["machines"]
    name, c = COOL
    d = field(m, c)
    print(f"walks to the burn-cooling point, {name}, at {c}")
    print("station\twalk m\twalk ft\ts at 1.2 m/s\tstraight m")
    for k, p in HOT.items():
        w = at(d, p)
        print(f"{k}\t{w / 1000:.1f}\t{w / 304.8:.0f}\t{w / 1000 / WALK_M_S:.0f}\t{math.dist(p, c) / 1000:.1f}")
    print("\nstraight line from the cooling point to each machine that holds powder, m")
    print("\t".join(f"{k} {gap(c, m[k]) / 1000:.1f}" for k in POWDER if k in m))
    X, Y = grid()
    round11 = [k for k in POWDER if k != "eos_m400"]
    for label, keys in (("with the EOS M 400-4", POWDER), ("round 11 (no EOS)", round11)):
        near = np.full(X.shape, np.inf)
        for k in keys:
            a, b, c0, d0 = m[k]
            dx = np.maximum(np.maximum(a - X, 0.0), X - b)
            dy = np.maximum(np.maximum(c0 - Y, 0.0), Y - d0)
            near = np.minimum(near, np.hypot(dx, dy))
        far = near >= FT35
        print(f"\n{label}: the farthest spot from every powder machine is {near.max() / 1000:.1f} m away, at "
              f"({X.flat[near.argmax()]:.0f}, {Y.flat[near.argmax()]:.0f}); floor 35 ft from all of them: "
              f"{far.sum() * GRID * GRID / 1e6:.1f} m2")


if __name__ == "__main__":
    main(*sys.argv[1:])

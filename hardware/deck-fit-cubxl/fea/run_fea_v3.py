#!/usr/bin/env python3
"""Linear-elastic FEA (gmsh tet10 + CalculiX) of the v3 key's latch arm and side spring.

  arm      push the +x barb in at its root-side end (where the slot's edge touches first) by the
           tip's full deflection in a 10.5 mm slot -> arm stiffness at the barb, peak strain. The
           same load case as the capper v2 FEA of the v2_1 key (7.4 N/mm per arm, 1.35 % at 0.75 mm),
           so the two compare directly.
  spring   push the side spring's bump in by its interference in a 10.5 mm slot -> spring force,
           peak strain.

PLA, E = 2600 MPa, nu = 0.35 (as the capper v2 FEA; forces scale with E, strains don't). Writes
fea_v3_results.json next to this file.

    python fea/run_fea_v3.py        (needs cadquery, gmsh, numpy; ccx on PATH)
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cad"))
sys.path.insert(0, HERE)
import cadquery as cq  # noqa: E402

import build_v3 as B  # noqa: E402
import ccxrun  # noqa: E402

E = 2600.0
OUT = os.path.join("/tmp", "fea_v3_runs")
os.makedirs(OUT, exist_ok=True)
p = B.P
res = {"E_MPa": E, "nu": 0.35, "mesh_mm": 0.45}
step = os.path.join(OUT, "key_v3.step")
cq.exporters.export(B.build_key_v3(p, nub=None), step)   # bare key: no nub or engraving
ln = B.latch_numbers(p)
res["latch_geometry"] = ln

def frd_fields(name):
    """Node coordinates (from the .inp), displacement and strain tensors (from the .frd) of a run."""
    import numpy as np
    xyz = {}
    with open(os.path.join(OUT, name + ".inp")) as fh:
        assert fh.readline().startswith("*NODE")
        for line in fh:
            if line.startswith("*"):
                break
            t_, x, y, z = line.split(",")
            xyz[int(t_)] = np.array([float(x), float(y), float(z)])
    blocks, cur = {}, None
    for line in open(os.path.join(OUT, name + ".frd")).read().splitlines():
        if line.startswith(" -4"):
            cur = line.split()[1]
            blocks[cur] = {}
        elif line.startswith(" -1") and cur:
            nid = int(line[3:13])
            blocks[cur][nid] = [float(line[13 + 12 * i:25 + 12 * i]) for i in range((len(line) - 13) // 12)]
        elif line.startswith(" -3"):
            cur = None
    return xyz, blocks.get("DISP", {}), blocks.get("TOSTRAIN", {}), blocks.get("STRESS", {})


def region_peaks(name, pred):
    """Peak first principal strain (%) and von Mises stress (MPa) over the nodes where pred(xyz)."""
    import numpy as np
    xyz, U, Ee, S = frd_fields(name)
    best_e, best_s, at = 0.0, 0.0, None
    for nid, e in Ee.items():
        q = xyz[nid]
        if not pred(q):
            continue
        ex, ey, ez, exy, eyz, ezx = e[:6]
        e1 = np.linalg.eigvalsh(np.array([[ex, exy, ezx], [exy, ey, eyz], [ezx, eyz, ez]]))[-1]
        sx, sy, sz, sxy, syz, szx = S[nid][:6]
        vm = math.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * (sxy ** 2 + syz ** 2 + szx ** 2))
        if e1 > best_e:
            best_e, at = e1, q.round(2).tolist()
        best_s = max(best_s, vm)
    return 100 * best_e, best_s, at, xyz, U


which = sys.argv[1:] or ["arm", "spring"]
if "arm" in which:
    tip = p["arm_out"] + p["barb_u"]
    y0 = p["barb_y"][0]

    def on_barb(q):
        return q[0] >= tip - 0.03 and y0 <= q[1] <= y0 + 0.6

    def fixed(q):
        return q[2] >= p["pill_bottom"] + 0.5 and abs(q[0]) < 3.8   # the pill held, not the spring beam

    d = ln["tip_deflection"]
    r = ccxrun.run(step, "arm", fixed, on_barb, disp=(-d, None, None), E=E, size=res["mesh_mm"], workdir=OUT)
    k = abs(r["RF"][0]) / d
    # the arm's root (the load point itself is a singular corner, as in the v2 run)
    ao, at_ = p["arm_out"], p["arm_t"]
    e_root, s_root, where, xyz, U = region_peaks(
        "arm", lambda q: q[1] <= p["arm_y"][0] + 3.0 and q[0] >= ao - at_ - p["arm_root_fillet"] - 0.05
        and q[2] <= p["arm_top"] + 0.01)
    # how far the arm's top inner edge moves in, and its closest approach to the 45-degree chamfer
    hx, rb = p["pill_w"] / 2, p["pill_bottom"]
    gap = min((rb - (hx - (q[0] + U[n][0]))) - (q[2] + U[n][2]) for n, q in xyz.items()
              if abs(q[0] - (ao - at_)) < 0.02 and abs(q[2] - p["arm_top"]) < 0.02 and q[1] > p["arm_y"][0] + 1)
    tip_in = max(-U[n][0] for n, q in xyz.items() if q[0] > 0 and q[1] > p["arm_y"][1] - 0.3 and q[2] <= p["arm_top"] + 0.01)
    res["arm"] = dict(deflection_mm=d, F_N=abs(r["RF"][0]), k_N_per_mm=k,
                      root_peak_strain_pct=e_root, root_peak_vm_MPa=s_root, root_peak_at=where,
                      load_point_peak_strain_pct=100 * r["e1_max"], arm_free_end_inward_mm=tip_in,
                      min_vertical_gap_arm_top_to_chamfer_mm=gap, n_nodes=r["n_nodes"])
    print("arm", json.dumps(res["arm"], indent=1), flush=True)

if "spring" in which:
    hx = p["pill_w"] / 2
    bh = p["bump_h"]
    by0, by1 = p["bump_y"]
    gx0, gx1 = p["spring_gap_x"]
    sy0, sy1 = p["spring_y"]

    def on_bump(q):
        return q[0] >= hx + bh - 0.03 and by0 + 0.3 <= q[1] <= by1 - 0.3

    def fixed(q):
        return q[0] <= gx0 - 0.05 or abs(q[1]) >= sy1 + 0.2

    # seated: the pill pushed against the far wall (0.05 mm), the bump in by bump_h - 0.10 in a 10.5 slot
    d = bh - (p["slot_w"] - p["pill_w"])
    r = ccxrun.run(step, "spring", fixed, on_bump, disp=(-d, None, None), E=E, size=res["mesh_mm"], workdir=OUT)
    k = abs(r["RF"][0]) / d
    # away from the bump's loaded nodes: the beam's ends, where it bends most
    e_end, s_end, where, _, _ = region_peaks("spring", lambda q: q[0] >= gx1 - 0.05 and abs(q[1]) >= by1 + 0.5)
    res["spring"] = dict(deflection_mm=d, F_N=abs(r["RF"][0]), k_N_per_mm=k,
                         beam_peak_strain_pct=e_end, beam_peak_vm_MPa=s_end, beam_peak_at=where,
                         load_point_peak_strain_pct=100 * r["e1_max"], n_nodes=r["n_nodes"])
    print("spring", json.dumps(res["spring"], indent=1), flush=True)

f = os.path.join(HERE, "fea_v3_results.json")
old = json.load(open(f)) if os.path.exists(f) else {}
old.update(res)
json.dump(old, open(f, "w"), indent=1)

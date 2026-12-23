"""Every network node mapped to its station in the vertical lab model (byu-vcl PR 318) and to the DAL equipment
that runs it today; the DAG and the floor plan side by side.

    python -m twin.parts6.stations          # out/parts6/stations.md, out/parts6/fig/dag_floor_<part>.png

The floor plan is PR 318's measured plan (``vertical-lab/out/tray_plan.json`` key ``floor.machines``: x0, x1, y0, y1
in mm, x east along the aisle, y north) at PR 318's head ``fe6dc11d``, read only; the rectangles are copied below so
the figure doesn't need that branch. Instruments that live on Kardex trays (the doser, the press, the Mastersizer,
the furnace, the zwickiLine, the desktop LPBF slot) have no floor position of their own: a tray is brought to its
Shuttle's opening, so they are drawn at Shuttle 1 (``vlm``) or Shuttle 2 (``vlm2``). Nodes with no station in PR 318
(oxygen, HIP, density as such, fatigue, cryogenic tests, thermal properties, CT, the part's acceptance rig and its
qualification) are drawn as outside services.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

from twin.parts6 import dagfig as D  # noqa: E402
from twin.parts6 import network as N  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "out" / "parts6"
OUT_X = Path(__file__).resolve().parents[2] / "out" / "parts6-beyond"     # the next wave (issue 588)
PR318 = "fe6dc11d"
ROOM = (-12900, 12900, -12900, 3867)          # point_of_use_batch.py WALL_W, WALL_E, WALL_S, WALL_N (PR 318)
FLOOR = {   # PR 318 out/tray_plan.json floor.machines at fe6dc11d: [x0, x1, y0, y1] mm
    "glovebox": [-7702, -6898, -1162, 1143], "repowder": [-4945, -2045, -3160, -700],
    "aconity": [5714, 8186, -1562, -328], "packaging": [9006, 11094, -1612, -859],
    "instron_floor": [-7187, -5613, -7291, -6238], "instron_small": [-4540, -4060, -6873, -6238],
    "fumehood": [890, 2110, -7197, -6238], "ded": [3238, 4561, -7015, -6238], "wire_edm": [5540, 7660, -8782, -6238],
    "eos_m400": [-11540, -7360, -11506, -9763], "meltio_cell": [7425, 11779, -12415, -8985],
    "sieve_cell": [-2530, -1435, -1577, -947], "machining": [-5055, 357, -11492, -8426],
    "icpms": [11980, 12802, -2710, 1597], "bn_station": [7706, 8719, -8945, -6620],
    "powder_point": [-6215, -4510, -1220, 483], "vlm": [-1415, 1415, -1562, 1562], "vlm2": [2215, 5045, -1562, 1562],
}
LABEL = {"glovebox": "glovebox", "repowder": "rePOWDER\natomizer", "aconity": "Aconity MIDI", "packaging": "packaging",
         "instron_floor": "Instron 68FM-100\n+ chamber", "instron_small": "Instron\n68SC-2", "fumehood": "fume hood",
         "ded": "MX-Lab DED", "wire_edm": "wire EDM", "eos_m400": "EOS M 400-4", "meltio_cell": "Meltio cell",
         "sieve_cell": "sieve cell", "machining": "machining cell", "icpms": "ICP-MS", "bn_station": "BN coating",
         "powder_point": "powder point", "vlm": "Shuttle 1\n(trays B, D, E, F)",
         "vlm2": "Shuttle 2\n(trays I, K, L, M)"}

# node -> (vertical lab stations in PR 318 [floor key, what], DAL equipment today, the twin's roles booked)
MAP = {
    "calphad": ([], "BYU's supercomputer (ORC) and pycalphad / Thermo-Calc", ["hpc"],
                "software only (PR 318 has no station; longform.py lists it as software)"),
    "atomize": ([("vlm", "tray B: doser carousel and vacuum press"), ("repowder", "AMAZEMET rePOWDER"),
                 ("bn_station", "crucible BN coating")],
                "the powder doser (vertical-cloud-lab/powder-doser); no press (Al cups with press-fit plugs); the "
                "rePOWDER (down since Nov 13, collection cup)", ["doser", "atomizer"], ""),
    "sieve": ([("sieve_cell", "Retsch AS 200 sieve cell with wash"), ("vlm", "tray E: Mastersizer")],
              "63 and 250 um sieves (a 45 um Al set recommended, DAL issue 234); PSD by SEM; oxygen sent out (Utah's "
              "LECO or a commercial lab)", ["sieve", "psd", "nsl"], "oxygen: no station in PR 318"),
    "print": ([("vlm2", "tray I: desktop LPBF slot (FT-1)"), ("aconity", "Aconity MIDI (the in-house LPBF)"),
               ("wire_edm", "wire EDM off the plate"), ("vlm2", "tray K: VHX (density, defects)")],
              "FT-1 (DAL PR 294; coupons planned late Jan 2027); Utah's Aconity MIDI core facility",
              ["ft1", "edm", "density", "prep"], "Archimedes density: no station (PR 318 maps density to the VHX)"),
    "heat": ([("vlm", "tray F: furnace and quench tank"), ("vlm2", "tray L: micro-Vickers")],
             "no furnace of DAL's own; HIP outside", ["furnace", "hip", "hardness"], "HIP: no station in PR 318"),
    "tensile": ([("machining", "bars machined"), ("vlm2", "tray L: zwickiLine Z5.0"),
                 ("instron_floor", "Instron 68FM-100")],
                "Utah's Instron 5969 (50 kN); a 20 kip frame at BYU (issue 256)", ["shop", "tensile"], ""),
    "fatigue": ([], "none (an outside lab)", ["fatigue"], "fatigue: no station in PR 318"),
    "cryo": ([("instron_floor", "3119-608 chamber: -150 C, not 77 K")], "none (DAL issue 254: LN2 bath at 77 K)",
             ["cryo"], "77 K: no station (the chamber stops at -150 C)"),
    "thermal": ([("instron_floor", "3119-608 chamber: hot tensile")], "none", ["tensile_hot", "lfa"],
                "conductivity: no station in PR 318"),
    "accept": ([("vlm2", "tray I: FT-1 piece"), ("wire_edm", "off the plate"), ("vlm", "tray F: heat")],
               "FT-1; Utah Nanofab's Xradia CT", ["ft1", "edm", "furnace", "hip", "ct", "accept_rig"],
               "CT and the acceptance rig: no station in PR 318"),
    "qual": ([("packaging", "pack and ship to the test house")], "none (outside test houses)", ["qual_ext"],
             "qualification tests: outside"),
    # the next wave's own nodes (issue 588)
    "holes": ([("vlm2", "tray K: VHX (hole openings at the surface)"), ("wire_edm", "the tip off the plate")],
              "Utah Nanofab's Xradia CT (all 342 holes and the 19 bores in 3D)", ["ct"], "CT: no station in PR 318"),
    "oxid": ([("vlm", "tray F: furnace (a 500 h exposure would hold it a month)")],
             "none (a box furnace and a balance, or an outside lab)", ["oxid"],
             "a long-exposure furnace: no station (tray F is for heat treatment)"),
    "reuse": ([("sieve_cell", "re-sieve between builds"), ("glovebox", "powder kept under argon")],
              "63 and 250 um sieves; oxygen sent out (inert-gas fusion, outside)", ["nsl"],
              "oxygen: no station in PR 318"),
    "strut": ([("vlm2", "tray K: VHX (strut diameters at the surface)"), ("wire_edm", "the coupons off the plate")],
              "Utah Nanofab's Xradia CT; SEM for strut surfaces", ["ct"], "CT: no station in PR 318"),
    "lat_fat": ([("instron_floor", "Instron 68FM-100: static compression only")],
                "none (an outside fatigue lab)", ["lat_fat"], "fatigue: no station in PR 318"),
    "creep": ([], "none (an outside creep lab)", ["creep"], "rupture frames: no station in PR 318"),
    "wall": ([("vlm2", "tray K: VHX (wall sections)"), ("wire_edm", "rings off the plate")],
             "Utah Nanofab's Xradia CT; a micrometer", ["ct"], "CT: no station in PR 318"),
    "burst": ([], "none (an outside hydrostatic rig)", ["burst"], "burst rig: no station in PR 318"),
    "envelope": ([("vlm2", "tray K: VHX 3D profile (small fields only)")],
                 "none (thread 3 puts the optical 3D scan at BYU: a scanner DAL does not have yet)", ["ct"],
                 "3D scanner: no station in PR 318"),
    "hydraulic": ([], "computed from the measured struts (the flow loop is thread 3's, outside)", [],
                  "flow loop: outside"),
}

STAGE_OF = {}
for _p in N.PARTS.values():
    for _n in N.build(_p):
        STAGE_OF[_n.key] = _n.stage


SHORT = {"holes": "CT of the\nholes, bores\n(outside)", "oxid": "oxidation\nfurnace,\n500 h", "reuse": "oxygen\nafter reuse\n(outside)",
         "strut": "CT of the\nstruts\n(outside)", "lat_fat": "lattice\nfatigue\n(outside)",
         "creep": "rupture\nframes\n(outside)", "wall": "CT of the\nwalls\n(outside)",
         "burst": "burst rig\n(outside)", "envelope": "3D scanner\n(BYU, not\nyet owned)",
         "hydraulic": "flow loop\n(outside;\ncomputed)",
         "calphad": "CALPHAD\nBYU HPC\n(software only)", "sieve": "oxygen\n(NSL or a LECO)",
         "print": "Archimedes\ndensity (PR 318\nuses the VHX)", "heat": "HIP\n(outside)",
         "fatigue": "fatigue lab\n(outside)", "cryo": "77 K tensile\n(chamber stops\nat -150 C)",
         "thermal": "conductivity\n(laser flash,\noutside)", "accept": "CT and the\nacceptance rig\n(outside)",
         "qual": "qualification\ntest house\n(outside)"}


def table(wave="aerospace") -> str:
    keys = None
    if wave != "aerospace":                  # only the nodes the wave's networks use, base nodes first
        used = {n.key for p in N.wave_parts(wave).values() for n in N.build(p)}
        keys = [k for k in MAP if k in used]
    L = ["# Network nodes, vertical lab stations and DAL equipment\n",
         f"Vertical lab stations from PR 318 (`claude/issue-303-20261103-1736` at `{PR318}`, read only); DAL "
         "equipment from DAL's records (PR 294 at `169c14b`, `atomizer-runs/runs.csv` at `8320f13`, PR 481, PR 263, "
         "issues 234, 254 and 256). The twin's roles are what `engine.Run` books on round 6's facility.\n",
         "| Node | Vertical lab station (PR 318) | DAL equipment today | Twin roles booked | Gap |",
         "|---|---|---|---|---|"]
    for k, (vl, dal, roles, gap) in MAP.items():
        if keys is not None and k not in keys:
            continue
        v = "; ".join(f"`{s}` ({w})" for s, w in vl) or "none"
        L.append(f"| `{k}` | {v} | {dal} | {', '.join(f'`{r}`' for r in roles)} | {gap or '-'} |")
    if wave != "aerospace":
        L += ["\nWhich part uses which of the wave's own nodes: " + "; ".join(
            f"{p.id}: " + ", ".join(f"`{n.key}`" for n in p.xnodes) for p in N.wave_parts(wave).values()) + "."]
    parts = [p for p in N.wave_parts(wave).values() if (p.extra or {}).get("qual_rows")]
    if parts:
        L += ["\n## Thread 3's qualification rows: who runs them\n",
              ("From DAL `qualification/test_matrix.csv` (thread 3; the commit read is in `sources/sources.json`), "
               "column `byu_or_outside`. PR 318's vertical lab has no station for the part-level rigs (proof and "
               "burst, vibration, thermal vacuum, the RF range, hot fire, engine tests), so the twin books none of "
               "these rows on a station: each runs as its own days and dollars after the FT-1 first article, except "
               "G1's powder lots, which the twin's atomizer makes.\n") if wave == "aerospace" else
              ("From DAL `qualification/cross-field/test_matrix.csv` (thread 3 of the next wave, DAL issue 638; the "
               "commit read is in `sources/sources.json`), column `byu_or_outside`. PR 318's vertical lab has no "
               "station for the part-level rigs (combustion rigs, ASTM F2077 frames, flow loops, burst rigs, test "
               "engines and reactors), so the twin books none of these rows on a station: each runs as its own days "
               "and dollars after the FT-1 first article, except G1's powder lots, which the twin's atomizer "
               "makes.\n"),
              "| Part | rows | BYU | BYU + outside | outside | rows BYU runs alone |", "|---|---|---|---|---|---|"]
        for p in parts:
            q = p.extra["qual_rows"]
            n = {w: sum(1 for r in q if r["where"] == w) for w in ("BYU", "BYU+outside", "outside")}
            byu = "; ".join(f"{r['id']} {r['test'].split('(')[0].split(':')[0].strip()[:48]}" for r in q
                            if r["where"] == "BYU") or "-"
            L.append(f"| {p.id} | {len(q)} | {n['BYU']} | {n['BYU+outside']} | {n['outside']} | {byu} |")
    return "\n".join(L) + "\n"


def draw_floor(ax, highlight=None, alpha_other=1.0):
    x0, x1, y0, y1 = ROOM
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#fafafa", ec="#455a64", lw=1.6))
    ax.add_patch(Rectangle((-10200, -5400), 20400, 3000, fc="#eceff1", ec="none"))
    ax.text(0, -3900, "aisle (MiR250 + UR arms)", ha="center", va="center", fontsize=8, color="#78909c")
    for k, (a, b, c, d) in FLOOR.items():
        on = highlight is None or k in highlight
        fc = highlight.get(k, "#cfd8dc") if highlight else "#cfd8dc"
        ax.add_patch(Rectangle((a, c), b - a, d - c, fc=fc if on else "#eceff1", ec="#546e7a", lw=0.8,
                               alpha=1.0 if on else alpha_other))
        ax.text((a + b) / 2, (c + d) / 2, LABEL.get(k, k), ha="center", va="center", fontsize=6.3,
                color="#263238" if on else "#90a4ae")
    ax.set_xlim(x0 - 300, x1 + 300)
    ax.set_ylim(y0 - 4200, y1 + 300)
    ax.set_aspect("equal")
    ax.axis("off")


def centre(k):
    a, b, c, d = FLOOR[k]
    return (a + b) / 2, (c + d) / 2


def side_by_side(part, path):
    nodes = N.build(part)
    fig = plt.figure(figsize=(27, 10.5))
    axL = fig.add_axes((0.0, 0.03, 0.56, 0.9))
    axR = fig.add_axes((0.565, 0.03, 0.43, 0.9))
    D.draw(part, ax=axL, title=False)
    pos, _ = D.layout(nodes)
    hl = {}
    for n in nodes:
        for s, _ in MAP[n.key][0]:
            hl.setdefault(s, D.FILL[n.stage])
    draw_floor(axR, highlight=hl, alpha_other=0.5)
    # outside services and gaps, below the plan
    idx = {n.key: i for i, n in enumerate(nodes)}
    outside = [n for n in nodes if not MAP[n.key][0] or MAP[n.key][3]]
    ox0, oy = ROOM[0] + 200, ROOM[2] - 2300
    w = (ROOM[1] - ROOM[0] - 400) / max(len(outside), 1)
    obox = {}
    for i, n in enumerate(outside):
        x = ox0 + i * w
        axR.add_patch(FancyBboxPatch((x + 80, oy - 1500), w - 160, 2600, boxstyle="round,pad=40,rounding_size=200",
                                     fc=D.FILL[n.stage], ec=D.COLOR[n.stage], lw=1.0, ls=(0, (3, 2))))
        label = SHORT.get(n.key, "outside")
        if n.key == "thermal" and part.family == "hot":      # P1 and P3: hot tensile, not conductivity
            label = "hot tensile\n(" + ("538 C" if part.id == "P1-injector" else "650, 870 C") + ",\noutside)"
        if n.key == "fatigue" and part.id == "P3-fuelnozzle":
            label = "fatigue lab,\n650 C\n(outside)"
        axR.text(x + w / 2, oy - 350, label, ha="center", va="center", fontsize=6.6, color="#37474f")
        obox[n.key] = (x + w / 2, oy + 700)
    axR.text(ROOM[0] + 100, oy + 1500, "outside services and gaps (no station in PR 318)", fontsize=8,
             color="#546e7a", style="italic")
    axR.set_title(f"The vertical lab's floor (PR 318 at {PR318}; 25.8 x 16.8 m)", fontsize=11, fontweight="bold")
    # numbered badges: node i's color and number on every station it uses (and on its outside box)
    count = {}
    for n in nodes:
        spots = [s for s, _ in MAP[n.key][0]]
        for st in dict.fromkeys(spots):
            k = count.get(st, 0)
            count[st] = k + 1
            a_, b_, c_, d_ = FLOOR[st]
            x = a_ + 330 + 620 * (k % 4)
            y = d_ - 330 - 620 * (k // 4)
            axR.add_patch(plt.Circle((x, y), 270, fc=D.COLOR[n.stage], ec="white", lw=0.8, zorder=5))
            axR.text(x, y, str(idx[n.key]), ha="center", va="center", fontsize=7.5, color="white",
                     fontweight="bold", zorder=6)
        if n.key in obox:
            x, y = obox[n.key]
            axR.add_patch(plt.Circle((x, y), 300, fc=D.COLOR[n.stage], ec="white", lw=0.8, zorder=5))
            axR.text(x, y, str(idx[n.key]), ha="center", va="center", fontsize=8, color="white", fontweight="bold",
                     zorder=6)
    fig.suptitle(f"{part.id}: the function network (left) on the vertical lab's stations (right; each node's number "
                 "is on the stations it uses); today's DAL equipment per node is in stations.md", fontsize=13,
                 fontweight="bold")
    fig.savefig(path, dpi=85)
    plt.close(fig)


def main(argv=None):
    from twin.parts6 import sources as SRC
    argv = list(argv or [])
    wave = "beyond" if "beyond" in argv else "aerospace"
    argv = [a for a in argv if a != "beyond"]
    SRC.apply(None, wave)
    out = OUT if wave == "aerospace" else OUT_X
    (out / "fig").mkdir(parents=True, exist_ok=True)
    (out / "stations.md").write_text(table(wave))
    for pid in (argv or list(N.wave_parts(wave))):
        side_by_side(N.PARTS[pid], out / "fig" / f"dag_floor_{pid}.png")
        print("wrote", out / "fig" / f"dag_floor_{pid}.png")


if __name__ == "__main__":
    main(sys.argv[1:])

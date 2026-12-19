"""Fixed shelves, moving robots (issue #505) in PR 410's queue model: the fixed-shelf layouts against the VLM and flat.

    python3 fixed_queue.py stream [--workers 2]     # round 5's grid in priority order -> runs_r5.jsonl (resumable)
    python3 fixed_queue.py collect                  # runs_r5.jsonl -> results_r5.json.xz
    python3 fixed_queue.py tables                   # tables_r5.md, headline_r5.md and the figures (report.py)
    python3 fixed_queue.py one <log> <kind> <n_mm> <ext> ['{"attend": "cells"}'] ['{"full_rack": true}']
    python3 fixed_queue.py run5 --logs 16 [--configs A:2,B:2] [--loads 0.6] [--out f]   # a whole grid at once
    python3 fixed_queue.py run3b ...                # the same on round 3b's 24 one-year logs (with days to targets)
    python3 fixed_queue.py sens                     # lockout scope, full racks, slow gantry, slow camera (not run)

The model is PR 410's ``twin/worth_it.py`` at 54f49f8, imported unmodified from a pinned extract (``fetch.sh`` makes
it; ``--model-dir`` or ``WORTH_IT_MODEL`` points elsewhere). ``FSim`` subclasses its ``Sim``. With ``visits=False``
and kind "vlm" or "flat" it is worth_it's Sim, event for event (tests/test_fixed_queue.py checks this). It adds:

* **Fixed layouts** (A, B, A3, B3 of ``fixed-shelf-lab/layouts.py``). Each of worth_it's Kardex trays is one rack bay
  level (two 48 x 48 in pallets, 2438 mm against the tray's 2450 mm), placed by ``plan_trays``. A gantry (a UR12e
  hanging from a carriage on an X beam that climbs two Z rails) is one server for the pallets of its zone: A has one
  per system, B one portal for both faces, A3 one travelling frame for both systems of the row, B3 one travelling
  portal for two labs' pallets (two logs merged into one facility). A gantry move is X, Y (B portals) and Z at once,
  each a trapezoid; at a pallet there is no docking, only a camera check (``t_cam``); loading and unloading take
  worth_it's ``t_arm`` and ``t_rack``. Pallets never move, so instruments that shared a tray no longer wait for each
  other: there is no tray lock. Floor machines keep worth_it's VLM floor plan and its MiR250 + UR12e units.
* **The handoff shelf.** A sample moving between a pallet and a floor machine goes through a floor-level shelf at
  the rack's end: the gantry to the shelf, then a unit from it (or the reverse). In A it sits in the 1 m gap between
  the two systems, where both gantries reach it, so a move between A's systems is gantry, shelf, gantry. On the floor
  plan it is midway between PR 318's two openings, so the units drive what they drove in the VLM layout.
* **Upkeep visits** in every layout, from PR 318's upkeep model (``VISITS``, ``FAILS``): the tasks done at an opening,
  with a tray pulled out, or by a vendor at a tray instrument, at PR 318's intervals and durations, on weekday day
  shifts. Fixed: the order picker drives in, lifts the technician to the pallet, waits, lowers and leaves; while it
  is in the gantry's zone the gantry is locked out (``lock_scope``) and no other truck work happens in that aisle.
  VLM: the tray comes to the opening and holds that Shuttle for the visit. Flat: the bench is blocked. Each layout
  also gets its own equipment's upkeep (the Kardex's from PR 318; the gantry's, a stand-in that mirrors it).

Everything here is a model and every number marked "stand-in" is a guess to be measured.
"""
from __future__ import annotations

import json
import lzma
import math
import os
import random
import sys
from collections import defaultdict, deque
from dataclasses import asdict, dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIN_MODEL = "54f49f8"           # PR 410 (origin/claude/retry-issue-407-20261127-0659): twin/worth_it.py
PIN_R5 = "4bb91b1"              # PR 405 (origin/claude/twin-round5-20261127): out/twin5/events/
PIN_R3B = "a2dec04"             # PR 400 (origin/claude/twin-round3b-20261126): out/twin3b/events/
PIN_UPKEEP = "cf85d25"          # PR 318 (origin/claude/issue-303-20261103-1736): upkeep.py, out/upkeep_model.json


def _arg(name: str, env: str, default: str) -> Path:
    for i, a in enumerate(sys.argv):
        if a == name and i + 1 < len(sys.argv):
            return Path(sys.argv[i + 1])
        if a.startswith(name + "="):
            return Path(a.split("=", 1)[1])
    return Path(os.environ.get(env, default))


MODEL_DIR = _arg("--model-dir", "WORTH_IT_MODEL", "/tmp/fsb/model/vertical-lab")
EVENTS5 = _arg("--events5", "FSB_EVENTS5", "/tmp/fsb/events5")
EVENTS3B = _arg("--events3b", "FSB_EVENTS3B", "/tmp/fsb/events3b")
if str(MODEL_DIR) not in sys.path:
    sys.path.insert(0, str(MODEL_DIR))
try:
    from twin import worth_it as W        # noqa: E402  (PR 410's model, unmodified)
except ImportError as e:                  # pragma: no cover
    raise SystemExit(f"worth_it not found under {MODEL_DIR} ({e}); run fetch.sh or pass --model-dir") from e

# B3 merges two labs; lab 2's stations carry "~2". worth_it's attend_h looks a station up by name, so it is wrapped to
# strip the suffix (a no-op for every one-lab run). This is the only change to the pinned module's namespace.
_attend_h = W.attend_h


def base_name(st: str) -> str:
    return st.split("~", 1)[0]


def lab_of(name: str) -> int:
    return int(name.split("~", 1)[1]) if "~" in name else 1


def sfx(name: str, lab: int) -> str:
    return name if lab == 1 else f"{name}~{lab}"


W.attend_h = lambda station, dur, mode="cells": _attend_h(base_name(station), dur, mode)

# ------------------------------------------------------------------------------------------------- rack geometry
# Copied from fixed-shelf-lab/geom.py (lines 166-204) and world.py (AISLE_B, OVERHANG), so this runs without pyvista.
IN = 0.0254
PALLET, PALLET_H = 48 * IN, 0.14
BEAM_L, UPW = 120 * IN, 3 * IN
SIDE_CLR = (BEAM_L - 2 * PALLET - 6 * IN) / 2
BAY = BEAM_L + UPW
NBAY, LEVELS, LEVEL0, PITCH = 3, 8, 0.33, 1.40
SYS_L = NBAY * BAY + UPW               # 9.448 m
SYS_GAP = 1.0
ROW_LEN = 2 * SYS_L + SYS_GAP
PARK_Z = 12.95                         # the gantry beam parked above the truck's overhead guard at full lift
AISLE_B_FACES = 4.10 + 2 * 3 * IN      # B: pallet face to pallet face across the aisle


def level_z(k: int) -> float:
    return LEVEL0 + PITCH * k


def pallet_cx(bay: int, pos: int) -> float:
    return bay * BAY + UPW + SIDE_CLR + pos * (PALLET + 6 * IN) + PALLET / 2


FIXED = ("A", "B", "A3", "B3")
KINDS = ("vlm", "flat") + FIXED
TRAVEL = {"A3", "B3"}                  # a travelling frame or portal rides rails along the row


@dataclass
class FixedParams:
    """The fixed layouts' gantry, truck and visits. 'vendor' and 'standard' figures have a source; 'stand-in' is a
    guess. Commercial gantries are far faster than these: Güdel's FP-5-HP factsheet (gudel.com, 2026) gives X up to
    3 m/s and 3.5 m/s2, Z up to 3 m/s and 6 m/s2 (with a 2 m standard Z stroke, not a 12 m climbing beam)."""
    vx: float = 1.0            # m/s, the carriage along a fixed-span X beam. Stand-in, a third of the FP-5-HP's X
    ax: float = 1.0            # m/s2. Stand-in
    vz: float = 0.5            # m/s, the 9.4 m beam and arm climbing two Z rails together. Stand-in
    az: float = 0.5            # m/s2. Stand-in
    vy: float = 1.0            # m/s, a B portal's carriage across the aisle, between the faces. Stand-in
    ay: float = 1.0            # m/s2. Stand-in
    vx_frame: float = 0.5      # m/s, an A3/B3 frame (13 m tall) travelling on floor and ceiling rails. Stand-in
    ax_frame: float = 0.3      # m/s2. Stand-in
    t_cam: float = 5.0         # s, a camera look at a pallet or the shelf before the arm reaches in. Stand-in (worth_it:
    #                            10 s at a newly presented tray, 60 s to dock and localize a mobile unit)
    shelf_z: float = 0.8       # m, the handoff shelf's height. Stand-in
    work_z: float = 0.30       # m above a pallet's deck where the arm works. Stand-in
    lock_scope: str = "auto"   # "zone": the gantry parks at the top for the whole truck visit (fixed-shelf-lab/README:
    #                            "locked out while the truck is in the zone"; a full-span beam can't pass a raised
    #                            truck); "bays": only the truck's bay and lock_adj bays either side, and no passing
    #                            them; "auto": "zone" for A and B, "bays" for the travelling frames of A3 and B3
    lock_adj: int = 1          # bays either side of the truck's bay that a "bays" lockout covers. Stand-in
    v_truck: float = 12.0 / 3.6     # m/s. Vendor: Crown SP 1500 spec sheet, table 4, 12 km/h with the platform under 610 mm
    a_truck: float = 0.5       # m/s2. Stand-in (not on the spec sheet)
    v_lift: float = 0.43       # m/s. Vendor: SP 1500 row 5.2, 36 V with load (0.58 without)
    v_lower: float = 0.41      # m/s. Vendor: SP 1500 row 5.3, standard lowering
    t_turn: float = 30.0       # s to turn off the guide line into a bay and square up, and the same back. Stand-in
    t_tie: float = 60.0        # s to check the harness's tie-off before lifting, and to unclip after. Stand-in
    deck_above_platform: float = 1.0    # m: the technician works with the pallet's deck at waist height. Stand-in
    height_rule: float = 1.22  # m (4 ft): OSHA 29 CFR 1910.28(b)(1) general-industry fall protection threshold
    truck_park_x: float = -2.0  # m along the row: the truck parks at the aisle's end. Stand-in
    visits: bool = True        # upkeep visits (False: worth_it's model as it was)
    equipment: bool = True     # each layout's own equipment upkeep (Kardex; gantry stand-in)
    full_rack: bool = False    # fill every empty bay level with a copy of a modelled tray's upkeep (the racks full)
    shift0: float = 8.0        # people's visits on weekday day shifts: PR 318's upkeep (08:00-16:00)
    shift1: float = 16.0


def trap(d: float, v: float, a: float) -> float:
    """Seconds for a move of d from rest to rest (worth_it.drive_s with other limits)."""
    if d <= 1e-9:
        return 0.0
    if d >= v * v / a:
        return d / v + v / a
    return 2.0 * math.sqrt(d / a)


# ------------------------------------------------------------------------------------------------- upkeep visits
# From PR 318's upkeep model (upkeep.py and out/upkeep_model.json at cf85d25): every task done "at the opening",
# "with the tray pulled out" or by a vendor at a tray instrument, mapped to the twin's trays (timelapse.STEPS:
# carousel B, mastersizer E, xrd D, xrf M, sem D, furnace F, tensile_h L, cnc M, mount_press F, polisher F, vhx K,
# hardness L, nanoindenter E, pip E, cubxl_corrosion A; tray_plan.md for the stores). (key, tray, stations it stops,
# rate, down h, who). Rates: ("days", n) every n days, as PR 318 books them; ("year", n) a usage-driven task at the
# count PR 318's modelled year booked (realism.task_counts), as a Poisson rate. The Berkovich tip (nano_tip, every 600
# runs) was not due in PR 318's year and is left out; dock_inspect (CombiTac mating cycles) is the VLM's coupling.
VISITS = [
    ("t_faces", "L", ("tensile",), ("year", 1), 0.5, "opening"),
    ("f_sat", "F", ("furnace",), ("days", 91), 1.0, "opening"),
    ("px_restock", "F", ("prep",), ("year", 7), 0.5, "opening"),
    ("px_waste", "F", ("prep",), ("days", 7), 0.5, "opening"),
    ("mx_restock", "F", ("prep",), ("year", 5), 0.25, "opening"),
    ("xrf_he", "M", ("xrf",), ("year", 1), 0.25, "opening"),
    ("cnc_tools", "M", (), ("year", 3), 0.5, "opening"),
    ("sem_filament", "D", ("byu_sem",), ("year", 2), 1.5, "opening"),
    ("ld_clean", "E", ("psd",), ("days", 28), 0.5, "opening"),
    ("dose_clean", "B", ("doser",), ("days", 7), 0.5, "opening"),
    ("cx_cal", "A", ("cubxl",), ("days", 182), 1.0, "opening"),
    ("cx_fluids", "A", ("cubxl",), ("days", 7), 0.5, "opening"),
    ("t_verify_tray", "L", ("tensile",), ("days", 365), 4.0, "vendor"),
    ("hv_verify", "L", ("hardness",), ("days", 365), 3.0, "vendor"),
    ("f_tus", "F", ("furnace",), ("days", 365), 8.0, "vendor"),
    ("xrd_service", "D", ("xrd",), ("days", 365), 4.0, "vendor"),
    ("sem_service", "D", ("byu_sem",), ("days", 365), 4.0, "vendor"),
    ("c_xray", "D", ("xrd",), ("days", 365), 2.0, "vendor"),
    ("store_j", "J", (), ("days", 7), 0.5, "opening"),
    ("store_n", "N", (), ("days", 7), 0.5, "opening"),
    ("store_o", "O", (), ("days", 7), 0.5, "opening"),
    ("spares_restock", "S", (), ("days", 28), 0.5, "opening"),
    ("pm_c", "C", (), ("days", 28), 1.0, "opening"),
    ("pm_g", "G", (), ("days", 28), 1.0, "opening"),
    ("pm_i", "I", (), ("days", 28), 1.0, "opening"),
    ("pm_h", "H", (), ("days", 28), 0.5, "opening"),
] + [("cams_wipe", t, (), ("days", 91), 0.25, "opening") for t in "ABCDEFGHIKLM"]   # the twelve powered trays
# PR 318's failure modes repaired at a tray: (asset, tray, stations, MTBF h, basis, MTTR h, wait h, who). "op": per
# hour of the asset's work (PR 318's year, STATION_HOURS_318); "cal": per calendar hour.
FAILS = [
    ("tensile_h", "L", ("tensile",), 800.0, "op", 1.0, 0.0, "opening"),
    ("furnace", "F", ("furnace",), 8000.0, "op", 2.0, 72.0, "extracted"),
    ("polisher", "F", ("prep",), 300.0, "op", 0.5, 0.0, "opening"),
    ("mount_press", "F", ("prep",), 1000.0, "op", 1.0, 0.0, "opening"),
    ("cnc", "M", (), 500.0, "op", 0.5, 0.0, "opening"),
    ("sem", "D", ("byu_sem",), 1500.0, "op", 1.0, 0.0, "opening"),
    ("xrd", "D", ("xrd",), 5000.0, "op", 8.0, 120.0, "vendor"),
    ("xrf", "M", ("xrf",), 1500.0, "op", 0.5, 0.0, "opening"),
    ("mastersizer", "E", ("psd",), 300.0, "op", 0.5, 0.0, "opening"),
    ("nanoindenter", "E", ("nanoindent",), 1500.0, "op", 2.0, 72.0, "extracted"),
    ("pip", "E", ("pip",), 1500.0, "op", 1.0, 0.0, "opening"),
    ("hardness", "L", ("hardness",), 2000.0, "op", 0.5, 0.0, "opening"),
    ("vhx", "K", ("density",), 3000.0, "op", 0.5, 0.0, "opening"),
    ("cubxl_corrosion", "A", ("cubxl",), 300.0, "op", 1.0, 0.0, "opening"),
    ("carousel", "B", ("doser",), 200.0, "op", 0.5, 0.0, "opening"),
] + [("tray:" + t, t, (), 20000.0, "cal", 0.5, 0.0, "opening") for t in "ABCDEFGHIKLM"]
STATION_HOURS_318 = {"furnace": 1017.0, "cubxl_corrosion": 679.8, "carousel": 670.4, "sem": 280.5, "polisher": 247.9,
                     "nanoindenter": 232.3, "xrd": 216.0, "mount_press": 185.6, "tensile_h": 185.4, "xrf": 126.3,
                     "vhx": 123.6, "cnc": 93.0, "hardness": 92.7, "mastersizer": 90.0, "pip": 77.2}
# Each layout's own handling equipment (who, every, down): the Kardex's from PR 318 (vlm_service, c_kardex, vlm_clean,
# bay_dock; failure modes vlm* at 1500 and 17520 calendar hours), and for each gantry a stand-in that mirrors it.
KARDEX = [("vlm_service", ("days", 182), 8.0), ("c_kardex", ("days", 365), 2.0), ("vlm_clean", ("days", 28), 0.5),
          ("bay_dock", ("days", 91), 0.5), ("vlm_fault", ("cal", 1500.0), 0.5), ("vlm_vendor", ("cal", 17520.0), 8.0)]
GANTRY = [("gantry_service", ("days", 182), 8.0), ("gantry_check", ("days", 28), 0.5),
          ("gantry_fault", ("cal", 1500.0), 0.5), ("gantry_vendor", ("cal", 17520.0), 8.0)]
RACK_INSPECT = ("rack_inspect", ("days", 365), 2.0, 4)   # EN 15635's yearly expert inspection: 2 h a system from the
#                                                          truck, at level 4 (stand-in), the gantry locked out

# PR 318's Shuttles (tray_plan.md): C's and F's docks over J in Shuttle 1, G's and I's over N and O in Shuttle 2. H is
# put in Shuttle 1 and the proposed spares tray S in Shuttle 2's free top slot (upkeep.SPARES_TRAY): stand-ins.
SHUTTLE_OF = {t: 1 for t in "ABCDEFHJ"} | {t: 2 for t in "GIKLMNOS"}
# Outside jobs an hour per tray at 30 % load, from worth_it.EXT_JOBS (only to rank trays for the bay nearest the shelf)
ROBOT_RANK = "ELDMAFKBCGHIJNOS"


def tray_visit_hours() -> dict:
    """Upkeep hours a year at each tray (calendar tasks, PR 318's usage counts, failures): the order for levels."""
    h = defaultdict(float)
    for key, tray, sts, (kind, n), down, who in VISITS:
        h[tray] += down * (365.0 / n if kind == "days" else n)
    for asset, tray, sts, mtbf, basis, mttr, wait, who in FAILS:
        h[tray] += mttr * (STATION_HOURS_318.get(asset, 0.0) if basis == "op" else 8760.0) / mtbf
    return dict(h)


def plan_trays(kind: str) -> dict:
    """{tray: (system 0/1, bay, level)} for one lab. Shuttle 1's trays go in system 0 and Shuttle 2's in system 1 (the
    lab's own grouping, so each A gantry does what one opening did). In each system the trays people visit most take
    the lowest levels, three to a level (a gantry climbs a level in about 3 s, a technician climbing one needs fall
    protection), and within a level the tray robots visit most takes the bay nearest the handoff shelf."""
    vh = tray_visit_hours()
    out = {}
    for s in (0, 1):
        trays = sorted([t for t, sh in SHUTTLE_OF.items() if sh == s + 1], key=lambda t: (-vh.get(t, 0.0), t))
        bays = sorted(range(NBAY), key=lambda b: abs(_bay_x(kind, 1, s, b) - _shelf_xyz(kind, 1)[0]))
        for lv in range(0, len(trays), NBAY):
            chunk = sorted(trays[lv:lv + NBAY], key=ROBOT_RANK.index)
            for t, b in zip(chunk, bays):
                out[t] = (s, b, lv // NBAY)
    return out


def _sys_origin(kind: str, lab: int, s: int):
    """(x0, face y, mirrored) of a system in world metres: x along the row, y across the aisle."""
    if kind in ("A", "A3"):
        return (0.0 if s == 0 else SYS_L + SYS_GAP), 0.0, False
    ox = 0.0 if lab == 1 else SYS_L + SYS_GAP
    hb = AISLE_B_FACES / 2.0 - 0.6         # where the arm works from, 0.6 m in front of each face (stand-in)
    return ox, (hb if s == 0 else -hb), (s == 1)


def _bay_x(kind, lab, s, b):
    x0, _, mir = _sys_origin(kind, lab, s)
    cx = b * BAY + BAY / 2.0 + UPW / 2.0
    return x0 + (SYS_L - cx if mir else cx)


def _pallet_xyz(kind, lab, s, b, lv, pos, fp: FixedParams):
    x0, y, mir = _sys_origin(kind, lab, s)
    cx = pallet_cx(b, pos)
    return x0 + (SYS_L - cx if mir else cx), y, level_z(lv) + PALLET_H + fp.work_z


def _shelf_xyz(kind, lab, fp: FixedParams | None = None):
    z = fp.shelf_z if fp else 0.8
    if kind in ("A", "A3"):
        return SYS_L + SYS_GAP / 2.0, 0.0, z          # in the gap between the two systems
    if kind == "B3" and lab == 2:
        return ROW_LEN + 0.5, 0.0, z                  # lab 2's end of the aisle
    return -0.5, 0.0, z                               # past the end upright, at the portal's end


SHELF_FLOOR = (1.815, -1.93)        # midway between PR 318's openings (worth_it.VERT_DOCKS vlm1, vlm2)


# ------------------------------------------------------------------------------------------------- visit schedule
def shift_time(t: float, rng: random.Random, down: float, fp: FixedParams) -> float:
    """A start in the first weekday day shift at or after t (day 0 is a Monday, as twin/facility.py's weekdays), at a
    random time that lets the visit end by the shift's end (a visit longer than the shift starts at its start)."""
    latest = fp.shift1 - min(down, fp.shift1 - fp.shift0)
    d = int(t // 24.0)
    tod = t - 24.0 * d
    if tod > latest:
        d, tod = d + 1, 0.0
    while d % 7 >= 5:
        d, tod = d + 1, 0.0
    lo = max(fp.shift0, tod)
    return 24.0 * d + lo + rng.random() * max(0.0, latest - lo)


def _times(rate, rng, t0, t1, down, fp, wait=0.0):
    """Due times of one task in [t0, t1): every n days from a random phase, or Poisson at so many a year."""
    kind, n = rate
    out = []
    if kind == "days":
        t = t0 + rng.random() * n * 24.0
        while t < t1:
            out.append(shift_time(t, rng, down, fp))
            t += n * 24.0
    else:
        per_h = (n / 8760.0) if kind == "year" else (1.0 / n)        # "cal": n is the MTBF in calendar hours
        if per_h <= 0:
            return out
        t = t0 + rng.expovariate(per_h)
        while t < t1:
            out.append(shift_time(t + wait, rng, down, fp))
            t += rng.expovariate(per_h)
    return [x for x in out if x < t1]


def common_visits(lab_seed: int, lab: int, t0: float, t1: float, fp: FixedParams, extra_trays=()) -> list:
    """The visits every layout shares, for one lab: PR 318's tray tasks and tray failures. `extra_trays`: (new tray,
    copied tray) pairs for the full-rack variant."""
    rng = random.Random(7919 * lab_seed + 505)
    out = []
    copies = [(t, t) for t in sorted({v[1] for v in VISITS} | {f[1] for f in FAILS})] + list(extra_trays)
    for new, src in copies:
        for key, tray, sts, rate, down, who in VISITS:
            if tray == src:
                for t in _times(rate, rng, t0, t1, down, fp):
                    out.append(dict(t=t, key=key, tray=new, lab=lab, sts=sts if new == src else (), down=down,
                                    who=who, kind="tray"))
        for asset, tray, sts, mtbf, basis, mttr, wait, who in FAILS:
            if tray == src:
                rate = ("year", STATION_HOURS_318.get(asset, 0.0) / mtbf) if basis == "op" else ("cal", mtbf)
                for t in _times(rate, rng, t0, t1, mttr, fp, wait):
                    out.append(dict(t=t, key="fail:" + asset, tray=new, lab=lab, sts=sts if new == src else (),
                                    down=mttr, who=who, kind="tray"))
    return out


def equipment_visits(kind: str, seed: int, t0: float, t1: float, fp: FixedParams, n_gantries: int,
                     systems: list) -> list:
    rng = random.Random(7919 * seed + 506 + KINDS.index(kind))
    out = []
    if kind == "vlm":
        for s in (1, 2):
            for key, rate, down in KARDEX:
                for t in _times(rate, rng, t0, t1, down, fp):
                    out.append(dict(t=t, key=key, kind="shuttle", sid=s, down=down, who="vendor"))
    elif kind in FIXED:
        for g in range(n_gantries):
            for key, rate, down in GANTRY:
                for t in _times(rate, rng, t0, t1, down, fp):
                    out.append(dict(t=t, key=key, kind="gantry", gid=g, down=down, who="vendor"))
        key, rate, down, lv = RACK_INSPECT
        for (lab, s) in systems:
            for t in _times(rate, rng, t0, t1, down, fp):
                out.append(dict(t=t, key=key, kind="rack", lab=lab, sys=s, level=lv, down=down, who="opening", sts=()))
    return out


# ------------------------------------------------------------------------------------------------- the simulation
class FSim(W.Sim):
    """worth_it.Sim with fixed-shelf layouts and upkeep visits. `labs`: [(log, jobs, ext_start_h, seed)], two for B3.

    Re-implemented rather than inherited: __init__ (the same fields as Sim.__init__, built per lab, plus gantries,
    shelves, the truck and visits) and _external (per lab, the same draws as Sim._external for lab 1). Extended:
    _candidates, _feasible, _assign, _dispatch, _on_arm_done, summary call Sim's own and add to it. New: the gantry's
    dispatch, assignment and completion, relays through the shelf, and visits."""

    def __init__(self, labs: list, kind: str, n_mm: int, ext: float, p=None, fp=None, horizon_h=None):
        if kind not in KINDS:
            raise ValueError(kind)
        self.p = p or W.Params()
        self.fp = fp or FixedParams()
        self.kind, self.fixed = kind, kind in FIXED
        self.layout = "flat" if kind == "flat" else "vlm"     # fixed layouts keep the VLM layout's floor
        self.n_mm, self.ext = n_mm, ext
        self.labs = labs
        self.nlab = len(labs)
        log0 = labs[0][0]
        self.H = float(horizon_h or 24.0 * log0["meta"]["horizon_days"])
        self.rng = random.Random(1000003 * labs[0][3] + 17)
        self.now, self.seq, self.heap = 0.0, 0, []
        self.docks = dict(W.VERT_DOCKS if self.layout == "vlm" else W.FLAT_DOCKS)
        # jobs: lab 2's ids follow lab 1's, its stations and campaigns carry "~2"
        jobs, stations = [], {}
        for li, (log, ljobs, _, _) in enumerate(labs, start=1):
            off = len(jobs)
            for j in ljobs:
                jobs.append(dict(j, id=j["id"] + off, station=sfx(j["station"], li), campaign=sfx(j["campaign"], li),
                                 pred=None if j["pred"] is None else j["pred"] + off,
                                 succ=[s + off for s in j["succ"]]))
            for k, v in log["stations"].items():
                stations[sfx(k, li)] = v
        self.jobs = [dict(j, succ=list(j["succ"]), credit=min(self.p.credit_h, j["dur"] / 2.0)) for j in jobs]
        self.slots = W.slots_of(dict(log0, stations=stations), self.jobs)
        self.int_at = defaultdict(list)
        for j in sorted(self.jobs, key=lambda j: j["t0"]):
            self.int_at[j["station"]].append(j)
        self.int_t0 = {k: [j["t0"] for j in v] for k, v in self.int_at.items()}
        slotted = {st for st, _ in self.slots}
        self.slotted = slotted
        self.urgent = set(slotted)
        for j in self.jobs:
            if j["station"] in slotted and j["pred"] is not None and j["pred_kind"] == "chain":
                self.urgent.add(self.jobs[j["pred"]]["station"])
        self.units, self.q_int, self.q_ext = {}, defaultdict(deque), defaultdict(deque)
        self.cell = {sfx(k, li) for k in W.CELL_TENDED for li in range(1, self.nlab + 1)} \
            if self.p.attend == "cells" else set()
        self.plan = plan_trays(kind) if self.fixed else {}
        self.pos_of, self.pal = {}, {}
        for li, (log, _, _, _) in enumerate(labs, start=1):
            for k, s in W.STATIONS.items():
                name = sfx(k, li)
                n = int(log["stations"].get(k, {}).get("units", W.DEFAULT_UNITS.get(k, 1)))
                locs = s["vert"] if self.layout == "vlm" else [W._F(s["flat"])]
                if name in self.cell:
                    locs = [W._F("repowder")]
                locs = [self._place(loc, k, li) for loc in locs]
                self.units[name] = [dict(station=name, i=i, loc=locs[min(i, len(locs) - 1)], state="idle", job=None,
                                         lock=s.get("lock", True), run_h=0.0, blocked_h=0.0, t_state=0.0, lab=li,
                                         vtray=self._vert_tray(k, i, name))
                                    for i in range(n)]
        self.waiting, self.done_units = set(), []
        self.mates = defaultdict(set)
        for k, us in self.units.items():
            for u in us:
                if u["loc"][0] == "tray" and u["lock"]:
                    self.mates[u["loc"][1:]].add(k)
        self.sh = {s: dict(id=s, holder=None, presented=None, busy_until=0.0, running=defaultdict(int), pending=[],
                           pres_start=None, open_h=0.0, lock_h=defaultdict(float), lock_t0={}, n_pres=0)
                   for s in (1, 2)} if kind == "vlm" else {}
        home = W.VERT_CHARGER if self.layout == "vlm" else W.FLAT_CHARGER
        self.mm = [dict(id=i, busy=False, dock=None, pos=home, used_h=0.0, free_since=0.0, busy_h=0.0, charge_h=0.0,
                        drive_h=0.0, aisles=set(), n_tasks=0, charging=False, lab=1 + i // n_mm)
                   for i in range(n_mm * self.nlab)]
        self.stats = dict(task=defaultdict(list), resp=defaultdict(list), turned_away=0, ext_offered=0, ext_done=0,
                          ext_turnaround=[], ext_start_wait=[], int_start_delay=[], int_delay=[], int_done=0,
                          tray_wait=[], attended_h=0.0, relay_mm=0, relay_g=0)
        self.t_end, self.wake = {}, {}
        for j in self.jobs:
            if j["pred"] is None and j["t0"] < self.H:
                self._push(j["t0"], "release", j)
        self._slot_cache, self._lab_only = {}, None
        self._external()
        self._setup_fixed()
        self._setup_visits()

    def _slot_open(self, u, j) -> bool:
        """Sim._slot_open, cached for one instant: its answer depends only on the station, the campaign and the time,
        and its wake-up push happens on the first call either way (a pure speed-up: tests check the replay is Sim's)."""
        c = self._slot_cache
        if c.get(None) != self.now:
            c.clear()
            c[None] = self.now
        key = (u["station"], j["campaign"])
        r = c.get(key)
        if r is None:
            r = c[key] = W.Sim._slot_open(self, u, j)
        return r

    # ---- placement
    def _vert_tray(self, k, i, name):
        """The VLM tray a unit sits on in PR 318's plan (None on the floor or in a cell): where its upkeep happens."""
        if name in self.cell:
            return None
        v = W.STATIONS[k]["vert"]
        loc = v[min(i, len(v) - 1)]
        return loc[2] if loc[0] == "tray" else None

    def _place(self, loc, k, lab):
        if loc[0] == "floor":
            d = sfx(loc[1], lab)
            if d not in self.docks:
                self.docks[d] = self.docks[loc[1]]
            return ("floor", d)
        if not self.fixed:
            return loc
        tray = loc[2]
        on_tray = [st for st, s in W.STATIONS.items() if any(x[0] == "tray" and x[2] == tray for x in s["vert"])]
        pos = 0 if on_tray.index(k) == 0 or (tray == "A") else 1    # immersion and CubXL: one deck; E: PIP by the iMicro
        return ("pal", self._pal_dock(lab, tray, pos))

    def _pal_dock(self, lab, tray, pos):
        name = f"P{lab}{tray}{pos}"
        if name not in self.pal:
            s, b, lv = self.plan[tray]
            self.pal[name] = dict(lab=lab, tray=tray, sys=s, bay=b, level=lv, pos=pos)
            self.pos_of[name] = _pallet_xyz(self.kind, lab, s, b, lv, pos, self.fp)
        return name

    # ---- fixed layouts: gantries, shelves, truck
    def _setup_fixed(self):
        self.gantries, self.truck = [], None
        if not self.fixed:
            return
        fp, k = self.fp, self.kind
        self.scope = fp.lock_scope if fp.lock_scope != "auto" else ("bays" if k in TRAVEL else "zone")
        for li in range(1, self.nlab + 1):
            d = sfx("SH", li)
            self.docks[d] = SHELF_FLOOR
            self.pos_of[d] = _shelf_xyz(k, li, fp)
        for li in range(1, self.nlab + 1):          # every tray of the plan has a pallet, used or not (visits)
            for tray in self.plan:
                self._pal_dock(li, tray, 0)
        if k == "A":
            zones = [[(1, 0)], [(1, 1)]]
        elif k in ("B", "A3"):
            zones = [[(1, 0), (1, 1)]]
        else:
            zones = [[(1, 0), (1, 1), (2, 0), (2, 1)]]
        x, y, z = _shelf_xyz(k, 1, fp)
        for gi, zs in enumerate(zones):
            zone = {n for n, pl in self.pal.items() if (pl["lab"], pl["sys"]) in zs}
            shelves = {sfx("SH", lab) for lab, _ in zs}
            self.gantries.append(dict(id=gi, systems=zs, zone=zone, shelves=shelves, busy=False, x=x, y=y, z=z,
                                      at=sfx("SH", zs[0][0]), busy_h=0.0, move_h=0.0, n_tasks=0, locks=[], down=0,
                                      wanted=False, lock_h=0.0, lock_t0=None, down_h=0.0, down_t0=None,
                                      travel=k in TRAVEL))
        self.g_of = {n: g for g in self.gantries for n in g["zone"]}
        self.truck = dict(busy=False, busy_h=0.0, n=0)
        self.tech = dict(height_h=0.0, raised_h=0.0, truck_h=0.0, n_height=0)

    def _gantry_of(self, dock):
        return self.g_of.get(dock)

    def _reach(self, u, dock) -> bool:
        """Can the server of unit u pick a sample up at `dock` directly?"""
        if not self.fixed or dock is None:
            return True
        if u["loc"][0] == "pal":
            g = self.g_of[u["loc"][1]]
            return dock in g["zone"] or dock in g["shelves"]
        if dock in self.pal:
            return False
        if dock.startswith("SH"):
            return dock == sfx("SH", u["lab"])
        return lab_of(dock) == u["lab"]

    # ---- visits
    def _setup_visits(self):
        self.visits, self.pending = [], []
        self.claimed = {}                     # id(unit) -> the visit that has it (no new outside loads)
        self.vis_wait_sh = set()
        self.vstats = dict(n=0, wait=[], person_h=0.0, by_key=defaultdict(int), done=0)
        fp = self.fp
        if not fp.visits:
            return
        vs, extra = [], []
        if fp.full_rack and self.fixed:            # the racks full: every empty bay level gets a modelled tray's upkeep
            taken = set(self.plan.values())
            free = [(s, b, lv) for s in (0, 1) for lv in range(LEVELS) for b in range(NBAY) if (s, b, lv) not in taken]
            src = sorted(self.plan)
            for i, slot in enumerate(free):
                self.plan[f"X{i}"] = slot
                extra.append((f"X{i}", src[i % len(src)]))
            for name, _ in extra:
                for lab2 in range(1, self.nlab + 1):
                    d = self._pal_dock(lab2, name, 0)
                    for g in self.gantries:
                        if (lab2, self.pal[d]["sys"]) in g["systems"]:
                            g["zone"].add(d)
                            self.g_of[d] = g
        for li, (log, _, t_open, seed_l) in enumerate(self.labs, start=1):
            vs += common_visits(seed_l, li, t_open, self.H, fp, extra)
        if fp.equipment:
            systems = [(li, s) for li in range(1, self.nlab + 1) for s in (0, 1)]
            vs += equipment_visits(self.kind, self.labs[0][3], min(l[2] for l in self.labs), self.H, fp,
                                   len(self.gantries), systems)
        for v in vs:
            v["units"] = self._visit_units(v)
            if v is None or v.get("skip"):
                continue
            self.visits.append(v)
        self.visits.sort(key=lambda v: (v["t"], v["key"]))
        for v in self.visits:
            self._push(v["t"], "visit_due", v)

    def _visit_units(self, v):
        """The units a visit stops: those of its stations that sit on its tray (in PR 318's plan)."""
        if v["kind"] != "tray" or not v.get("sts"):
            return []
        us = []
        for k in v["sts"]:
            name = sfx(k, v["lab"])
            if name in self.cell:             # the powder line's cell is on the floor: floor upkeep is not modelled
                v["skip"] = True
                return []
            us += [u for u in self.units[name] if u["vtray"] == v["tray"]]
        return us

    def _on_visit_due(self, v):
        self.pending.append(v)

    def _visit_tick(self):
        for g in self.gantries:                   # re-asked every time: only a visit ready to go holds a gantry
            g["wanted"] = False
        self.vis_wait_sh = set()
        if not self.pending:
            return
        for v in list(self.pending):
            if self._try_visit(v):
                self.pending.remove(v)

    def _claim(self, v, us):
        for u in us:
            self.claimed.setdefault(id(u), v)

    def _try_visit(self, v) -> bool:
        k, now = v["kind"], self.now
        if k == "shuttle":
            sh = self.sh[v["sid"]]
            if sh["holder"] is not None:
                self.vis_wait_sh.add(v["sid"])
                return False
            sh["holder"] = "V"
            self._push(now + v["down"], "visit_end", v)
            return self._started(v)
        if k == "gantry":
            g = self.gantries[v["gid"]]
            if g["busy"]:
                g["wanted"] = True
                return False
            g["wanted"] = False
            g["down"] += 1
            if g["down_t0"] is None:
                g["down_t0"] = now
            self._push(now + v["down"], "visit_end", v)
            return self._started(v)
        us = v["units"]
        if self.kind == "vlm" and v["kind"] == "tray":
            sid = SHUTTLE_OF[v["tray"]]
            sh = self.sh[sid]
            mates = [u for st in self.mates.get((sid, v["tray"]), ()) for u in self.units[st]]
            self._claim(v, mates + us)
            if any(u["state"] != "idle" or self.claimed.get(id(u)) not in (None, v) for u in us) \
                    or sh["running"][v["tray"]] > 0:
                return False
            if sh["holder"] is not None:
                self.vis_wait_sh.add(sid)
                return False
            sh["holder"] = "V"
            for u in us:
                self._state(u, "maint")
            t = now
            if sh["presented"] != v["tray"]:
                self._store(sh)
                sh["pres_start"] = max(now, sh["busy_until"])
                t = sh["pres_start"] + self.p.t_fetch * self.p.tray_slow / 3600.0
                sh.update(presented=v["tray"], busy_until=t)
                sh["n_pres"] += 1
            self._push(t + v["down"], "visit_end", v)
            return self._started(v)
        if self.kind == "flat" or (k == "tray" and not self.fixed):
            self._claim(v, us)
            if any(u["state"] != "idle" or self.claimed.get(id(u)) not in (None, v) for u in us):
                return False
            for u in us:
                self._state(u, "maint")
            self._push(now + v["down"], "visit_end", v)
            return self._started(v)
        # fixed: the truck and a lockout
        self._claim(v, us)
        if any(u["state"] != "idle" or self.claimed.get(id(u)) not in (None, v) for u in us):
            return False
        if self.truck["busy"]:
            return False
        if k == "rack":
            lab, s, lv = v["lab"], v["sys"], v["level"]
            b = 1
        else:
            pl = self.pal[self._pal_dock(v["lab"], v["tray"], 0)]
            lab, s, b, lv = pl["lab"], pl["sys"], pl["bay"], pl["level"]
        gs = self._locked_gantries(lab, s)
        busy = [g for g in gs if g["busy"]]
        if busy:
            for g in busy:
                g["wanted"] = True
            return False
        fp = self.fp
        xb = _bay_x(self.kind, lab, s, b)
        drive = trap(abs(xb - fp.truck_park_x), fp.v_truck, fp.a_truck)
        h_p = max(0.0, level_z(lv) + PALLET_H - fp.deck_above_platform)
        up, dn = h_p / fp.v_lift, h_p / fp.v_lower
        t_in = (drive + fp.t_turn + fp.t_tie + up) / 3600.0
        t_work_end = now + t_in + v["down"]
        t_leave = t_work_end + (dn + fp.t_tie + fp.t_turn + drive) / 3600.0
        for u in us:
            self._state(u, "maint")
        lock = (xb - (0.5 + fp.lock_adj) * BAY, xb + (0.5 + fp.lock_adj) * BAY)
        for g in gs:
            g["wanted"] = False
            self._lock(g, lock)
        self.truck["busy"] = True
        self.truck["n"] += 1
        self.truck["busy_h"] += min(t_leave, self.H) - min(now, self.H)
        if h_p > 0:
            self.tech["raised_h"] += (up + dn) / 3600.0 + v["down"]
        if h_p > fp.height_rule:
            self.tech["height_h"] += (up + dn) / 3600.0 + v["down"]
            self.tech["n_height"] += 1
        self.tech["truck_h"] += t_leave - now
        v["h_p"] = h_p
        self._push(t_work_end, "visit_end", v)
        self._push(t_leave, "truck_out", (v, gs, lock))
        return self._started(v)

    def _started(self, v) -> bool:
        v["t_start"] = self.now
        self.vstats["n"] += 1
        self.vstats["wait"].append(self.now - v["t"])
        self.vstats["person_h"] += v["down"]
        self.vstats["by_key"][v["key"].split(":")[0]] += 1
        return True

    def _locked_gantries(self, lab, s):
        """The gantries whose zone takes in the truck's system (both faces of a B aisle are one zone)."""
        return [g for g in self.gantries if (lab, s) in g["systems"]]

    def _lock(self, g, lock):
        g["locks"].append(lock)
        if g["lock_t0"] is None:
            g["lock_t0"] = self.now
        if self.scope == "zone":
            g["z"], g["at"] = PARK_Z, None        # parked above the truck's guard
        elif lock[0] <= g["x"] <= lock[1]:        # a frame inside the locked bays moves out of them first
            edge = lock[0] if g["x"] - lock[0] < lock[1] - g["x"] else lock[1]
            g["move_h"] += trap(abs(g["x"] - edge), self.fp.vx_frame, self.fp.ax_frame) / 3600.0
            g["x"] = edge - 1e-6 if edge == lock[0] else edge + 1e-6
            g["at"] = None

    def _on_truck_out(self, x):
        v, gs, lock = x
        for g in gs:
            g["locks"].remove(lock)
            if not g["locks"] and g["lock_t0"] is not None:
                g["lock_h"] += min(self.now, self.H) - min(g["lock_t0"], self.H)
                g["lock_t0"] = None
        self.truck["busy"] = False

    def _on_visit_end(self, v):
        k = v["kind"]
        self.vstats["done"] += 1
        if k == "shuttle":
            self.sh[v["sid"]]["holder"] = None
        elif k == "gantry":
            g = self.gantries[v["gid"]]
            g["down"] -= 1
            if g["down"] == 0:
                g["down_h"] += min(self.now, self.H) - min(g["down_t0"], self.H)
                g["down_t0"] = None
        elif self.kind == "vlm" and k == "tray":
            sh = self.sh[SHUTTLE_OF[v["tray"]]]
            sh["holder"] = None
            self._store(sh)
        for u in v.get("units", ()):
            if u["state"] == "maint":
                self._state(u, "idle")
            self.waiting.add(u["station"])
        for key in [key for key, w in self.claimed.items() if w is v]:
            del self.claimed[key]
        for st in self.units:
            if self.q_int[st] or self.q_ext[st]:
                self.waiting.add(st)

    # ---- outside jobs: per lab, lab 1 with Sim._external's own draws
    def _external(self):
        if self.ext <= 0:
            return
        for li, (_, _, t_open, seed_l) in enumerate(self.labs, start=1):
            rng = self.rng if li == 1 else random.Random(1000003 * seed_l + 17)
            start = self.p.ext_start_h if li == 1 else t_open
            for st, cat in W.EXT_JOBS.items():
                name = sfx(st, li)
                units = W.EXT_UNITS.get(st, len(self.units[name]))
                mean_h = sum(h for h, _ in cat) / len(cat)
                rate = self.ext * units / mean_h
                t = start + rng.expovariate(rate)
                while t < self.H:
                    h, cv = cat[rng.randrange(len(cat))]
                    s2 = math.log(1.0 + cv * cv)
                    dur = rng.lognormvariate(math.log(h) - s2 / 2.0, math.sqrt(s2))
                    job = dict(id=-1, station=name, campaign="external", design=None, t0=t, t1=t + dur, dur=dur,
                               ext=True, pred=None, succ=[])
                    if self.p.ext_intake:
                        job["src"] = "packaging"
                    self._push(t, "release", job)
                    t += rng.expovariate(rate)

    # ---- dispatch
    def _candidates(self):
        for kind, u, j in W.Sim._candidates(self):
            if self._lab_only is not None and u["lab"] != self._lab_only:
                continue
            if kind == "IN":
                if j.get("relaying"):
                    continue
                v = self.claimed.get(id(u))
                if v is not None and j["ext"]:
                    continue                      # a visit waits for this unit: no new outside work
                if self.fixed:
                    s = j.get("src")
                    if s and s != self._dock_of(u) and not self._reach(u, s):
                        j.setdefault("t_req_out", j["t_req"])
                        yield "RELAY", u, j
                        continue
            yield kind, u, j

    def _feasible(self, m, kind, u, j) -> bool:
        if kind in ("IN", "RELAY") and j.get("relaying"):
            return False
        if self.fixed:
            if kind == "RELAY":
                s = j["src"]
                return s not in self.pal and not s.startswith("SH") and lab_of(s) == m["lab"]
            if u["loc"][0] == "pal" or u["lab"] != m["lab"]:
                return False
        elif self.vis_wait_sh and u["loc"][0] == "tray" and u["loc"][1] in self.vis_wait_sh:
            return False                          # a visit waits for this Shuttle's opening
        return W.Sim._feasible(self, m, kind, u, j)

    def _dispatch(self):
        self._serve_cells()
        self._visit_tick()
        if self.fixed:
            self._dispatch_gantries()
        if self.nlab == 1:
            W.Sim._dispatch(self)
            return
        allm = self.mm                            # B3: each lab's units see only their lab's work (they could take
        try:                                      # nothing else: the same choices, fewer candidates to scan)
            for li in range(1, self.nlab + 1):
                self.mm, self._lab_only = [m for m in allm if m["lab"] == li], li
                W.Sim._dispatch(self)
        finally:
            self.mm, self._lab_only = allm, None

    def _assign(self, m, kind, u, j):
        if kind != "RELAY":
            return W.Sim._assign(self, m, kind, u, j)
        p, t = self.p, self.now
        j["relaying"] = True
        m["busy"] = True
        home = W.VERT_CHARGER
        trip = 2.0 * W.drive_s(self._dist(m["pos"], m["dock"], home, None), p) / 3600.0 + p.opp_min_h
        gap = self.now - m["free_since"]
        if gap > trip:
            m["used_h"] = max(0.0, m["used_h"] - (gap - trip) * p.charge_every_h / p.charge_h)
        t = self._go(m, j["src"], t) + p.t_rack / 3600.0
        t = self._go(m, sfx("SH", u["lab"]), t) + p.t_rack / 3600.0
        m["busy_h"] += min(t, self.H) - min(self.now, self.H)
        m["used_h"] += t - self.now
        self.stats["relay_mm"] += 1
        self._push(t, "arm_done", (m, "RELAY", u, j))

    def _on_arm_done(self, x):
        if len(x) == 3:
            return W.Sim._on_arm_done(self, x)
        m, kind, u, j = x                         # a relay to the shelf: the same ending as Sim._on_arm_done's
        m["busy"], m["aisles"], m["free_since"] = False, set(), self.now
        m["n_tasks"] += 1
        j["src"], j["relaying"] = sfx("SH", u["lab"]), False
        self.waiting.add(j["station"])
        if m["used_h"] >= self.p.charge_every_h:
            reserve = m["used_h"] < self.p.charge_every_h / 0.9
            if reserve and (any(o["charging"] for o in self.mm) or self._urgent_waiting()):
                return
            home = W.VERT_CHARGER
            dt = (W.drive_s(self._dist(m["pos"], None, home, None), self.p) / 3600.0
                  + self.p.charge_h * min(1.0, m["used_h"] / self.p.charge_every_h))
            m.update(busy=True, dock=None, pos=home, charging=True)
            m["charge_h"] += dt
            self._push(self.now + dt, "charged", m)

    # ---- the gantries
    def _g_path_ok(self, g, x_from, x_to) -> bool:
        if not g["locks"]:
            return True
        if self.scope == "zone":
            return False
        lo, hi = min(x_from, x_to), max(x_from, x_to)
        return all(hi < a or lo > b for a, b in g["locks"])

    def _feasible_g(self, g, kind, u, j) -> bool:
        if kind == "RELAY":
            if j.get("relaying") or j["src"] not in g["zone"]:
                return False
            legs = (j["src"], sfx("SH", u["lab"]))
            if legs[1] not in g["shelves"]:
                return False
        else:
            if u["loc"][0] != "pal" or u["loc"][1] not in g["zone"]:
                return False
            if kind == "IN":
                if j.get("relaying") or not self._slot_open(u, j):
                    return False
                if j["ext"] and self.p.protect and not self._protect_ok(u, j):
                    return False
                s = j.get("src")
                legs = (s, u["loc"][1]) if s and s != u["loc"][1] else (u["loc"][1],)
            else:
                legs = (u["loc"][1],)
        x = g["x"]
        for d in legs:
            x2 = self.pos_of[d][0]
            if not self._g_path_ok(g, x, x2):
                return False
            x = x2
        return True

    def _dispatch_gantries(self):
        for g in self.gantries:
            if g["busy"] or g["down"] or g["wanted"] or (g["locks"] and self.scope == "zone"):
                continue
            best = None
            for kind, u, j in self._candidates():
                if not self._feasible_g(g, kind, u, j):
                    continue
                t_req = j["t_req"] if kind in ("IN", "RELAY") else j["t_req_out"]
                dock = j["src"] if kind == "RELAY" else u["loc"][1]
                bonus = self.p.bonus_dock if g["at"] == dock else 0.0
                cls = 2 if (j["ext"] and kind == "IN") else (0 if u["station"] in self.urgent else 1)
                key = (cls, t_req - bonus / 3600.0)
                if best is None or key < best[0]:
                    best = (key, kind, u, j)
            if best is not None:
                self._assign_g(g, *best[1:])

    def _gmove(self, g, dock) -> float:
        x, y, z = self.pos_of[dock]
        fp = self.fp
        vx, ax = (fp.vx_frame, fp.ax_frame) if g["travel"] else (fp.vx, fp.ax)
        t = max(trap(abs(x - g["x"]), vx, ax), trap(abs(y - g["y"]), fp.vy, fp.ay), trap(abs(z - g["z"]), fp.vz, fp.az))
        g["x"], g["y"], g["z"], g["at"] = x, y, z, dock
        g["move_h"] += t / 3600.0
        return t / 3600.0

    def _assign_g(self, g, kind, u, j):
        p, fp, t0 = self.p, self.fp, self.now
        t = t0
        g["busy"] = True
        dock = u["loc"][1]
        cam = fp.t_cam / 3600.0
        if kind == "IN":
            q = self.q_int[u["station"]] if not j["ext"] else self.q_ext[u["station"]]
            if q and q[0] is j:
                q.popleft()
            else:
                q.remove(j)
            u["job"] = j
            self._state(u, "reserved")
            att = W.attend_h(u["station"], j["dur"] - j.get("credit", 0.0), p.attend)
            j["att"] = att
            self.stats["attended_h"] += att
            src, arm = j.get("src"), p.t_arm + p.t_rack
            if src and src != dock:
                t += self._gmove(g, src) + cam + p.t_rack / 3600.0
                arm = p.t_arm
            t += self._gmove(g, dock) + cam
            self.stats["resp"][("IN", "ext" if j["ext"] else "int")].append(t - j["t_req"])
            t += (arm + att * 3600.0) / 3600.0
        elif kind == "OUT":
            self._state(u, "unloading")
            t += self._gmove(g, dock) + cam
            self.stats["resp"][("OUT", "ext" if j["ext"] else "int")].append(t - j["t_req_out"])
            t += (p.t_arm + p.t_rack) / 3600.0
        else:                                     # RELAY: from the rack on its pallet to the shelf
            j["relaying"] = True
            t += self._gmove(g, j["src"]) + cam + p.t_rack / 3600.0
            t += self._gmove(g, sfx("SH", u["lab"])) + p.t_rack / 3600.0
            self.stats["relay_g"] += 1
        g["busy_h"] += min(t, self.H) - min(t0, self.H)
        g["n_tasks"] += 1
        self._push(t, "g_done", (g, kind, u, j))

    def _on_g_done(self, x):
        g, kind, u, j = x
        g["busy"] = False
        if kind == "IN":
            self.stats["task"][("IN", "ext" if j["ext"] else "int")].append(self.now - j["t_req"])
            att = j.get("att", 0.0)
            if att > 0:
                u["run_h"] += min(self.now, self.H) - min(self.now - att, self.H)
            self._state(u, "loaded")
            self._on_start(u)
        elif kind == "OUT":
            self.stats["task"][("OUT", "ext" if j["ext"] else "int")].append(self.now - j["t_req_out"])
            self._unloaded(u, j)
        else:
            j["src"], j["relaying"] = sfx("SH", u["lab"]), False
            self.waiting.add(j["station"])

    # ---- results
    def summary(self) -> dict:
        out = W.Sim.summary(self)
        H = self.H
        yrs = [(H - l[2]) / 8760.0 for l in self.labs]
        yr = sum(yrs) / len(yrs)
        out.update(kind=self.kind, labs=self.nlab)
        out["mm_busy"] = sum(m["busy_h"] for m in self.mm) / (H * len(self.mm))
        out["atomizer_runs"] = sum(1 for j in self.jobs if base_name(j["station"]) == "atomizer" and j["t0"] < H)
        out["atomizer_late"] = sum(1 for j in self.jobs if base_name(j["station"]) == "atomizer" and j["t0"] < H
                                   and j.get("t_start", 1e18) > j["t0"] + self.p.slot_grace_h + 1e-6)
        out["external"]["done_per_day_per_lab"] = out["external"]["done_per_day"] / self.nlab
        w = sorted(self.vstats["wait"])
        out["visits"] = dict(n=self.vstats["n"], per_year=self.vstats["n"] / yr / self.nlab,
                             not_started=len(self.pending),
                             wait_mean_h=sum(w) / len(w) if w else None, wait_p95_h=w[int(0.95 * (len(w) - 1))] if w
                             else None, person_h_per_year=self.vstats["person_h"] / yr / self.nlab,
                             by_key={k: v / yr / self.nlab for k, v in sorted(self.vstats["by_key"].items())})
        out["relays_per_day"] = dict(mm=self.stats["relay_mm"] / (H / 24.0), gantry=self.stats["relay_g"] / (H / 24.0))
        if self.fixed:
            for g in self.gantries:
                if g["lock_t0"] is not None:
                    g["lock_h"] += max(0.0, H - min(g["lock_t0"], H))
                if g["down_t0"] is not None:
                    g["down_h"] += max(0.0, H - min(g["down_t0"], H))
            out["gantries"] = [dict(busy=g["busy_h"] / H, move_share=g["move_h"] / max(g["busy_h"], 1e-9),
                                    tasks_per_day=g["n_tasks"] / (H / 24.0), lockout_h_per_year=g["lock_h"] / yr,
                                    down_h_per_year=g["down_h"] / yr, pallets=len(g["zone"]))
                               for g in self.gantries]
            out["gantry_busy"] = max(g["busy_h"] for g in self.gantries) / H
            out["truck"] = dict(busy=self.truck["busy_h"] / H, visits_per_year=self.truck["n"] / yr)
            out["tech"] = dict(height_h_per_year=self.tech["height_h"] / yr, raised_h_per_year=self.tech["raised_h"] / yr,
                               truck_h_per_year=self.tech["truck_h"] / yr, visits_at_height_per_year=self.tech["n_height"] / yr,
                               per_lab_height_h_per_year=self.tech["height_h"] / yr / self.nlab)
            out["plan"] = {t: list(v) for t, v in sorted(self.plan.items()) if not t.startswith("X")}
        return out



# ------------------------------------------------------------------------------------------------- runs
R5_LOGS = list(W.R5_LOGS)
R3B_LOGS = list(W.MAIN_LOGS)
CONFIGS = [("vlm", 1), ("vlm", 2), ("flat", 1), ("flat", 2), ("A", 1), ("A", 2), ("B", 1), ("B", 2), ("A3", 2), ("B3", 2)]
LOADS = (0.0, 0.3, 0.6)
MODES = ("none", "cells")


def prepare(path, round5: bool):
    log = W.load_log(path)
    first = 0.0
    if round5:
        log, first = W.round5_log(log)
    return log, W.internal_jobs(log), first


def run_one(paths, kind, n_mm, ext, seeds, params=None, fparams=None, round5=True, with_targets=False) -> dict:
    """One run. `paths`/`seeds`: one log and its seed, or two for B3 (lab 1, lab 2)."""
    params, fparams = dict(params or {}), dict(fparams or {})
    labs = []
    for path, seed in zip(paths, seeds):
        log, jobs, first = prepare(path, round5)
        labs.append((log, jobs, first, seed))
    if round5:
        params.setdefault("ext_start_h", labs[0][2])
    sim = FSim(labs, kind, n_mm, ext, W.Params(**params), FixedParams(**fparams))
    out = sim.run()
    out.update(log="+".join(Path(p).name.replace(".json.xz", "") for p in paths), seed=seeds[0], params=params,
               fparams=fparams)
    if with_targets and not round5 and len(labs) == 1:
        log, jobs = labs[0][0], labs[0][1]
        refs = W.reference_filter(log)
        out["days_twin"] = W.days_to_targets(log, jobs, None, refs)
        out["days"] = W.days_to_targets(log, jobs, sim.t_end, refs)
    elif with_targets and not round5:
        out["days_twin"], out["days"] = {}, {}
        off = 0
        for li, (log, jobs, _, _) in enumerate(labs, start=1):
            refs = W.reference_filter(log)
            t_end = {jid - off: t for jid, t in sim.t_end.items() if off <= jid < off + len(jobs)}
            for k, v in W.days_to_targets(log, jobs, None, refs).items():
                out["days_twin"][f"{k}@{li}"] = v
            for k, v in W.days_to_targets(log, jobs, t_end, refs).items():
                out["days"][f"{k}@{li}"] = v
            off += len(jobs)
    return out


def _worker(a):
    return run_one(*a)


def specs(logs, events: Path, configs=CONFIGS, loads=LOADS, modes=MODES, round5=True, fparams=None, targets=False,
          b3_pairs=None):
    """Run specs. B3 pairs log i (lab 1) with log i + n/2 (lab 2); `b3_pairs` keeps only the first so many pairs."""
    n = len(logs)
    out = []
    for mode in modes:
        for kind, n_mm in configs:
            for ext in loads:
                for i, lg in enumerate(logs):
                    if kind == "B3":            # two labs: this log and the one half the list away
                        if b3_pairs is not None and i >= b3_pairs:
                            continue
                        k = (i + n // 2) % n
                        paths, seeds = [str(events / lg), str(events / logs[k])], [i, k]
                    else:
                        paths, seeds = [str(events / lg)], [i]
                    out.append((paths, kind, n_mm, ext, seeds, dict(attend=mode), fparams, round5, targets))
    return out


def grid(spec_list, workers=2):
    from multiprocessing import Pool
    order = sorted(range(len(spec_list)), key=lambda i: -(spec_list[i][3] + 0.5 * (spec_list[i][1] == "B3")))
    with Pool(workers) as pool:
        res = pool.map(_worker, [spec_list[i] for i in order], chunksize=1)
    out = [None] * len(spec_list)
    for i, r in zip(order, res):
        out[i] = r
    return out


def priority_specs():
    """Round 5's grid in the order it is worth having if the run is cut short (it was: the CPU was shared): 60 %
    outside load in both timings on logs 0-2, one B3 pair early (the longest runs), log 3, then 30 %, no load, the
    one-unit layouts, more logs and pairs."""
    L, E = R5_LOGS, EVENTS5
    main = [("vlm", 2), ("flat", 2), ("A", 2), ("B", 2), ("A3", 2)]
    b3 = specs(L[:8], E, configs=[("B3", 2)], loads=(0.6,), b3_pairs=1)          # pair 0+4, none then cells
    m60 = specs(L[:3], E, configs=main, loads=(0.6,))
    out = [b3[0]] + m60[:8] + [b3[1]] + m60[8:]
    out += [s for s in specs(L[:4], E, configs=main, loads=(0.6,)) if s[4][0] == 3]
    out += specs(L[:3], E, configs=main, loads=(0.3,))
    out += specs(L[:8], E, configs=[("B3", 2)], loads=(0.3,), b3_pairs=1)
    out += specs(L[:3], E, configs=main, loads=(0.0,))
    out += specs(L[:3], E, configs=[("vlm", 1), ("flat", 1), ("A", 1)], loads=(0.6,))
    out += [s for s in specs(L[:8], E, configs=main, loads=(0.6, 0.3)) if s[4][0] >= 4]
    out += [s for s in specs(L[:8], E, configs=[("B3", 2)], loads=(0.6, 0.3), b3_pairs=4) if s[4][0] >= 1]
    return out


def stream(workers=2):
    from multiprocessing import Pool
    path = HERE / "runs_r5.jsonl"
    done = set()
    if path.exists():
        for x in path.read_text().splitlines():
            if x.strip():
                r = json.loads(x)
                done.add((r["log"], r["kind"], r["n_mm"], r["ext_load"], r["params"].get("attend")))
    todo = []
    for sp in priority_specs():
        key = ("+".join(Path(p).name.replace(".json.xz", "") for p in sp[0]), sp[1], sp[2], sp[3], sp[5]["attend"])
        if key not in done:
            todo.append(sp)
    with Pool(workers) as pool, open(path, "a") as fh:
        for r in pool.imap_unordered(_worker, todo, chunksize=1):
            for k in ("tasks", "resp"):              # the per-kind task tables are not reported here: keep it small
                r.pop(k, None)
            fh.write(json.dumps(r, separators=(",", ":"), default=str) + "\n")
            fh.flush()


def save(path: Path, obj):
    with lzma.open(path, "wt") as fh:
        json.dump(obj, fh, separators=(",", ":"))


def load(path: Path):
    with lzma.open(path, "rt") as fh:
        return json.load(fh)


SENS = {
    "lockout: the whole zone for every layout": dict(lock_scope="zone"),
    "lockout: the truck's bay and one either side for every layout": dict(lock_scope="bays"),
    "racks full: every bay level carries upkeep": dict(full_rack=True),
    "slow gantry (X 0.5 m/s, Z 0.25 m/s, frames 0.25 m/s)": dict(vx=0.5, vz=0.25, az=0.25, vx_frame=0.25),
    "camera check 30 s": dict(t_cam=30.0),
}


def _opt(argv, name, default):
    for i, a in enumerate(argv):
        if a == name and i + 1 < len(argv):
            return argv[i + 1]
    return default


def main(argv):
    opts = ("--workers", "--logs", "--configs", "--loads", "--modes", "--out", "--b3-pairs", "--model-dir",
            "--events5", "--events3b", "--note")
    args, skip = [], False
    for a in argv[1:]:
        if skip:
            skip = False
            continue
        if a in opts:
            skip = True
            continue
        if not a.startswith("--"):
            args.append(a)
    workers = int(_opt(argv, "--workers", 2))
    nlogs = int(_opt(argv, "--logs", 0)) or None
    cfg = _opt(argv, "--configs", None)
    configs = [(c.split(":")[0], int(c.split(":")[1])) for c in cfg.split(",")] if cfg else CONFIGS
    loads = tuple(float(x) for x in _opt(argv, "--loads", "0,0.3,0.6").split(","))
    modes = tuple(_opt(argv, "--modes", "none,cells").split(","))
    b3p = _opt(argv, "--b3-pairs", None)
    b3p = int(b3p) if b3p else None
    cmd = args[0] if args else "run5"
    meta = dict(model=PIN_MODEL, r5=PIN_R5, r3b=PIN_R3B, upkeep=PIN_UPKEEP, params=asdict(W.Params()),
                fparams=asdict(FixedParams()), configs=CONFIGS, loads=LOADS, modes=MODES)
    if cmd == "one":
        prm = json.loads(args[5]) if len(args) > 5 else None
        fpm = json.loads(args[6]) if len(args) > 6 else None
        r5 = "r5_" in args[1]
        ev = EVENTS5 if r5 else EVENTS3B
        print(json.dumps(run_one([str(ev / args[1])], args[2], int(args[3]), float(args[4]), [0], prm, fpm, r5),
                         indent=1, default=str))
    elif cmd in ("run5", "run3b"):
        r5 = cmd == "run5"
        logs = (R5_LOGS if r5 else R3B_LOGS)[:nlogs]
        sp = specs(logs, EVENTS5 if r5 else EVENTS3B, configs=configs, loads=loads, modes=modes, round5=r5,
                   targets=not r5, b3_pairs=b3p)
        rows = grid(sp, workers)
        out = Path(_opt(argv, "--out", "results_r5.json.xz" if r5 else "results_r3b.json.xz"))
        meta.update(configs=configs, loads=loads, modes=modes, b3_pairs=b3p,
                    command=" ".join(["python3", "fixed_queue.py"] + argv[1:]))
        save(HERE / out.name, dict(meta, logs=logs, rows=rows))
    elif cmd == "sens":
        logs = R5_LOGS[:4]
        out = {}
        for name, fpm in SENS.items():
            cf = [c for c in CONFIGS if c[0] in FIXED]
            out[name] = grid(specs(logs, EVENTS5, configs=cf, loads=(0.3, 0.6), fparams=fpm), workers)
        save(HERE / "sensitivity.json.xz", dict(meta, logs=logs, sens=out))
    elif cmd == "stream":                     # python3 fixed_queue.py stream: the round-5 grid in priority order,
        stream(workers)                       # each finished run appended to runs_r5.jsonl (resumable)
    elif cmd == "collect":                    # runs_r5.jsonl -> results_r5.json.xz
        rows = [json.loads(x) for x in (HERE / "runs_r5.jsonl").read_text().splitlines() if x.strip()]
        save(HERE / "results_r5.json.xz", dict(meta, note=_opt(argv, "--note", ""), rows=rows,
                                               command="python3 fixed_queue.py stream --workers %d" % workers))
        print(len(rows), "rows")
    elif cmd == "merge":                      # python3 fixed_queue.py merge <phase files...>: one results_r5.json.xz
        rows, metas = [], []
        for f in args[1:]:
            d = load(HERE / f)
            rows += d["rows"]
            metas.append({k: d.get(k) for k in ("command", "logs", "configs", "loads", "modes", "b3_pairs")})
        note = _opt(argv, "--note", "")
        save(HERE / "results_r5.json.xz", dict(meta, phases=metas, note=note, rows=rows))
    elif cmd == "tables":
        import report
        report.main()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv)

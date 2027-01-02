"""Do the scenes that use the rePowder model still load it? (PR 318, 2026-12-31: the model refined with Audrey's readings.)

Builds the machine the way this PR's scenes do (atom_base.build, alloy_atomize.load_rp, lab._repowder,
instruments_repowder.repowder), imports the atomizer clips that read the model's constants and part names, drives
every joint, and, given PR 488's lpbf-videos tree, builds its ``lpbfvid.atomizer.Atomizer`` on this model too. No video
is rendered: one still of each build goes to /tmp/repowder_test_loads/.

    xvfb-run -a python3 repowder/test_loads.py
    PR488_LPBF=/path/to/lpbf-videos xvfb-run -a python3 repowder/test_loads.py    # and PR 488's Atomizer
"""
from __future__ import annotations

import importlib
import os
import sys
import tempfile
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
VLAB = HERE.parent
SHOTS = Path("/tmp/repowder_test_loads")
RESULTS: list[tuple[str, bool, str]] = []


def check(name):
    def wrap(fn):
        try:
            note = fn() or ""
            RESULTS.append((name, True, note))
        except Exception as exc:  # noqa: BLE001 - every failure is reported, not raised
            RESULTS.append((name, False, f"{type(exc).__name__}: {exc}"))
            traceback.print_exc()
        return fn
    return wrap


def shot(sc, name, cam=None):
    SHOTS.mkdir(parents=True, exist_ok=True)
    if cam is not None:
        sc.pl.camera_position = cam
    sc.pl.render()
    sc.pl.screenshot(str(SHOTS / f"{name}.png"))


def pr488(lpbf: str) -> int:
    """PR 488's Atomizer, built on this model (run in its own interpreter, with VIZ3D_CLEAN=1)."""
    sys.path.insert(0, str(VLAB))
    os.chdir(VLAB)

    @check("PR 488 lpbfvid.atomizer.Atomizer on this model")
    def _():
        src = Path(tempfile.mkdtemp(prefix="lpbf_src_"))
        (src / "vertical-lab").symlink_to(VLAB)
        os.environ["LPBF_SRC"] = str(src)
        sys.path.insert(0, lpbf)
        from lpbfvid import atomizer, base

        class Room:                       # PR 441's station, as cb154.Room.station gives it (plan feet -> mm)
            group = "room"

            def station(self, key):
                return {"xy": (7.15 * 304.8, 1.65 * 304.8)}
        sc = base.new_scene("test_loads_pr488", size=(960, 540))
        sc.add("room floor", __import__("pyvista").Plane(center=(2000, 500, -1), i_size=6000, j_size=6000),
               (0.9, 0.9, 0.9), "room")
        atom = atomizer.Atomizer(sc, Room())
        atom.hood(110)
        atom.lever(95)
        atom.rod_lift(12)
        atom.cut(1.0)
        atom.flange_clamp(0.0)
        atom.set_crucible(False)
        seat, cb = atom.seat, atom.container_base()
        m = atom.crucible_mesh()
        shot(sc, "pr488_atomizer", atom.cam((900, -1500, 900), (0, 0, 600)))
        return f"seat z {seat[2, 3]:.0f}, container base z {cb[2]:.0f}, crucible {m.n_points} points"

    for name, ok, note in RESULTS:
        print(f"{'ok  ' if ok else 'FAIL'} {name}{': ' + note if note else ''}")
    return 0 if all(ok for _, ok, _ in RESULTS) else 1


def main():
    sys.path.insert(0, str(VLAB))
    os.chdir(VLAB)
    names = ("chute", "cone_couplings", "cone_hoses", "cone_latch_l", "cone_latch_r", "container", "valve",
             "flange_clamp", "door", "hood", "latch_lever", "crucible", "top_insulation", "base_frame", "cabinet")

    if "--pr488" in sys.argv:
        return pr488(os.environ["PR488_LPBF"])

    @check("atom_base.build (every atom_* clip's machine), all joints driven")
    def _():
        import atom_base as AB
        import alloy_atomize as AA
        sc, ma, mb = AB.build("test_loads", "", props=False, powder_point=False)
        missing = [n for n in names if n not in sc.actors and f"w:{n}" not in sc.actors]
        if missing:
            raise KeyError(f"not drawn: {missing}")
        AB.set_joints(sc, lid=1.0, latch=1.0, loop=1.0, bolt=1.0, door=1.0, clamp0=1.0, clamp1=1.0)
        AA.flange_clamp(sc, 0.0)
        AA.hood(sc, AA.HOOD_OPEN)
        AA.set_cut(sc, 1.0)
        shot(sc, "atom_base", AB.cam((900, -1500, 900), (0, 0, 600)))
        return f"{len(sc.actors)} actors"

    @check("lab._repowder (the lab scenes)")
    def _():
        import lab
        d = lab._repowder()
        return f"{len(d)} entries"

    @check("instruments_repowder.repowder (register.py's instrument)")
    def _():
        import instruments_repowder as IR
        inst = IR.repowder()
        return f"{sum(len(v) for v in inst.meshes.values())} meshes, joints {sorted(inst.joints)}"

    for mod in ("alloy_atomize", "atom_container", "atom_latch", "atom_latch_tools", "atom_cams", "atom_plate_tools",
                "atom_sleeve", "atom_bn_station", "atom_ground", "atom_parks_check", "atom_vacuum", "atom_crucible"):
        check(f"import {mod}")(lambda mod=mod: importlib.import_module(mod) and "")

    lpbf = os.environ.get("PR488_LPBF")
    if lpbf and "--pr488" not in sys.argv:          # in a fresh interpreter: PR 488 sets VIZ3D_CLEAN before scene
        import subprocess
        r = subprocess.run([sys.executable, __file__, "--pr488"], env={**os.environ, "VIZ3D_CLEAN": "1"},
                           capture_output=True, text=True)
        print(r.stdout[-3000:], r.stderr[-3000:])
        last = [ln for ln in r.stdout.splitlines() if ln.startswith(("ok  ", "FAIL"))]
        RESULTS.append(("PR 488 lpbfvid.atomizer.Atomizer on this model (separate process)", r.returncode == 0,
                        last[-1][5:] if last else "no result"))
    for f in VLAB.glob("out/**/test_loads*"):      # the Scene opens its MP4 at once; nothing is rendered into it
        f.unlink()
    print()
    for name, ok, note in RESULTS:
        print(f"{'ok  ' if ok else 'FAIL'} {name}{': ' + note if note else ''}")
    return 0 if all(ok for _, ok, _ in RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())

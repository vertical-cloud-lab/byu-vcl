#!/usr/bin/env python3
"""The Dec 18 video's PyVista animatic (the fallback cut's picture), from the vertical-lab scene (issue 577).

    xvfb-run -a -s "-screen 0 1920x1080x24" python3 animatic.py serve      # build once, then take commands
    python3 animatic.py send '{"cmd": "still", "t": 4.0, "out": "/tmp/s.png"}'
    python3 animatic.py send '{"cmd": "render", "t0": 0, "t1": 10, "fps": 30, "out": "/tmp/frames"}'
    python3 animatic.py send '{"cmd": "audit", "t0": 0, "t1": 70, "fps": 30, "out": "audit.json"}'
    python3 animatic.py send '{"cmd": "aabb", "out": "/tmp/aabb.json"}'

The lab is round 21's (setup_lab.build: both Shuttles with their trays, the floor machines, the MiR250 + UR10e units),
seen from cameras built on setup_lab's and overview_speed's (CAM_VLM, CAM_ROOM, CAM_OPEN, the wide orbit). The units
and their arms are driven from arm_tracks.json (made by arm_tracks.py with MuJoCo); the station activity and the
day/night wash in S4 from twin_track.json. Colors are the scene's own (colour_coding.py's palette is in its meshes);
the sample carrier the robot moves is drawn in the aluminum family's blue (colour_coding.FAMILY["Al"]).

Frames go out as PNGs named by their 30 fps frame number (frame n is t = n / 30 s), so a render at a lower rate
leaves gaps that the compositor fills by holding the last frame (compose.py).
"""
from __future__ import annotations

import io
import json
import math
import os
import sys
import time
import traceback
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parent
CMD_DIR = Path(os.environ.get("ANIM_CMD_DIR", "/tmp/video_dec18_anim"))


def send(payload: str, timeout=7200):
    """Hand the server one command and wait for its answer (prints it)."""
    CMD_DIR.mkdir(parents=True, exist_ok=True)
    n = int(time.time() * 1000)
    tmp = CMD_DIR / f".cmd_{n}.json"
    tmp.write_text(payload)
    tmp.rename(CMD_DIR / f"cmd_{n}.json")
    resp = CMD_DIR / f"resp_{n}.json"
    t0 = time.time()
    while not resp.exists():
        if time.time() - t0 > timeout:
            raise SystemExit("no answer")
        time.sleep(0.5)
    time.sleep(0.2)
    print(resp.read_text())


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "send":
    send(sys.argv[2], timeout=float(sys.argv[3]) if len(sys.argv) > 3 else 7200)
    sys.exit(0)

os.environ.setdefault("VIZ3D_SIZE", "1920x1080")
os.environ.setdefault("VIZ3D_QUICK_EXIT", "1")
os.environ.setdefault("VIZ3D_FPS", "30")
sys.path.insert(0, str(VL))
sys.path.insert(0, str(HERE))
os.chdir(VL)

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

FPS = 30


class Anim:
    def __init__(self):
        import lab
        import setup_lab as SL
        t0 = time.time()
        self.SL = SL
        data = lab.meshes()
        idata = SL.load_all()
        (self.sc, self.L, self.F, self.items, self.rigs, self.units, self.util, _, self.vp) = SL.build(
            data, idata, mp4=False, name="video_dec18", title="")
        self.build_s = round(time.time() - t0, 1)
        print(f"built in {self.build_s} s", flush=True)
        self.program = None

    # ---------------------------------------------------------------------------------------------- the shots
    def load_program(self):
        import importlib
        import shots_program
        importlib.reload(shots_program)
        self.program = shots_program.Program(self)
        return self.program

    def set_time(self, t: float):
        if self.program is None:
            self.load_program()
        self.program.at(t)

    def render(self) -> np.ndarray:
        return self.sc.render_base()

    # ---------------------------------------------------------------------------------------------- commands
    def cmd_exec(self, c):
        g = dict(A=self, np=np, sc=self.sc, L=self.L, F=self.F, units=self.units, SL=self.SL, math=math)
        exec(c["code"], g)
        return {}

    def cmd_aabb(self, c):
        sc = self.sc
        out = []
        for name, actor in sc.actors.items():
            if not actor.GetVisibility():
                continue
            b = actor.GetBounds()
            if b[0] > b[1]:
                continue
            out.append(dict(name=name, group=sc.group_of.get(name), b=[round(v, 1) for v in b]))
        Path(c["out"]).write_text(json.dumps(out))
        return dict(n=len(out))

    def cmd_still(self, c):
        self.set_time(float(c["t"]))
        img = self.render()
        Image.fromarray(img).save(c["out"])
        return dict(out=c["out"])

    def cmd_render(self, c):
        out = Path(c["out"])
        out.mkdir(parents=True, exist_ok=True)
        fps = float(c.get("fps", 15))
        t0, t1 = float(c["t0"]), float(c["t1"])
        frames = sorted({int(round(t * FPS)) for t in np.arange(t0, t1 - 1e-9, 1.0 / fps)})
        done, tt = 0, time.time()
        for n in frames:
            p = out / f"lab_{n:05d}.png"
            if p.exists() and not c.get("overwrite"):
                continue
            self.set_time(n / FPS)
            Image.fromarray(self.render()).save(p, compress_level=1)
            done += 1
        return dict(frames=len(frames), rendered=done, seconds=round(time.time() - tt, 1))

    def cmd_audit(self, c):
        """The repo's collision audit (collide.Auditor, round 11's rules: the arms, grippers and the held carrier
        against everything visible, and every moving group against everything else) on every frame of [t0, t1),
        with the carrier's grasps and releases as events -> out/collisions/video_dec18.json, copied to c["out"]."""
        import collide
        sc = self.sc
        P = self.program or self.load_program()
        aud = collide.Auditor(sc)
        sc._inline_checked = True
        fps = float(c.get("fps", 30))
        frames = sorted({int(round(t * FPS)) for t in np.arange(float(c["t0"]), float(c["t1"]) - 1e-9, 1.0 / fps)})
        for rb in getattr(sc, "robots", []):
            rb.events = []
        tt, prev = time.time(), None
        for n in frames:
            t = n / FPS
            shot = P.at(t)
            cur = P.carrier_state(shot, t)
            P.note_events(prev, cur, n)
            prev = cur
            sc.n, sc.label = n, f"{t:06.2f} s {shot}"
            aud(sc)
        sc.n = frames[-1] + 1
        rep = aud.save()
        Path(c["out"]).write_text(json.dumps(rep, indent=1, default=str) + "\n")
        mv = rep.get("movers") or {}
        return dict(frames=len(frames), frames_with_collisions=rep.get("frames_with_collisions"),
                    runs=len(rep.get("runs", [])), movers_frames=mv.get("frames_with_collisions"),
                    movers_runs=len(mv.get("runs", [])), seconds=round(time.time() - tt, 1))


def serve():
    CMD_DIR.mkdir(parents=True, exist_ok=True)
    A = Anim()
    (CMD_DIR / "ready").write_text(str(A.build_s))
    while True:
        cmds = sorted(CMD_DIR.glob("cmd_*.json"))
        if not cmds:
            time.sleep(0.3)
            continue
        p = cmds[0]
        n = p.stem.split("_", 1)[1]
        try:
            c = json.loads(p.read_text())
        except Exception:
            time.sleep(0.2)
            continue
        p.unlink()
        buf = io.StringIO()
        t0 = time.time()
        try:
            with redirect_stdout(buf):
                r = getattr(A, "cmd_" + c["cmd"])(c)
            r = dict(ok=True, **(r or {}))
        except SystemExit:
            raise
        except Exception:
            r = dict(ok=False, error=traceback.format_exc()[-3000:])
        r["stdout"] = buf.getvalue()[-20000:]
        r["seconds"] = r.get("seconds", round(time.time() - t0, 2))
        (CMD_DIR / f".resp_{n}.json").write_text(json.dumps(r, default=str))
        (CMD_DIR / f".resp_{n}.json").rename(CMD_DIR / f"resp_{n}.json")
        if c["cmd"] == "quit":
            break


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "serve":
        serve()

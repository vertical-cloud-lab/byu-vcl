"""The overview's closing shot, rendered from the scene: the whole lab at speed, seen whole.

Sterling, PR #390 (2026-11-30), on the 1:14 overview (-TYKu-9WcVo): "the closing 'whole lab at speed' shot has a bad
view angle. The crop of round 16's time-lapse is a close, enlarged corner: the lift modules are cut off at the top right
and the viewer can't take in the lab as a whole ... Re-render that shot from the scene code rather than cropping the
long-form: a wide, elevated three-quarter view like the opening fly-through, with both lift modules fully in frame and
the stations around them. A slow orbit or push-in is fine. The arms on their mobile bases should visibly move between
stations and the lift modules during it, sped up. No counters, panels or figures in frame ... Render natively at
1280 x 720 (no upscaled crop), check its frames for collisions, and keep it about the same length (~10 s)."

The lab is the set-up movie's (setup_lab.build: both Shuttles, the floor machines, the three units), clad as in that
movie's closing orbit, which is the overview's opening shot. Only the trays this shot presents are loaded (B and L,
VLAB_ONLY_TRAYS): the cladding hides every other. Nothing is drawn on the frames; highlight_overview.py lays its
caption band over the bottom.

What moves, at SPEEDUP times the speeds the other clips draw (the MiR250 at warehouse.SPEED, 60 deg/s on the spot):

- **Unit 1** starts docked at Shuttle 1 with tray B presented, its gripper over the tray's vial rack. It moves along
  the rack and parks, tray B goes back, and the unit drives out along the dock line, backs down the gap between the
  Shuttles to the aisle's north lane, drives east to the Aconity MIDI and backs into its dock (the way setup_lab's
  floor check and chapter 5 dock there). Camera check on the target post, a reach to the machine, then on round to
  the DED's dock on the south row.
- **Unit 2** starts at the wire EDM (hidden behind it from this side), its arm parked: the 240 mm between its dock
  and the machine's face leave no gripper-down pose to reach to (machine_reach: no IK). It backs out east, crosses
  to the aisle's south lane, drives west, turns up the gap between the Shuttles and drives forwards into Shuttle 2's
  dock as tray L comes to the opening. Three reaches into tray L (no camera check at a Shuttle: its post
  stands 1.33 m to the side), tray L goes back, and it backs out and heads for the fume hood.
- Unit 3, the floor cleaner, stays on its charger.

Every dock, approach and pivot spot is the one setup_lab.py's floor check uses (out/tray_plan.json); the two units use
lanes 1.2 m apart where they pass. Each arm move is planned against the scene as it stands when it starts
(robot.joint_to: RRT-Connect round anything the straight joint line would hit). The render checks its own frames
(collide.Auditor, round 11's strict rules: the arms against everything visible, and every moving group, the MiR250s
and the trays, against everything else) -> out/collisions/overview_speed.json.

    xvfb-run -a python3 overview_speed.py              # -> out/highlight/2026-11-30-overview/speed_render.mp4, audit
    ARM_AUDIT=1 xvfb-run -a python3 overview_speed.py  # the audit alone, no render
    xvfb-run -a python3 overview_speed.py serve        # build once, then take commands from /tmp/ov_cmd.json
                                                       # (stills from candidate cameras, audit, render)
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("VIZ3D_FPS", "30")
os.environ.setdefault("VLAB_ONLY_TRAYS", "BL")
os.environ.setdefault("VIZ3D_QUICK_EXIT", "1")

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from scene import AUDIT, FPS, OUT, T, R, encoder  # noqa: E402

NAME = "overview_speed"
TITLE = "The whole lab at speed"
DEST = OUT / "highlight" / "2026-11-30-overview"
CLIP = DEST / "speed_render.mp4"
SECONDS = 11.2                              # the shot it replaces: round 16's 5437.0-5448.2
SPEEDUP = 4.0
LANE_N, LANE_S = -3300.0, -4500.0           # the aisle's two lanes (it runs y -5400 to -2400): 1.2 m apart
EASE_DRIVE = 1.25                           # an eased leg takes this much longer than one at constant speed

# The camera: a slow orbit about the focus, elevated, from the south-east (where the opening's fly-through ends,
# setup_lab.ORBIT[-1], at about az -57, el 24) round to nearly due south, coming in a metre. (az, el in degrees,
# distance in mm), eased over the shot. Chosen from stills of candidate views (serve): a push-in to 29 m cut the
# Shuttles' tops off at the end, and the first render at 32-31 m, focus 2.9 m up, left them 13-20 px under the frame's
# top; so 33.2-32.2 m, focus 3.3 m up.
FOCUS0, FOCUS1 = (2600.0, -3400.0, 3300.0), (2400.0, -3250.0, 3300.0)
ORBIT0, ORBIT1 = (-60.0, 36.0, 33200.0), (-86.0, 34.0, 32200.0)
VIEW_ANGLE = 30.0


def smooth(u: float) -> float:
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def cam_at(t: float, f0=FOCUS0, f1=FOCUS1, o0=ORBIT0, o1=ORBIT1) -> list:
    u = t / SECONDS
    u = 0.5 * u + 0.5 * smooth(u)                      # nearly constant, eased in and out a little
    f = np.array(f0) + (np.array(f1) - np.array(f0)) * u
    az, el, d = (a + (b - a) * u for a, b in zip(o0, o1))
    az, el = math.radians(az), math.radians(el)
    pos = f + d * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    return [tuple(pos), tuple(f), (0.0, 0.0, 1.0)]


# ================================================================================================ the units' moves
class Route:
    """A drive through (x, y) points as warehouse.Amr.route plans it (pivot to face each leg, drive it straight, pivot
    to end_heading; reverse_first backs the first leg out, reverse_last backs into the dock, and the legs numbered in
    `reverse` are driven backwards too), each turn and leg eased from rest to rest, at SPEEDUP times the drawn speeds.

    Leaving the pivot spot between the Shuttles, a unit turns to face north and backs out south (reverse) rather than
    turning to face south: the MiR250's mast camera (props.BASE_CAMS "M", 1.69 m up at its rear right corner) then
    swings south, away from Shuttle 1's touch panel on the opening's right post at header height. Turning the other
    way, it caught the panel for a frame (the first render's audit: 25 mm, then 6 mm on the second unit)."""

    def __init__(self, pose0, pts, end_heading=None, reverse_first=False, reverse_last=False, reverse=()):
        import warehouse as W
        v, w = W.SPEED * SPEEDUP, 60.0 * SPEEDUP
        segs, (x, y, hd) = [], pose0
        for i, (px, py) in enumerate(pts):
            dx, dy = px - x, py - y
            dist = math.hypot(dx, dy)
            if dist < 1:
                continue
            want = math.degrees(math.atan2(dy, dx))
            if (i == 0 and reverse_first) or (i == len(pts) - 1 and reverse_last) or i in reverse:
                want += 180.0
            turn = (want - hd + 180.0) % 360.0 - 180.0
            if abs(turn) > 0.5:
                segs.append(((x, y, hd), (x, y, hd + turn), abs(turn) / w))
                hd += turn
            segs.append(((x, y, hd), (px, py, hd), dist / v * EASE_DRIVE))
            x, y = px, py
        if end_heading is not None:
            turn = (end_heading - hd + 180.0) % 360.0 - 180.0
            if abs(turn) > 0.5:
                segs.append(((x, y, hd), (x, y, hd + turn), abs(turn) / w))
                hd += turn
        self.segs, self.pose0, self.end = segs, tuple(pose0), (x, y, hd)
        self.secs = sum(s[2] for s in segs)

    def at(self, t: float):
        if t <= 0 or not self.segs:
            return self.pose0
        for a, b, d in self.segs:
            if t <= d:
                f = smooth(t / d)
                return tuple(p + (q - p) * f for p, q in zip(a, b))
            t -= d
        return self.end


class Track:
    """One unit's timeline: poses (holds and routes) and arm moves (joint paths), each from t0, in shot seconds."""

    def __init__(self, unit, pose0, q0):
        self.unit, self.pose0, self.q0 = unit, tuple(pose0), np.asarray(q0, float)
        self.drives: list[tuple[float, Route]] = []
        self.arms: list[tuple[float, float, list]] = []     # (t0, t1, joint path)

    def pose(self, t):
        p = self.pose0
        for t0, r in self.drives:
            if t >= t0:
                p = r.at(t - t0)
        return p

    def q(self, t):
        import collide
        q = self.q0
        for t0, t1, path in self.arms:
            if t >= t1:
                q = np.asarray(path[-1], float)
            elif t >= t0:
                q = collide.along(path, smooth((t - t0) / (t1 - t0)))
        return q

    def busy_until(self):
        ends = [t0 + r.secs for t0, r in self.drives] + [t1 for _, t1, _ in self.arms]
        return max(ends) if ends else 0.0


class Shot:
    def __init__(self):
        import animate as A
        import lab
        import setup_lab as SL
        import vlm as V
        import warehouse as W
        self.A, self.SL, self.V, self.W = A, SL, V, W
        t = time.time()
        data = lab.meshes()
        idata = SL.load_all()
        print(f"{NAME}: models in {time.time() - t:.0f} s", flush=True)
        (self.sc, self.L, self.F, self.items, self.rigs, self.units, self.util, _, self.vp) = SL.build(
            data, idata, mp4=False, name=NAME, title=TITLE)
        SL.add_bay_cams(self.sc)
        self.L.show_gauges = False
        self.L.skin(0.0)(1.0)               # clad, as in the set-up movie's closing orbit (the overview's opening)
        self.sc.view_angle = VIEW_ANGLE
        self.home = {k: [*V.SLOTS[A.HOME[k]]] for k in self.L.tray}
        print(f"{NAME}: scene built in {time.time() - t:.0f} s, {len(self.sc.actors)} actors", flush=True)
        self.q_park = np.radians(A.PARK_DEG)

    # ------------------------------------------------------------------------------------------ geometry
    def arm_base(self, pose):
        x, y, hd = pose
        M = T((x, y, 0)) @ R((0, 0, 1), hd)
        return M, (M @ np.array([*self.A.ARM_LOCAL, 0.0, 1.0]))[:2]

    def look(self, key):
        """The camera check: gripper down 330 mm over the dock's target cube."""
        tx, ty = self.W.target_xy(key)
        return self.A.down(np.array([tx, ty, self.W.TARGET_Z + 330.0]), spin=0.0)

    def tray_reach(self, pose, dx, dz=360.0, into=230.0):
        """Gripper down over the presented tray, `into` mm in from its front edge, dz over its floor (as the round-8
        time-lapse's work poses, 100 mm higher)."""
        _, (ax, _) = self.arm_base(pose)
        V = self.V
        yo, zo = V.SLOTS["open"]
        return self.A.down((ax + dx, yo - V.TRAY_D / 2 + into, zo + V.T_FLOOR + dz))

    def machine_reach(self, key, pose, dx=0.0, z=1150.0, short=150.0):
        """Gripper down in front of a floor machine, `short` mm short of its outermost face."""
        M, (ax, ay) = self.arm_base(pose)
        b = np.array(self.SL._bounds_of(self.sc, self.F.groups[key]), float)
        side = (M[:2, :2] @ np.array([0.0, 1.0]))            # the MiR's left, the arm's side, towards the machine
        face = b[2] if side[1] > 0 else b[3]
        gap = abs(face - ay) - short
        x = ax + dx * (1 if side[1] > 0 else -1)
        return self.A.down((x, ay + side[1] * max(80.0, gap), z))

    # ------------------------------------------------------------------------------------------ state at t
    def trays_at(self, t):
        """{tray: (y, z, shutter of its Shuttle)} for the trays that move: B at Shuttle 1, L at Shuttle 2."""
        V = self.V
        yo, zo = V.SLOTS["open"]
        out = {}
        for k, (a, b, back) in self.tray_moves.items():
            # shutter open over [a, a + 0.15], slide [a + 0.15, b - 0.15], shutter shut [b - 0.15, b]
            if t < a:
                u = 0.0
            elif t > b:
                u = 1.0
            else:
                u = smooth((t - a - 0.15) / max(1e-6, b - a - 0.3))
            sh = smooth((t - a) / 0.15) if t < a + 0.15 else (1.0 - smooth((t - (b - 0.15)) / 0.15) if t > b - 0.15
                                                               else 1.0)
            sh = sh if a <= t <= b else 0.0
            f = 1.0 - u if back else u                              # f: 1 at the opening, 0 inside on the lift
            if (back and t > b) or (not back and t < a):
                out[k] = (None, None, 0.0)                          # in its slot, behind the cladding
            else:
                out[k] = (yo * f, zo, sh)
        return out

    def set_state(self, t):
        L, V, A = self.L, self.V, self.A
        for k in L.tray:
            L.tray[k] = list(self.home[k])
            L.where[k] = A.HOME[k]
        shut = {1: 0.0, 2: 0.0}
        for k, (y, z, s) in self.trays_at(t).items():
            if y is None:
                continue
            L.tray[k] = [y, z]
            L.where[k] = "open" if abs(y - V.SLOTS["open"][0]) < 1 else None
            shut[L.unit.get(k, 1)] = s
        L.use(1)
        L.lift_z, L.shutter = A.LIFT_HOME, shut[1]
        L.other = dict(lift_z=A.LIFT_HOME, shutter=shut[2])
        L.apply_state()
        for tr in self.tracks:
            tr.unit.set(tr.pose(t))
            tr.unit.robot.set(tr.q(t))
        self.sc.cam = cam_at(t, *self.cam_args)

    # ------------------------------------------------------------------------------------------ the plan
    def arm_move(self, tr, t0, secs, target, other_t=None):
        """Plan unit tr's arm from where it is at t0 to `target` (a TCP pose, or joint angles), with the scene set to
        t0 (the other unit where it is then); appended to its timeline."""
        self.set_state(t0)
        rb = tr.unit.robot
        q0 = tr.q(t0)
        rb.set(q0)
        try:
            up = rb.joint_to(q1=target) if np.ndim(target) == 1 else rb.joint_to(Tw=target)
        except Exception as e:                              # noqa: BLE001  (no IK: skip the move, say so)
            print(f"{NAME}: {tr.unit.name} at {t0:.2f} s: no move ({e!r})", flush=True)
            return t0
        path = [np.asarray(q0, float)]
        for i in range(1, 25):
            up(i / 24)
            path.append(np.asarray(rb.q, float).copy())
        if not np.all(np.isfinite(path[-1])):
            print(f"{NAME}: {tr.unit.name} at {t0:.2f} s: no IK", flush=True)
            return t0
        tr.arms.append((t0, t0 + secs, path))
        return t0 + secs

    def plan(self, p: dict | None = None):
        """The two units' timelines. p overrides the reach heights and moves' seconds (serve)."""
        p = p or {}
        W, V = self.W, self.V
        u0, u1 = self.units[0], self.units[1]
        mv = p.get("arm_s", 0.55)
        dz = p.get("tray_dz", 360.0)
        # tray B presented at Shuttle 1 until it goes back; tray L comes to Shuttle 2's opening as unit 2 docks
        self.tray_moves = {}
        d_vlm, d_acon, d_edm = W.dock_pose("vlm"), W.dock_pose("aconity"), W.dock_pose("wire_edm")
        d_vlm2, d_ded, d_hood = W.dock_pose("vlm2"), W.dock_pose("ded"), W.dock_pose("fumehood")
        pv = json.loads((OUT / "tray_plan.json").read_text())["floor"]["docks"]
        piv = {k: tuple(v["pivot"]) for k, v in pv.items()}
        t1 = Track(u0, d_vlm, self.q_park)
        t2 = Track(u1, d_edm, self.q_park)
        self.tracks = [t1, t2]
        self.tray_moves = {"B": (1e9, 1e9 + 1, True), "L": (1e9, 1e9 + 1, False)}   # B at the opening, L stored
        # unit 1's arm is over tray B's vial rack when the shot opens (animate.LOADS: the rack at x -250, y -372 in
        # the tray, 60 mm in from its front edge; the chain carousel behind it stands 731 mm, so the first render's
        # reach 230 mm in went into it), and unit 2's at the wire EDM's front
        rack = dict(into=V.TRAY_D / 2 - 372.0, dz=p.get("rack_dz", 280.0))
        self.arm_move(t1, -0.7, mv, self.tray_reach(d_vlm, -330.0, **rack))     # before the shot: in over the rack
        t1.q0 = np.asarray(t1.arms[-1][2][-1], float) if t1.arms else self.q_park
        t1.arms.clear()
        t2.q0 = self._solve(t2, self.machine_reach("wire_edm", d_edm))
        # ---- unit 1: along the rack, park, tray B back, out to the Aconity
        t = 0.0
        t = self.arm_move(t1, t, mv, self.tray_reach(d_vlm, -170.0, **rack))
        t = self.arm_move(t1, t + 0.05, mv, self.q_park)
        self.tray_moves["B"] = (t + 0.05, t + 0.75, True)
        r1 = Route(d_vlm, [piv["vlm"], (piv["vlm"][0], LANE_N), (piv["aconity"][0], LANE_N), piv["aconity"],
                           d_acon[:2]], end_heading=d_acon[2], reverse_last=True, reverse=(1,))
        t1.drives.append((t + 0.15, r1))
        t = t + 0.15 + r1.secs
        t = self.arm_move(t1, t + 0.05, mv, self.look("aconity"))
        t = self.arm_move(t1, t + 0.05, mv, self.machine_reach("aconity", d_acon))
        t = self.arm_move(t1, t + 0.05, mv, self.q_park)
        r1b = Route(d_acon, [piv["aconity"], (piv["aconity"][0], LANE_S), (piv["ded"][0], LANE_S), piv["ded"],
                             d_ded[:2]], end_heading=d_ded[2])
        t1.drives.append((t + 0.1, r1b))
        # ---- unit 2: park, out of the wire EDM's dock, along the south lane, into Shuttle 2's dock
        t = self.arm_move(t2, 0.0, mv, self.q_park)
        r2 = Route(d_edm, [piv["wire_edm"], (piv["wire_edm"][0], LANE_S), (piv["vlm2"][0], LANE_S), piv["vlm2"],
                           d_vlm2[:2]], end_heading=d_vlm2[2], reverse_first=True)
        go2 = max(t + 0.05, p.get("go2", 0.6))
        t2.drives.append((go2, r2))
        t = go2 + r2.secs
        self.tray_moves["L"] = (t - 0.75, t + 0.05, False)
        # (no camera check at a Shuttle: its post stands 1.33 m to the side, beyond a gripper-down reach)
        for dx in (-250.0, 250.0, 0.0):
            t = self.arm_move(t2, t + 0.05, mv, self.tray_reach(d_vlm2, dx, dz))
        t = self.arm_move(t2, t + 0.05, mv, self.q_park)
        a = t + 0.05
        self.tray_moves["L"] = (self.tray_moves["L"][0], self.tray_moves["L"][1], False)
        self.tray_back_L = (a, a + 0.7)
        r2b = Route(d_vlm2, [piv["vlm2"], (piv["vlm2"][0], LANE_S), (piv["fumehood"][0], LANE_S), piv["fumehood"],
                             d_hood[:2]], end_heading=d_hood[2], reverse_first=True, reverse=(1,))
        t2.drives.append((a + 0.1, r2b))
        self.timeline = dict(
            unit1=dict(start="Shuttle 1, tray B", drive1=[t1.drives[0][0], t1.drives[0][0] + r1.secs],
                       drive2=[t1.drives[1][0], t1.drives[1][0] + r1b.secs]),
            unit2=dict(start="wire EDM", drive1=[go2, go2 + r2.secs], drive2=[a + 0.1, a + 0.1 + r2b.secs]),
            tray_B_back=list(self.tray_moves["B"][:2]), tray_L_in=list(self.tray_moves["L"][:2]),
            tray_L_back=list(self.tray_back_L), arm_moves=[len(t1.arms), len(t2.arms)])
        print(f"{NAME}: plan {json.dumps(self.timeline)}", flush=True)

    def _solve(self, tr, Tw):
        rb = tr.unit.robot
        self.set_state(0.0)
        tr.unit.set(tr.pose0)
        self.sc.apply()
        import collide
        Tb = np.linalg.inv(self.sc.world(rb.root)) @ Tw
        cands = collide.ik_all(rb.model, Tb, self.q_park)
        if not cands:
            print(f"{NAME}: {tr.unit.name}: no IK for its first pose; parked", flush=True)
            return self.q_park
        chk = rb.checker()
        world = chk.snapshot()
        for q in cands:
            if not chk.collisions(q, rb.close, world, chk.touching(q, rb.close, world)):
                return q
        return cands[0]

    # tray L goes back too (a second move on the same tray): folded into trays_at
    def _trays_at_full(self, t):
        out = Shot.trays_at(self, t)
        a, b = getattr(self, "tray_back_L", (1e9, 1e9))
        if t >= a:
            saved = self.tray_moves["L"]
            self.tray_moves["L"] = (a, b, True)
            out["L"] = Shot.trays_at(self, t)["L"]
            self.tray_moves["L"] = saved
        return out

    # ------------------------------------------------------------------------------------------ frames
    def frames(self):
        return int(round(SECONDS * FPS))

    def render(self, path: Path | None, audit: bool, every: int = 1, stills=()):
        """Every frame: state, the auditor (audit), the picture (path). -> the audit's report."""
        import collide
        sc = self.sc
        aud = None
        if audit:
            aud = sc.auditor if AUDIT else collide.Auditor(sc)
            if not AUDIT:
                sc.frame_hooks.append(aud)
            sc._inline_checked = True
        enc = encoder(path, sc.size, crf=14, preset="medium") if path is not None and not AUDIT else None
        n = self.frames()
        t_start = time.time()
        shots = {}
        for f in range(n):
            t = f / FPS
            self.set_state(t)
            sc.n = f
            sc.label = f"{t:05.2f} s"
            if aud is not None and f % every == 0:
                aud(sc)
            if enc is not None or f in stills:
                img = sc.render_base()
                if enc is not None:
                    enc.stdin.write(np.ascontiguousarray(img[:, :, :3]).tobytes())
                if f in stills:
                    shots[f] = img[:, :, :3].copy()
            if f % 30 == 0:
                print(f"{NAME}: frame {f}/{n} at {time.time() - t_start:.0f} s", flush=True)
        if enc is not None:
            enc.stdin.close()
            enc.wait()
        rep = None
        if aud is not None:
            sc.n = n
            rep = aud.save()
            if not AUDIT:
                sc.frame_hooks.remove(aud)
        return rep, shots


def still_png(img, path):
    from PIL import Image
    Image.fromarray(img).save(path)


def main(serve=False):
    sh = Shot()
    sh.trays_at = sh._trays_at_full
    sh.cam_args = (FOCUS0, FOCUS1, ORBIT0, ORBIT1)
    sh.plan()
    if not serve:
        rep, _ = sh.render(None if AUDIT else CLIP, audit=True)
        meta = dict(name=NAME, seconds=SECONDS, fps=FPS, frames=sh.frames(), size=list(sh.sc.size), speedup=SPEEDUP,
                    camera=dict(focus=[FOCUS0, FOCUS1], orbit_az_el_mm=[ORBIT0, ORBIT1], view_angle=VIEW_ANGLE),
                    timeline=sh.timeline, trays_loaded=os.environ.get("VLAB_ONLY_TRAYS"),
                    audit=None if rep is None else {k: rep.get(k) for k in ("frames_checked",
                                                                           "frames_with_collisions")})
        if not AUDIT:
            (DEST / "speed_render.json").write_text(json.dumps(meta, indent=1) + "\n")
            print(f"{CLIP}: {CLIP.stat().st_size / 1e6:.1f} MB", flush=True)
        return
    # serve: build once, then commands from /tmp/ov_cmd.json ({"seq": n, "cmd": ...}), results in /tmp/ov_done_<n>.json
    done = 0
    while True:
        cmd_path = Path("/tmp/ov_cmd.json")
        if not cmd_path.exists():
            time.sleep(2)
            continue
        try:
            c = json.loads(cmd_path.read_text())
        except Exception:                                  # noqa: BLE001  (half-written)
            time.sleep(1)
            continue
        if c.get("seq", 0) <= done:
            time.sleep(2)
            continue
        done = c["seq"]
        res = {"seq": done}
        try:
            if c.get("cmd") == "reload":            # this file's code again, on the scene already built
                import importlib
                sys.modules.pop("overview_speed", None)
                mod = importlib.import_module("overview_speed")
                sh.__class__ = mod.Shot
                sh.trays_at = sh._trays_at_full
                globals().update({k: getattr(mod, k) for k in ("FOCUS0", "FOCUS1", "ORBIT0", "ORBIT1")})
                sh.cam_args = (mod.FOCUS0, mod.FOCUS1, mod.ORBIT0, mod.ORBIT1)
                c.setdefault("plan", {})
            if c.get("plan") is not None:
                for tr in sh.tracks:
                    tr.drives.clear()
                    tr.arms.clear()
                sh.plan(c["plan"])
                res["timeline"] = sh.timeline
            if "cam" in c:
                sh.cam_args = tuple(tuple(v) for v in c["cam"])
            if c["cmd"] == "stills":
                # [(t, cam or null)] -> /tmp/ov_still_<seq>_<i>.png
                for i, (t, cam) in enumerate(c["at"]):
                    sh.set_state(t)
                    if cam:
                        sh.sc.cam = [tuple(v) for v in cam]
                    if c.get("view_angle"):
                        sh.sc.view_angle = c["view_angle"]
                    img = sh.sc.render_base()
                    still_png(img[:, :, :3], f"/tmp/ov_still_{done}_{i}.png")
                sh.sc.view_angle = VIEW_ANGLE
            elif c["cmd"] == "audit":
                rep, _ = sh.render(None, audit=True, every=c.get("every", 1))
                res["audit"] = {k: rep.get(k) for k in ("frames_checked", "frames_with_collisions", "runs")}
                res["movers"] = rep.get("movers", {}).get("frames_with_collisions") if isinstance(
                    rep.get("movers"), dict) else None
            elif c["cmd"] == "render":
                rep, _ = sh.render(CLIP, audit=c.get("audit", True))
                meta = dict(name=NAME, seconds=SECONDS, fps=FPS, frames=sh.frames(), size=list(sh.sc.size),
                            speedup=SPEEDUP, camera=dict(args=sh.cam_args, view_angle=VIEW_ANGLE),
                            timeline=sh.timeline, trays_loaded=os.environ.get("VLAB_ONLY_TRAYS"),
                            audit=None if rep is None else {k: rep.get(k) for k in ("frames_checked",
                                                                                   "frames_with_collisions")})
                (DEST / "speed_render.json").write_text(json.dumps(meta, indent=1, default=list) + "\n")
                res["clip"] = str(CLIP)
            elif c["cmd"] == "quit":
                Path(f"/tmp/ov_done_{done}.json").write_text(json.dumps(res))
                return
        except Exception as e:                             # noqa: BLE001
            import traceback
            res["error"] = repr(e)
            res["trace"] = traceback.format_exc()
        Path(f"/tmp/ov_done_{done}.json").write_text(json.dumps(res, default=str))


if __name__ == "__main__":
    main(serve=len(sys.argv) > 1 and sys.argv[1] == "serve")

"""CB154 from PR 441's true-scale three.js model, drawn in PR 318's Scene.

export_cb154.mjs dumps PR 441's scene (built by its own main.js, unchanged) to .cache/cb154.json. This module
reads that file and adds the room to a Scene: the same geometry, the same positions, the same colours.

Frame: millimetres, z up. PR 441's plan coordinates (metres: x to the right of the Facilities plan, y down the
page) map to world (x, -y) * 1000, so the page-top wall (east) is y = 0, the main entrance on the page-bottom wall
(west, corridor 101) is at y = -9565, and the atomizer enclosure fills the corner x 0..4267, y -3139..0.

    room = cb154.Room(sc)                 # adds everything
    room.xy(2.18, 0.50)                   # plan metres -> world mm
    room.station("atomizer")              # {"xy": (x, y), "elev": mm, "box": (lo, hi), "est": bool, ...}
    room.cutaway()                        # walls between the camera and the room drop to a low curb (PR 441's rule)
    room.door("entrance", u)              # swing a door: u 0 shut .. 1 open
    room.push_strips(side, xy, heading)   # part a strip curtain around something passing through

Nothing is moved or resized. Station positions PR 441 marks as estimated (est: the dehumidifier, the AirGradient,
the enclosure camera and the powder doser) are kept as they are; Room.estimated lists them. PR 441's yellow camera
view cones are diagram marks, not objects, so they are left out, as are its labels (HTML, never in the scene).
"""
from __future__ import annotations

import base64
import json
import math

import numpy as np

from . import base
from .base import R, T

FT = 304.8
JSON = base.CACHE / "cb154.json"
# PR 441 spaces the enclosure's frame posts evenly, every 3.5 ft (1.067 m) along each side, whatever the doorways do,
# so one post lands inside each strip-curtain opening: x 3180..3220 in the page-bottom doorway (3018..3993) and
# y -2113..-2073 in the page-right one (-2865..-1890). With them, the clear width is 0.77 m and 0.75 m; a MiR250 with
# its Class D unit is 0.79 m across, so no route into the enclosure exists. Issue #444 (2026-11-30): the printer
# stands inside, so the arms must get in, and these two posts are left out of the scene. LPBF_DOORWAY_POSTS=1 keeps
# them. Sterling is to confirm whether the real doorways are clear.
import os as _os
KEEP_DOORWAY_POSTS = _os.environ.get("LPBF_DOORWAY_POSTS", "") == "1"


def doorway_posts(meta):
    """{(tag, k)} of the enclosure's frame posts (24-vertex boxes k of 'enclosure:side:N'/panelEdge) that stand inside
    a strip-curtain opening, from PR 441's own side and opening data (plan metres along the side)."""
    out = set()
    for i, s in enumerate(meta["enclosure"]["sides"]):
        a, b = np.array(s["a"], float), np.array(s["b"], float)
        u = (b - a) / np.linalg.norm(b - a)
        for o in s.get("openings", []):
            out.add((f"enclosure:side:{i}", tuple(a), tuple(u), float(o["from"]), float(o["to"])))
    return out


def drop_doorway_posts(m, pts, faces, meta):
    """pts, faces of a merged 'enclosure:side:N'/panelEdge mesh with the posts inside a doorway removed (world mm
    points as cb154 builds them). Anything else passes through unchanged."""
    if KEEP_DOORWAY_POSTS or m["mat"] != "panelEdge" or not m["tag"].startswith("enclosure:side:"):
        return pts, faces
    keep = np.ones(len(pts), bool)
    for tag, a, u, lo, hi in doorway_posts(meta):
        if tag != m["tag"]:
            continue
        for k in range(len(pts) // 24):
            q = pts[k * 24:(k + 1) * 24]
            if q[:, 2].min() > 100.0:                    # a header or top rail, not a post
                continue
            c = q[:, :2].mean(0) / 1000.0                # world mm -> plan metres (x, -y)
            along = float((np.array([c[0], -c[1]]) - np.array(a)) @ np.array(u))
            if lo < along < hi:
                keep[k * 24:(k + 1) * 24] = False
    if keep.all():
        return pts, faces
    idx = -np.ones(len(pts), np.int64)
    idx[keep] = np.arange(int(keep.sum()))
    f = np.asarray(faces, np.int64).reshape(-1, 3)
    f = f[keep[f].all(1)]
    return pts[keep], idx[f]
# opacity used here for PR 441's see-through materials (its own values)
DOORS = {0: "154-2", 1: "154A", 2: "entrance", 3: "154-1"}
# (ambient, diffuse) for the room's large pale surfaces, so PR 441's floor and wall colours read as it draws them
# (its renderer tone-maps; PR 318's light kit adds up to more than 1 on a pale surface facing the key light)
SOFT = {"floor": (0.36, 0.56), "wall": (0.52, 0.40), "white": (0.34, 0.60), "boardWhite": (0.34, 0.60), "pvc": (0.34, 0.60),
        "offwhite": (0.34, 0.60), "laminate": (0.34, 0.60)}


def _arr(b64, dtype, cols):
    return np.frombuffer(base64.b64decode(b64), dtype=dtype).reshape(-1, cols)


def _shine(m):
    return float(min(1.0, max(0.05, 0.55 * (1.0 - m["roughness"]) + 0.5 * m["metalness"])))


class Room:
    def __init__(self, sc, group="cb154", booth_opacity=None, roof=True, skip_stations=(), skip_props=()):
        """booth_opacity: opacity of the enclosure's steel panels (None keeps PR 441's see-through 0.28; 1.0 draws the
        real opaque galvanized sheet). skip_stations: station ids left out (e.g. when a detailed model from PR 318
        stands in the same spot)."""
        if not JSON.exists():
            raise SystemExit(f"{JSON} is missing: node export_cb154.mjs .sources/lab-tour .cache/cb154.json")
        d = json.loads(JSON.read_text())
        self.sc, self.group, self.meta = sc, group, d["meta"]
        room = self.meta["room"]
        self.W, self.L, self.H = room["w"] * 1000, room["l"] * 1000, room["h"] * 1000
        enc = self.meta["enclosure"]
        self.booth = dict(x1=enc["outline"][2][0] * 1000, y1=-enc["outline"][2][1] * 1000, h=enc["h"] * 1000)
        self.names: dict[str, list[str]] = {}          # tag -> actor names
        self.wall_groups: dict[int, dict] = {}
        self._doors: dict[str, dict] = {}
        self.strips: dict[int, list[dict]] = {}
        sc.gmat[group] = np.eye(4)
        door_meshes = {}
        for m in d["meshes"]:
            if m["mat"] == "cone":
                continue
            tag = m["tag"]
            parts = tag.split(":")
            if parts[0] == "station" and parts[1] in skip_stations:
                continue
            if parts[0] == "prop" and (int(parts[1]) in skip_props or parts[2] in skip_props):
                continue
            if tag == "enclosure:roof" and not roof and m["mat"] == "roof":
                continue
            v = _arr(m["v"], np.float32, 3).astype(float)
            pts = np.column_stack([v[:, 0], -v[:, 2], v[:, 1]]) * 1000.0
            pts, fcs = drop_doorway_posts(m, pts, _arr(m["f"], np.uint32, 3), self.meta)
            poly = base.poly(pts, fcs)
            mat = m["material"]
            col = base.rgb(mat["color"])
            op = float(mat["opacity"])
            if booth_opacity is not None and m["mat"] == "panel":
                op = booth_opacity
            g = group
            if parts[0] == "wall":
                i = int(parts[1])
                if len(parts) == 4:                      # wall:i:door:j
                    g = f"{group}:door:{i}:{parts[3]}"
                    door_meshes[(i, int(parts[3]))] = (g, pts)
                else:
                    g = f"{group}:wall:{i}:{parts[2]}"
                self.wall_groups.setdefault(i, {})[parts[2] if len(parts) == 3 else f"door{parts[3]}"] = g
            elif parts[0] == "station":
                g = f"{group}:{parts[1]}"
            elif parts[0] == "enclosure" and m["mat"] == "strip":
                side = int(parts[2])
                self._add_strips(side, poly, col, op, _shine(mat))
                continue
            elif parts[0] == "enclosure":
                g = f"{group}:booth"
            name = f"{group}/{tag}/{m['mat']}"
            kw = dict(specular=_shine(mat))
            if mat["emissiveIntensity"] > 0:
                kw["ambient"] = 0.75
            if m["mat"] in SOFT:                         # big pale surfaces: PR 318's light kit would clip them to white
                kw.update(ambient=SOFT[m["mat"]][0], diffuse=SOFT[m["mat"]][1])
            sc.add(name, poly, col, g, opacity=op, **kw)
            sc.__dict__.setdefault("hints", {})[name] = dict(metal=float(mat["metalness"]), rough=float(mat["roughness"]),
                                                             emit=float(mat["emissiveIntensity"]), mat=m["mat"])
            if g != group:
                sc.parent[g] = group
                sc.gmat.setdefault(g, np.eye(4))
            self.names.setdefault(tag, []).append(name)
        # walls start whole; the curbs show only where cutaway() cuts a wall
        for i, gs in self.wall_groups.items():
            self._wall(i, cut=False)
        # doors: match PR 441's ROOM.doors (hinge, closed end, open end) to the leaf drawn in each opening
        for k, dr in enumerate(room["doors"]):
            hinge = np.array(self.xy(*dr["hinge"]))
            closed = np.array(self.xy(*dr["closed"]))
            opened = np.array(self.xy(*dr["open"]))
            mid = (hinge + closed) / 2
            best = min(door_meshes.items(), key=lambda kv: np.linalg.norm(kv[1][1][:, :2].mean(0) - mid))
            a, b = closed - hinge, opened - hinge
            ang = math.degrees(math.atan2(a[0] * b[1] - a[1] * b[0], float(a @ b)))
            self._doors[DOORS.get(k, str(k))] = dict(group=best[1][0], hinge=hinge, angle=ang, wall=best[0][0])
        self.stations = {}
        for s in self.meta["stations"]:
            box = s.get("box")
            lo = hi = None
            if box:
                a, b = np.array(box["min"]), np.array(box["max"])
                lo = np.array([a[0], -b[2], a[1]]) * 1000
                hi = np.array([b[0], -a[2], b[1]]) * 1000
            self.stations[s["id"]] = dict(xy=self.xy(s["x"], s["y"]), elev=s.get("elev", 0.0) * 1000, lo=lo, hi=hi,
                                          est=bool(s.get("est")), facing=s.get("facing", "down"), name=s["name"])
        self.estimated = [k for k, s in self.stations.items() if s["est"]]

    # ------------------------------------------------------------------ coordinates
    @staticmethod
    def xy(px, py):
        """PR 441 plan metres (x right, y down the page) -> world mm."""
        return (px * 1000.0, -py * 1000.0)

    @staticmethod
    def ft(fx, fy):
        """PR 441 plan feet -> world mm."""
        return (fx * FT, -fy * FT)

    def station(self, sid):
        return self.stations[sid]

    def station_names(self, sid):
        return [n for t, ns in self.names.items() if t == f"station:{sid}" for n in ns]

    def show_station(self, sid, a=1.0):
        for n in self.station_names(sid):
            self.sc.alpha[n] = a

    # ------------------------------------------------------------------ walls
    def _wall(self, i, cut):
        sc, gs = self.sc, self.wall_groups[i]
        for role, g in gs.items():
            vis = (role == "curb") == cut if role in ("full", "curb") else not cut
            for n in sc.members(g):
                sc.alpha[n] = 1.0 if vis else 0.0

    def cutaway(self, eye=None, force=()):
        """PR 441's rule: a wall with the camera on its outer side drops to its 120 mm curb, so the room is never
        hidden behind its own walls. `force` lists wall indices to cut whatever the camera does. The closet's grey
        roof stays. Call once per shot, or add `room.cutaway` to sc.frame_hooks to follow a moving camera."""
        eye = np.asarray(self.sc.cam[0] if eye is None else eye, float)
        walls = self.meta["room"]["walls"]
        for i in self.wall_groups:
            if i >= len(walls):                           # pilasters: never cut
                continue
            w = walls[i]
            a = np.array(self.xy(*w["a"]))
            n = np.array([w["n"][0], -w["n"][1]], float)
            outside = float((eye[:2] - a) @ n) > 10.0
            self._wall(i, cut=(outside or i in force) and w.get("cut", True) is not False)
        self._audit(eye)

    def solids(self):
        """The room's solid blocks a camera must never be inside (world mm boxes, x/y only, with their height): the two
        pilasters, the column and the closet."""
        r = self.meta["room"]
        out = []
        for k, p in enumerate(r.get("pilasters", [])):
            out.append((f"pilaster {k}", p["x0"], p["y0"], p["x1"], p["y1"]))
        for k, c in enumerate(r.get("columns", [])):
            h = c["s"] / 2
            out.append((f"column {k}", c["x"] - h, c["y"] - h, c["x"] + h, c["y"] + h))
        for k, b in enumerate(r.get("blocked", [])):
            out.append((f"closet {k}", b["x0"], b["y0"], b["x1"], b["y1"]))
        boxes = []
        for name, x0, y0, x1, y1 in out:
            (ax, ay), (bx, by) = self.xy(x0, y0), self.xy(x1, y1)
            boxes.append((name, min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)))
        return boxes

    def _audit(self, eye, margin=120.0):
        """Say so (once per entry) when the camera's eye is inside, or within `margin` of, one of the room's solid
        blocks below the ceiling: the view would then be filled by its inside faces. Issue #444's video 2 flew
        through the east pilaster for three seconds before this check existed."""
        if eye[2] > float(self.meta["room"]["h"]) * 1000.0 + margin:
            hit = None
        else:
            hit = next((b[0] for b in self.solids() if b[1] - margin <= eye[0] <= b[3] + margin
                        and b[2] - margin <= eye[1] <= b[4] + margin), None)
        if hit != getattr(self, "_inside", None):
            self._inside = hit
            if hit:
                frame = getattr(self.sc, "n", "?")
                print(f"!! camera inside or touching the {hit} at frame {frame} (eye {np.round(eye).tolist()})", flush=True)

    def hook(self, force=()):
        """A frame hook that keeps the cutaway following the camera."""
        def f(sc):
            self.cutaway(force=force)
        return f

    # ------------------------------------------------------------------ doors
    def door(self, which, u):
        """Swing a door leaf about its hinge: u 0 shut, 1 open as PR 441's plan draws it (about 90 degrees)."""
        d = self._doors[which]
        hx, hy = d["hinge"]
        self.sc.gmat[d["group"]] = R((0, 0, 1), d["angle"] * float(u), (hx, hy, 0.0))

    def door_to(self, which, u1, u0=None):
        state = {"u": 0.0 if u0 is None else u0}

        def up(u):
            self.door(which, state["u"] + (u1 - state["u"]) * u)
            if u >= 1.0:
                state["u"] = u1
        return up

    # ------------------------------------------------------------------ strip curtains
    def _add_strips(self, side, poly, col, op, shine):
        """Each vinyl strip becomes its own group, hinged at its top edge, so something passing can part them."""
        bodies = poly.split_bodies() if poly.n_cells else []
        lst = self.strips.setdefault(side, [])
        for k, b in enumerate(bodies):
            b = b.extract_surface(algorithm=None) if hasattr(b, "extract_surface") else b
            lo, hi = np.array(b.bounds[0::2]), np.array(b.bounds[1::2])
            g = f"{self.group}:strip:{side}:{k}"
            name = f"{self.group}/enclosure:side:{side}/strip/{k}"
            self.sc.add(name, b.triangulate(), col, g, opacity=op, specular=shine)
            self.sc.__dict__.setdefault("hints", {})[name] = dict(metal=0.0, rough=0.2, emit=0.0, mat="strip")
            self.sc.parent[g] = self.group
            self.sc.gmat[g] = np.eye(4)
            along_x = (hi[0] - lo[0]) > (hi[1] - lo[1])      # the strip's width runs along x (page-bottom face) or y
            lst.append(dict(group=g, top=np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2]]), along_x=along_x,
                            h=hi[2] - lo[2]))
            self.names.setdefault(f"enclosure:side:{side}", []).append(name)

    def push_strips(self, side, xy, half_width=420.0, reach=900.0, height=1300.0, going=None, cap=72.0):
        """Part strip curtain `side` (0: the page-bottom face's doorway, 1: the page-right face's) around something at
        world xy: strips within half_width of it sideways swing up and away, more the nearer it is to the doorway.

        going: the way it travels through the doorway, +1 or -1 along world y (side 0) or x (side 1). The strips then
        swing that way on both sides of the doorway, trailing behind it; None swings them away from the side it is on
        (so they swing back towards it once it is through). cap: the most a strip swings (deg). The strips are drawn
        rigid and 2 m long: swung 64 deg (height 1700 mm, as video 2's lift table has them) they reach 1.86 m into the
        enclosure, onto the multi-doser's table; 40 deg keeps them 0.4 m short of it and off the printer's bench
        (video 4b's STRIP_CAP). They are soft for the audits (vinyl; they bend round what passes)."""
        x, y = float(xy[0]), float(xy[1])
        for s in self.strips.get(side, []):
            top = s["top"]
            if s["along_x"]:
                lateral, through = x - top[0], y - top[1]
                axis = (1, 0, 0)
            else:
                lateral, through = y - top[1], x - top[0]
                axis = (0, 1, 0)
            near = max(0.0, 1.0 - abs(through) / reach) * max(0.0, 1.0 - max(0.0, abs(lateral) - half_width * 0.6) / (half_width * 0.6))
            # the strip is pushed in the direction of travel: it trails behind whatever passes
            lift = math.degrees(math.atan2(height, max(abs(through), 150.0))) * 0.75
            ang = near * min(72.0, cap, lift)
            if going is None:
                sign = 1.0 if through >= 0 else -1.0
            else:
                sign = -1.0 if going > 0 else 1.0
            if s["along_x"]:
                sign = -sign
            self.sc.gmat[s["group"]] = R(axis, sign * ang, tuple(top)) if ang > 0.2 else np.eye(4)

    def rest_strips(self):
        for lst in self.strips.values():
            for s in lst:
                self.sc.gmat[s["group"]] = np.eye(4)

    # ------------------------------------------------------------------ views
    def overview_cam(self):
        """PR 441's three-quarter overview, in this frame."""
        o = self.meta_overview()
        return o

    def meta_overview(self):
        t = np.array([self.W / 2, -(self.L / 2 + 300.0), 300.0])
        az, el, dist = math.radians(36.0), math.radians(47.0), 22500.0
        eye = t + dist * np.array([math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)])
        return [tuple(eye), tuple(t), (0, 0, 1)]

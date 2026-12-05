"""PR 318's approach finders (alloy_charge.movie's closures aim, pre, line_clear and radial), for any arm and scene.

    ap = approach.Approach(sc, rb)
    d = ap.aim(p, [(150, 30), (0, 0)], ap.radial(p))       # a clear level direction at p, nearest the radial one
    step(1.2, ap.pre(ap.lvl(p - d * 150, d), ap.lvl(p, d), close))   # a joint move into a branch whose line on is clear

Copied with their docstrings, from alloy_charge.py at the pinned commit; only `rb`, `sc` and the arm's base are
passed in instead of being read from the enclosing function.
"""
from __future__ import annotations

import math

import numpy as np

import props as P                 # noqa: E402  (PR 318)


def lvl(p, toward=(0.0, 1.0, 0.0)):
    """A level tool pose at p, pointing along `toward` (alloy_charge.lvl)."""
    return P.tcp_frame(tuple(float(v) for v in p), tuple(float(v) for v in toward), 0.0)


def dwn(p):
    """A tool pose at p pointing straight down (alloy_charge.dwn)."""
    return P.tcp_frame(tuple(float(v) for v in p), (0.0, 0.0, -1.0), 0.0)


class Approach:
    def __init__(self, sc, rb):
        self.sc, self.rb = sc, rb
        self.lvl, self.dwn = lvl, dwn

    def base_xy(self):
        return self.sc.world(self.rb.root)[:2, 3].copy()

    def line_clear(self, chk, W, inv, T0, T1, c, only, n=20, free=()):
        """Whether some IK branch at T0, clear, follows the straight tool line to T1 without a wrist flip and clear of
        everything but `only` (at T1, where the gripper may touch what it takes) and `free` (anywhere: the part the arm
        will be carrying along this line), as pre() will need."""
        import collide
        import ur_arm
        from scipy.spatial.transform import Rotation, Slerp
        rb = self.rb
        sl = Slerp([0.0, 1.0], Rotation.from_matrix(np.stack([T0[:3, :3], T1[:3, :3]])))
        for q0 in collide.ik_all(rb.model, inv @ T0, rb.q):
            if chk.collisions(q0, c, W, set(free), first=True):
                continue
            q, path, ok = q0, [], True
            for s_ in np.linspace(0.0, 1.0, n + 1)[1:]:
                M = np.eye(4)
                M[:3, :3] = sl([s_]).as_matrix()[0]
                M[:3, 3] = T0[:3, 3] + (T1[:3, 3] - T0[:3, 3]) * s_
                qn = ur_arm.ik(rb.model, inv @ M, q)
                if np.abs(qn - q).max() > np.radians(25):
                    ok = False
                    break
                q = qn
                path.append(q)
            if not ok:
                continue
            allow = (chk.touching(path[-1], c, W) & set(only or ())) | set(free)
            if not any(chk.collisions(x, c, W, allow, first=True) for x in path):
                return True
        return False

    def aim(self, p, offs, prefer, step=15, close=None, only=None, fallback=True, lines=()):
        """The horizontal direction to aim a level gripper at p: the clear one nearest `prefer`. offs lists the poses
        the moves use, as (distance back along the direction, height up) from p; each must have an IK solution clear of
        everything (collide.py), and the arm's own links, with what it holds. An entry of offs may carry a third number,
        the gripper's closure there; `close` is the default (the closure as it is now if None). `only`: the groups the
        gripper may touch at the contact pose (default: whatever it touches there); if no direction passes with it, any
        contact there is allowed. `lines`: straight tool lines ((back, up), (back, up), closure, free groups) that must
        also be clear in one IK branch (line_clear)."""
        import collide
        sc, rb = self.sc, self.rb
        chk = rb.checker()
        W = chk.snapshot()
        c = rb.close if close is None else close
        a0 = math.atan2(prefer[0], prefer[1])
        angs = sorted(range(-180, 180, step),
                      key=lambda g: abs((math.radians(g) - a0 + math.pi) % (2 * math.pi) - math.pi))
        inv = np.linalg.inv(sc.world(rb.root))
        for g in angs:
            a = math.radians(g)
            d = np.array([math.sin(a), math.cos(a), 0.0])
            ok = True
            for o in offs:
                back, up = o[:2]
                cc = o[2] if len(o) > 2 else c
                Tb = inv @ lvl(np.asarray(p, float) - d * back + (0, 0, up), d)
                contact = back < 1 and up < 3
                good = False
                for q in collide.ik_all(rb.model, Tb, rb.q):
                    allow = chk.touching(q, cc, W) if contact else set()
                    if only is not None:
                        allow &= set(only)
                    if not chk.collisions(q, cc, W, allow, first=True):
                        good = True
                        break
                if not good:
                    ok = False
                    break
            for (b0, u0), (b1, u1), cc, free in (lines if ok else ()):
                Pp = np.asarray(p, float)
                if not self.line_clear(chk, W, inv, lvl(Pp - d * b0 + (0, 0, u0), d), lvl(Pp - d * b1 + (0, 0, u1), d),
                                       cc, only, free=free):
                    ok = False
                    break
            if ok:
                return d
        if not fallback:
            return None
        if only is not None:
            print(f"note: no level approach at {np.round(p).tolist()} touching only {sorted(only)}; any contact "
                  f"allowed", flush=True)
            return self.aim(p, offs, prefer, step, close, None)
        print(f"warning: no clear level approach at {np.round(p).tolist()}", flush=True)
        return np.array([prefer[0], prefer[1], 0.0], float)

    def radial(self, p, ref=None, lim=35.0):
        """A level gripper aimed along the line from the arm's base to p, within `lim` degrees of `ref` (default: that
        line itself)."""
        v = np.asarray(p[:2], float) - self.base_xy()
        a = math.atan2(v[0], v[1])
        if ref is None:
            return np.array([math.sin(a), math.cos(a), 0.0])
        a0 = math.atan2(ref[0], ref[1])
        da = (a - a0 + math.pi) % (2 * math.pi) - math.pi
        da = max(-math.radians(lim), min(math.radians(lim), da))
        return np.array([math.sin(a0 + da), math.cos(a0 + da), 0.0])

    def pre(self, T_pre, T_at, close=None):
        """A joint move to T_pre in an IK branch from which the straight line on to T_at is clear and doesn't flip
        (collide.py), the nearest such; else the planner's own choice of branch."""
        import collide
        import ur_arm
        from scipy.spatial.transform import Rotation, Slerp
        sc, rb = self.sc, self.rb
        c = rb.close if close is None else close
        chk = rb.checker()
        W = chk.snapshot()
        inv = np.linalg.inv(sc.world(rb.root))
        sl = Slerp([0.0, 1.0], Rotation.from_matrix(np.stack([T_pre[:3, :3], T_at[:3, :3]])))
        for q0 in collide.ik_all(rb.model, inv @ T_pre, rb.q):
            if chk.collisions(q0, c, W, set(), first=True):
                continue
            q, path, ok = q0, [q0], True
            for s_ in np.linspace(0.0, 1.0, 21)[1:]:
                M = np.eye(4)
                M[:3, :3] = sl([s_]).as_matrix()[0]
                M[:3, 3] = T_pre[:3, 3] + (T_at[:3, 3] - T_pre[:3, 3]) * s_
                qn = ur_arm.ik(rb.model, inv @ M, q)
                if np.abs(qn - q).max() > np.radians(25):
                    ok = False
                    break
                q = qn
                path.append(q)
            if not ok:
                continue
            allow = chk.touching(path[-1], c, W)
            if any(chk.collisions(x, c, W, allow, first=True) for x in path[1:]):
                continue
            return rb.joint_to(q1=q0)
        print(f"note: no IK branch with a clear line on from {np.round(T_pre[:3, 3]).tolist()}", flush=True)
        return rb.joint_to(Tw=T_pre)

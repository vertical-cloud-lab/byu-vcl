"""Quasi-static rocking model of a deck part held by clip-in keys (issue #354).

One rigid body (the part with its keys pressed or glued in) on the deck, seen in one vertical
section: x across the key line (roll) or y along it (pitch). The deck top is z = 0. The body has
three degrees of freedom, (u, v, th): horizontal and vertical movement of the point (0, 0) and a
rotation, positive when it lifts the +x side. A horizontal force F acts at height H.

Contacts are stiff one-sided springs (penalty method), so "rigid" means a few microns:
  - the part's bottom on the deck, sampled every 0.25 mm across its footprint, weighted by the
    footprint's length along the other axis;
  - each key's pill against the slot walls, at the top and bottom of its locating faces (only
    while those points are inside the deck's thickness), and an optional side spring's bump
    against one wall;
  - each key's latch: a vertical spring that pulls the key down once it has lifted past its free
    play (negative free play = preload), up to the force at which the barbs let go;
  - optional pads under the part (a spring per sample point, with a free thickness).
Gravity acts at the centre of mass. The equilibrium for each force is the minimum of the total
potential energy, found with scipy from the previous solution, so the whole push is a path.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import minimize

K_RIGID = 2.0e4      # N/mm per contact point: slot walls (a few microns at the loads here)
K_DECK = 2.0e5       # N/mm for the whole footprint on the deck


@dataclass
class Key:
    x: float                 # key centre in the section (mm)
    n: int = 1               # keys at this x (along the other axis)
    pill: float = 10.4       # locating width in this section (mm)
    slot: float = 10.5       # slot width in this section (mm)
    h: float = 5.9           # height of the locating faces, from the deck top down (mm)
    play: float = 0.456      # latch free lift before it pulls (mm); negative = preload
    k_v: float = 4.93        # latch's vertical stiffness per key once engaged (N/mm)
    f_pop: float = 4.3       # pull on one key at which its barbs let go (N)
    k_side: float = K_RIGID  # pill-to-wall stiffness per contact point (N/mm); lower for spring tabs
    side_pre: float = 0.0    # interference a side (mm) that preloads the side contacts (crush ribs)
    spring_h: float = 0.0    # side spring on the +x face: its bump stands this far proud of the pill (mm)
    k_spring: float = 0.0    # the spring's stiffness at the bump (N/mm, FEA)
    spring_z: float = -2.75  # height of the bump's contact (mm, key frame)


@dataclass
class Body:
    name: str
    xs: np.ndarray           # bottom sample points (mm)
    ws: np.ndarray           # weight of each point: footprint length along the other axis (mm)
    H: float                 # height of the push (mm)
    W: float                 # weight (N)
    zcg: float               # height of the centre of mass (mm)
    keys: list = field(default_factory=list)
    pad_k: np.ndarray | None = None   # pad stiffness per point (N/mm), or None
    pad_t: float = 0.0       # pad free thickness (mm)
    deck_t: float = 9.0


def _pos(x, z, q):
    u, v, th = q
    c, s = math.cos(th), math.sin(th)
    return x * c - z * s + u, x * s + z * c + v


def energy(q, b: Body, F: float):
    u, v, th = q
    c, s = math.cos(th), math.sin(th)
    e = -F * (-b.H * s + u) + b.W * (b.zcg * c + v)
    zb = b.xs * s + v                       # bottom points' height
    if b.pad_k is None:
        # the deck: 2e5 N/mm in all, shared over the footprint by length (a floor keeps the
        # ends of a round footprint from going soft)
        kw = K_DECK * np.maximum(b.ws, 0.05 * b.ws.max()) / np.sum(b.ws)
        pen = np.clip(-zb, 0, None)
        e += 0.5 * np.sum(kw * pen ** 2)
    else:
        comp = np.clip(b.pad_t - zb, 0, None)
        e += 0.5 * np.sum(b.pad_k * comp ** 2)
        pen = np.clip(-zb, 0, None)
        e += 0.5 * K_RIGID * np.sum(pen ** 2)
    for k in b.keys:
        lift = k.x * s + v                  # the key's top centre moves up by this
        d = lift - k.play
        if d > 0:
            e += k.n * 0.5 * k.k_v * d * d
        half = k.slot / 2 - k.side_pre
        for side in (-1, 1):
            # the pill's corners against the slot walls (while inside the deck's thickness)
            for zl in (0.0, -k.h):
                xw, zw = _pos(k.x + side * k.pill / 2, zl, q)
                if -b.deck_t <= zw <= 0.0:
                    over = side * (xw - k.x) - half          # past the wall (+)
                    if over > 0:
                        e += k.n * 0.5 * k.k_side * over * over
            # a side spring's bump against the +x wall
            if side == 1 and k.spring_h > 0:
                xw, zw = _pos(k.x + k.pill / 2 + k.spring_h, k.spring_z, q)
                if -b.deck_t <= zw <= 0.0:
                    comp = (xw - k.x) - k.slot / 2
                    if comp > 0:
                        e += k.n * 0.5 * k.k_spring * comp * comp
            # the slot's top edge against the pill's face (once the pill has lifted or tilted)
            xe, ze = k.x + side * half, 0.0
            xb = (xe - u) * c + (ze - v) * s                 # edge point in the body's frame
            zb_e = -(xe - u) * s + (ze - v) * c
            if -k.h <= zb_e <= 0.0:
                inside = k.pill / 2 - side * (xb - k.x)      # how far the edge is inside the face (+)
                if inside > 0:
                    e += k.n * 0.5 * k.k_side * inside * inside
    return e


def latch_pull(b: Body, q):
    """Pull on each key group (N per key) at state q."""
    u, v, th = q
    out = []
    for k in b.keys:
        lift = k.x * math.sin(th) + v
        out.append(max(0.0, k.k_v * (lift - k.play)))
    return out


def solve_path(b: Body, forces):
    """Equilibria along a push: list of (F, u_top, th, latch pulls, popped)."""
    q = np.zeros(3)
    # settle under gravity and any preload first
    for _ in range(2):
        q = minimize(energy, q, args=(b, 0.0), method="Nelder-Mead",
                     options={"xatol": 1e-7, "fatol": 1e-10, "maxiter": 20000}).x
    rows = []
    for F in forces:
        r = minimize(energy, q, args=(b, F), method="BFGS", options={"gtol": 1e-7, "maxiter": 2000})
        r2 = minimize(energy, r.x, args=(b, F), method="Nelder-Mead",
                      options={"xatol": 1e-8, "fatol": 1e-11, "maxiter": 20000})
        q = r2.x
        u, v, th = q
        utop = -b.H * math.sin(th) + u
        pulls = latch_pull(b, q)
        popped = any(p > k.f_pop + 1e-9 for p, k in zip(pulls, b.keys))
        rows.append((F, utop, th, pulls, popped, v))
    return rows

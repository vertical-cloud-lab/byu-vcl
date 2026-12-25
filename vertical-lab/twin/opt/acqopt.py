"""Issue 591: optimize a planner's acquisition over the whole continuous design space, not over a random list.

Round 6's planners never optimize their acquisition. ``GPBO3.propose`` (GP-BO, and SAASBO through it) scores the
384 designs of ``pool`` (192 from ``Space.sample``, 192 ``perturb_design`` moves around the best six) and takes the
best; BOFN and pKGFN score at most ``N_NET`` simulated designs; process settings come from 64 or 128 random tries.
This module is the search that replaces those lists in the new planners (``twin/opt/gpbo_ga.py``); the old planners
are left exactly as they were, so finished rows reproduce.

**One variable per element, plus every process setting** (``Domain``): 15 amounts and 8 settings for aluminum (23),
8 and 6 for copper (14). The base metal is the remainder, so the composition sums to 100 % exactly. An absent element
is a true zero in its own variable: no slots ("component 1 is element X at amount Y"), which give one alloy many
encodings and put identical alloys far apart (facebook/Ax issue 727). Internally the elements are in alphabetical
order, so the order a ``Space`` lists them in never changes a result.

**Every limit is a constraint, checked exactly** (``Domain.violations``, ``Domain.check_exact``):

* each amount is zero or between the 0.05 wt% floor and its bound (semi-continuous);
* the number of elements present is in ``k_range``. Aluminum: 2-8, from FLAIME's plan of ternary to 9-component
  subsystems (``spaces.py``'s FLAIME note). ``Space`` only drew designs that way: ``Space.check`` doesn't check it and
  ``perturb_design`` can break it. Here it is a real constraint. Copper: 1-8, every element at once if the rules
  allow. The ONR proposal searches all eight and sets no cap; ``Space``'s 1-6 has no source (Sterling, issue 591).
  A cap is an option (``Domain(..., k_range=)``, ``CU_K_RANGE``), off by default;
* the linear caps: the base metal's minimum (alloying total <= 15 or 35 wt%), and for aluminum Mg + Zn + Li <= 10,
  Cu + Mg <= 5, Sc + Zr <= 1.5;
* copper's conditional rules (Cr and Nb only where Al <= 3; Si only where Al is below 7 %; Si above 0.1 only with Nb;
  above 7 % Al, Ni >= Fe; below 1.5 % Al, Fe <= 2.3), each a disjunction. The silicon rule follows the proposal's
  table ("silicon: below 7 %", as Sterling read it on issue 591), held as Al <= 6.999 on the lab's 0.001 wt% grid;
  ``Space``'s rule (and so the old planners') allows silicon only where Al <= 3 (``CU_SI_AL_MAX``, ``si_al_max=3.0``
  for that);
* the process settings' ranges.

``check_exact`` sums with ``fractions.Fraction``, so a design it passes meets every linear cap in exact arithmetic on
its floats, whatever order anyone adds them in.

**Uniform space-filling** (``Domain.sample_uniform``): the number of elements uniform in ``k_range``, which elements
uniform, then their amounts uniform in the polytope the caps and rules leave (rejection from the box, redrawn with the
same elements until accepted), and the settings uniform in their encoded range. ``Space.sample`` scales a design back
inside the caps instead (``Space.repair``), which piles designs up near the caps (facebook/Ax issue 903).

**The search** (``optimize``):

1. A genetic algorithm (pymoo's ``GA``, Blank & Deb 2020) on the full vector of a design in its own units: amounts
   with exact zeros, and settings. Its operators add, drop and swap elements as well as move amounts and settings
   (``_Mutation``), cross designs element by element (``_Crossover``), and project only what has an obvious nearest
   point (``_Repair``: an amount below the floor to 0 or the floor, more than ``k_max`` elements to the largest
   ``k_max``, out-of-range values to their bounds). Every other limit is handled by feasibility ranking (pymoo's
   survival and tournament compare constraint violation first, Deb 2000), never by scaling a design down. The
   population starts from the best designs so far plus a broad uniform sample. Each generation's population and
   scores are kept (``log``).
2. A gradient polish (``polish``): for the best few designs the GA found, with their elements fixed (absent ones held
   at zero) and, for copper, the side of each rule's threshold they are on, every limit left is a bound or a linear
   inequality, and BoTorch's ``optimize_acqf`` (SLSQP with the constraints passed in, several restarts) moves the
   amounts and settings by the acquisition's gradient. A polished design is kept only if, after the last float
   rounding is projected away, it passes ``check_exact`` and scores better.
3. The design returned is scored exactly as returned (the acquisition of ``Domain.features`` of its own numbers,
   which equal ``Space.encode`` bit for bit).

``relaxed`` is the gradient search alone, on the problem without the element limit, the floor and copper's rules:
a reference for how much those limits cost and how much the GA leaves to gradients.

**Black-box limits** (round 8, off unless added: ``Domain.add_bb``): a limit computed from a design by a function the
planner may run, not a linear one, such as copper's calculated-liquidus cap (``add_cu_liquidus_cap``: the open
CALPHAD node's liquidus at most 1,250 degC, the cap ``spaces.py`` states and the funnel's screen applies). It is a
column of ``violations`` (so the GA ranks by it, and uniform samples meet it) and a check of ``check_exact`` (so no
design that breaks it is returned, gridded or polished). The polish's linear pieces don't hold it; a polished design
that breaks it is rejected by ``make_exact``.

Everything is simulated.
"""
from __future__ import annotations

import math
import time
from fractions import Fraction

import numpy as np

AL_GROUPS = ((("Mg", "Zn", "Li"), 10.0), (("Cu", "Mg"), 5.0), (("Sc", "Zr"), 1.5))
CU_RULES = ("Cr and Nb only where Al <= 3", "Si only where Al < 7", "Si above 0.1 only with Nb",
            "above 7 % Al, Ni >= Fe", "below 1.5 % Al, Fe <= 2.3")
CU_SI_AL_MAX = 6.999           # Si only where Al is below 7 % (the proposal's table), on the 0.001 wt% grid
CU_K_RANGE = (1, 8)            # no cap on copper's element count (the proposal sets none); a cap is an option
CU_LIQUIDUS_MAX = 1250.0       # degC: the ONR proposal's calculated-liquidus cap (spaces.py; policies.Tiered.passes)
CU_LIQUIDUS_ULP = 1e-6         # degC kept below the cap: a batch and a one-row call of the same interpolator may differ
                               # in the last bits (BLAS blocking), and the screen evaluates one row


def _relu(x):
    return np.maximum(x, 0.0)


# ================================================================================================== the domain
class Domain:
    """A campaign's designs as vectors ``z`` = (amounts in wt%, elements alphabetical; process settings in their own
    units, in the ``Space``'s order). ``features`` maps them to the GP's inputs (``Space.encode``'s numbers)."""

    def __init__(self, space, k_range=None, si_al_max=None):
        self.space = space
        self.key = space.key
        self.elements = sorted(space.elements)
        self.E = len(self.elements)
        self.proc = list(space.process)
        self.P = len(self.proc)
        self.d = self.E + self.P
        self.names = self.elements + [v.name for v in self.proc]
        self.hi = np.array([float(space.bounds[e][1]) for e in self.elements])
        self.floor = float(space.floor)
        self.k_range = tuple(int(k) for k in (k_range or (CU_K_RANGE if space.key == "onr_cu" else space.k_range)))
        self.si_al = float(CU_SI_AL_MAX if si_al_max is None else si_al_max)
        self.plo = np.array([float(v.lo) for v in self.proc])
        self.phi = np.array([float(v.hi) for v in self.proc])
        self.plog = np.array([bool(v.log) for v in self.proc])
        self.ix = {e: i for i, e in enumerate(self.elements)}
        # the GP's input order is the Space's: element j of the Space is column perm[j] of z
        self.perm = np.array([self.ix[e] for e in space.elements])
        # linear caps on the amounts: A w <= b
        rows, b, lab = [np.ones(self.E)], [100.0 - float(space.min_balance)], [f"{space.balance} >= {space.min_balance}"]
        if self.key == "flaime_al":
            for grp, cap in AL_GROUPS:
                r = np.zeros(self.E)
                for e in grp:
                    r[self.ix[e]] = 1.0
                rows.append(r)
                b.append(cap)
                lab.append(" + ".join(grp) + f" <= {cap:g}")
        self.A, self.b, self.cap_labels = np.array(rows), np.array(b), lab
        self.cu = self.key == "onr_cu"
        self.cu_rules = list(CU_RULES)
        self.cu_rules[1] = f"Si only where Al <= {self.si_al:g}"
        self.labels = ["bounds", "floor", "k_range"] + lab + (self.cu_rules if self.cu else []) + ["process"]
        self.m = len(self.labels)
        self.bb = []                   # black-box limits (label, fn): none unless added (``add_bb``, round 8)

    def add_bb(self, label: str, fn):
        """A black-box limit: ``fn(Z)`` (N, d designs in their own units) -> (N,) violations, 0 where met and positive
        where broken. Its column comes after every other (``violations``) and ``check_exact`` reports ``label``."""
        self.bb = list(getattr(self, "bb", [])) + [(str(label), fn)]
        self.labels = list(self.labels) + [str(label)]
        self.m = len(self.labels)
        return self

    # ---------------------------------------------------------------------------------------- conversions
    def from_design(self, d: dict) -> np.ndarray:
        z = np.zeros(self.d)
        for i, e in enumerate(self.elements):
            z[i] = float(d.get(e, 0.0))
        for j, v in enumerate(self.proc):
            z[self.E + j] = float(d[v.name])
        return z

    def to_design(self, z) -> dict:
        z = np.asarray(z, float)
        out = {e: float(z[self.ix[e]]) for e in self.space.elements}          # the Space's own order
        for j, v in enumerate(self.proc):
            out[v.name] = float(z[self.E + j])
        return out

    def features(self, Z) -> np.ndarray:
        """The GP's inputs for designs Z (N, d): ``Space.encode``'s numbers, the same floats (the logarithmic
        settings through ``math.log`` as ``Var.to_unit`` takes them)."""
        Z = np.atleast_2d(np.asarray(Z, float))
        F = np.empty((len(Z), self.d))
        F[:, :self.E] = Z[:, self.perm] / self.hi[self.perm]
        for j, v in enumerate(self.proc):
            x = Z[:, self.E + j]
            if v.log:
                a, c = math.log(v.lo), math.log(v.hi) - math.log(v.lo)
                F[:, self.E + j] = [(math.log(t) - a) / c if t > 0 else -np.inf for t in x.tolist()]
            else:
                F[:, self.E + j] = (x - v.lo) / (v.hi - v.lo)
        return np.clip(F, 0.0, 1.0)

    @property
    def canon_cols(self) -> np.ndarray:
        """Columns of the GP's (Space-order) inputs in alphabetical order: ``F[:, canon_cols]`` is ``features_canon``."""
        inv = np.argsort(self.perm)
        return np.concatenate([inv, self.E + np.arange(self.P)])

    def features_canon(self, Z) -> np.ndarray:
        """``features`` with the element columns in alphabetical order (the same floats, permuted)."""
        return self.features(Z)[:, self.canon_cols]

    def to_unit(self, Z) -> np.ndarray:
        """Designs in [0, 1] (amount / bound; settings as encoded), alphabetical: the operators' working units."""
        Z = np.atleast_2d(np.asarray(Z, float))
        U = np.empty_like(Z)
        U[:, :self.E] = Z[:, :self.E] / self.hi
        P = Z[:, self.E:]
        U[:, self.E:] = (P - self.plo) / (self.phi - self.plo)
        g = self.plog
        if g.any():
            lo, hi = np.log(self.plo[g]), np.log(self.phi[g])
            U[:, self.E:][:, g] = (np.log(np.maximum(P[:, g], 1e-300)) - lo) / (hi - lo)
        return U

    def from_unit(self, U) -> np.ndarray:
        U = np.atleast_2d(np.asarray(U, float))
        Z = np.empty_like(U)
        Z[:, :self.E] = np.clip(U[:, :self.E], 0.0, 1.0) * self.hi
        Q = np.clip(U[:, self.E:], 0.0, 1.0)
        Z[:, self.E:] = self.plo + Q * (self.phi - self.plo)
        g = self.plog
        if g.any():
            lo, hi = np.log(self.plo[g]), np.log(self.phi[g])
            Z[:, self.E:][:, g] = np.exp(lo + Q[:, g] * (hi - lo))
        return Z

    def features_from_unit(self, X) -> np.ndarray:
        """Space-order GP inputs from alphabetical unit vectors (a permutation of the element columns)."""
        X = np.atleast_2d(np.asarray(X, float))
        F = np.empty_like(X)
        F[:, :self.E] = X[:, self.perm]
        F[:, self.E:] = X[:, self.E:]
        return F

    # ---------------------------------------------------------------------------------------- the limits
    def counts(self, Z):
        return (np.atleast_2d(Z)[:, :self.E] > 0).sum(1)

    def violations(self, Z, relax: bool = False) -> np.ndarray:
        """Each limit's violation (N, m), zero where met. ``relax``: only the bounds and the linear caps (the
        problem without the element limit, the floor and copper's rules)."""
        Z = np.atleast_2d(np.asarray(Z, float))
        W, Pz = Z[:, :self.E], Z[:, self.E:]
        G = np.zeros((len(Z), self.m))
        G[:, 0] = (_relu(-W) + _relu(W - self.hi)).sum(1)
        if not relax:
            low = (W > 0) & (W < self.floor)
            G[:, 1] = np.where(low, np.minimum(W, self.floor - W), 0.0).sum(1)
            k = (W > 0).sum(1)
            G[:, 2] = _relu(k - self.k_range[1]) + _relu(self.k_range[0] - k)
        nl = len(self.b)
        G[:, 3:3 + nl] = _relu(W @ self.A.T - self.b)
        j = 3 + nl
        if self.cu and not relax:
            c = lambda e: W[:, self.ix[e]]                                   # noqa: E731
            al = c("Al")
            G[:, j] = np.minimum(_relu(al - 3.0), c("Cr") + c("Nb"))
            G[:, j + 1] = np.minimum(_relu(al - self.si_al), c("Si"))
            G[:, j + 2] = np.where(c("Nb") > 0, 0.0, _relu(c("Si") - 0.1))
            G[:, j + 3] = np.minimum(_relu(al - 7.0), _relu(c("Fe") - c("Ni")))
            G[:, j + 4] = np.minimum(_relu(1.5 - al), _relu(c("Fe") - 2.3))
        bb = getattr(self, "bb", [])
        G[:, self.m - 1 - len(bb)] = (_relu(self.plo - Pz) + _relu(Pz - self.phi)).sum(1)   # the last column with none
        if bb and not relax and len(Z):
            for i, (_, fn) in enumerate(bb):
                G[:, self.m - len(bb) + i] = _relu(np.asarray(fn(Z), float).reshape(-1))
        return G

    def feasible(self, Z, relax: bool = False) -> np.ndarray:
        return ~np.any(self.violations(Z, relax) > 0, axis=1)

    def check_exact(self, z, relax: bool = False) -> list:
        """The limits a single design breaks, in exact arithmetic on its floats (empty: it meets every one)."""
        z = np.asarray(z, float)
        bad = []
        W = [Fraction(float(w)) for w in z[:self.E]]
        fl = Fraction(self.floor)
        for e, w, h in zip(self.elements, W, self.hi):
            if w < 0 or w > Fraction(float(h)):
                bad.append(f"{e} outside 0-{h:g}")
            if not relax and 0 < w < fl:
                bad.append(f"{e} below the {self.floor:g} wt% floor")
        k = sum(1 for w in W if w > 0)
        if not relax and not (self.k_range[0] <= k <= self.k_range[1]):
            bad.append(f"{k} elements, outside {self.k_range[0]}-{self.k_range[1]}")
        for row, cap, lab in zip(self.A, self.b, self.cap_labels):
            # each member at its coefficient (1 for the caps of a Space: the same sums; round 7's MBS cap is weighted)
            s = sum((w if a == 1 else Fraction(float(a)) * w for w, a in zip(W, row) if a), Fraction(0))
            if s > Fraction(float(cap)):
                bad.append(lab)
        if self.cu and not relax:
            g = {e: W[self.ix[e]] for e in self.elements}
            R = self.cu_rules
            if not (g["Al"] <= 3 or (g["Cr"] == 0 and g["Nb"] == 0)):
                bad.append(R[0])
            if not (g["Al"] <= Fraction(self.si_al) or g["Si"] == 0):
                bad.append(R[1])
            if not (g["Si"] <= Fraction(0.1) or g["Nb"] > 0):
                bad.append(R[2])
            if not (g["Al"] <= 7 or g["Ni"] >= g["Fe"]):
                bad.append(R[3])
            if not (g["Al"] >= Fraction(1.5) or g["Fe"] <= Fraction(2.3)):
                bad.append(R[4])
        for j, v in enumerate(self.proc):
            x = float(z[self.E + j])
            if not (v.lo <= x <= v.hi):
                bad.append(f"{v.name} outside {v.lo:g}-{v.hi:g}")
        if not relax:
            for lab, fn in getattr(self, "bb", []):           # black-box limits: the same function on the same floats
                if float(np.asarray(fn(z[None]), float).reshape(-1)[0]) > 0:
                    bad.append(lab)
        return bad

    def make_exact(self, z, relax: bool = False, extra=()):
        """A design that passes ``check_exact``, from one within rounding of it (an optimizer's output): values
        clipped to their bounds, an active amount below the floor raised to it, and a linear inequality exceeded by
        rounding (a cap, or one of ``extra``: ``(coef over the elements, rhs)``, copper's rule sides from
        ``polytope``) met by moving its largest member by the excess and two ulps. None if that is not enough: such a
        design is not a rounding error away from feasible."""
        z = np.array(z, float)
        W = z[:self.E]
        W[:] = np.clip(W, 0.0, self.hi)
        lo = 0.0 if relax else self.floor
        if not relax:
            W[(W > 0) & (W < self.floor)] = self.floor
        z[self.E:] = np.clip(z[self.E:], self.plo, self.phi)
        cons = [(row, float(cap)) for row, cap in zip(self.A, self.b)] + [(np.asarray(c, float), float(r))
                                                                         for c, r in extra]
        for _ in range(8):
            fixed = True
            for row, cap in cons:
                idx = np.where(row != 0)[0]
                ex = sum((Fraction(float(row[i])) * Fraction(float(W[i])) for i in idx), Fraction(0)) - Fraction(cap)
                if ex <= 0:
                    continue
                fixed = False
                if float(ex) > 1e-6 * max(1.0, abs(cap)):
                    return None
                down = [i for i in idx if row[i] > 0 and W[i] > 0]
                up = [i for i in idx if row[i] < 0 and W[i] > 0]
                if down:
                    i = max(down, key=lambda j: W[j])
                    new = float(Fraction(float(W[i])) - ex / Fraction(float(row[i])))
                    new = np.nextafter(np.nextafter(new, -np.inf), -np.inf)
                    if new < lo:
                        return None
                elif up:
                    i = max(up, key=lambda j: W[j])
                    new = float(Fraction(float(W[i])) + ex / Fraction(float(-row[i])))
                    new = np.nextafter(np.nextafter(new, np.inf), np.inf)
                    if new > self.hi[i]:
                        return None
                else:
                    return None
                W[i] = new
            if fixed:
                break
        return z if not self.check_exact(z, relax) else None

    def comp_u(self, Z) -> np.ndarray:
        """Composition features in this domain's order: each amount over its bound (the planners' ``_feat_comp``,
        whose distances between designs are the same in any element order)."""
        return np.atleast_2d(np.asarray(Z, float))[:, :self.E] / self.hi

    def comp_u_from_features(self, X) -> np.ndarray:
        """The same from ``Space.encode`` rows (the Space's element order)."""
        X = np.atleast_2d(np.asarray(X, float))
        U = np.empty((len(X), self.E))
        U[:, self.perm] = X[:, :self.E]
        return U

    def taboo_g(self, Z, taboo) -> np.ndarray:
        """(N, len(taboo)) violations of ``taboo``, a list of (U, r): a design's composition features must be at
        least r from every row of U (a design already made or in flight, an earlier pick). Positive: too close."""
        C = self.comp_u(Z)
        out = np.zeros((len(C), len(taboo)))
        for j, (U, r) in enumerate(taboo):
            U = np.atleast_2d(np.asarray(U, float))
            if not len(U):
                continue
            d2 = np.full(len(C), np.inf)
            for c0 in range(0, len(C), 1024):                    # blocks of at most 1024 x 512 differences
                for i0 in range(0, len(U), 512):
                    D = C[c0:c0 + 1024, None, :] - U[None, i0:i0 + 512, :]
                    d2[c0:c0 + 1024] = np.minimum(d2[c0:c0 + 1024], np.einsum("ijk,ijk->ij", D, D).min(axis=1))
            out[:, j] = r - np.sqrt(d2)
        return out

    def move_out(self, Z, taboo, rng, tries: int = 48):
        """Seeds moved just outside ``taboo`` (``taboo_g``): a design inside a ball is moved by random steps over its
        present elements, growing from 1.05 to 2 radii in composition features, until it meets every limit exactly and
        the rule; one that can't be moved is dropped. Designs already outside are returned as they are. The GA's
        feasibility ranking would discard a seed inside a ball within a generation or two, and with it the region
        around the best results so far, where the best designs that keep the rule often lie."""
        Z = np.atleast_2d(np.asarray(Z, float))
        if not len(Z) or not taboo:
            return Z
        r = max(float(rr) for _, rr in taboo)
        out = []
        for z in Z:
            if not np.any(self.taboo_g(z[None], taboo) > 0):
                out.append(z)
                continue
            on = z[:self.E] > 0
            for t in range(tries):
                d = rng.normal(size=self.E) * on
                nd = np.linalg.norm(d)
                if nd == 0:
                    break
                step = r * (1.05 + 0.95 * t / max(tries - 1, 1))
                zz = z.copy()
                zz[:self.E] = np.where(on, np.maximum(z[:self.E] + step * d / nd * self.hi, 0.0), 0.0)
                zz = self.make_exact(zz)
                if zz is not None and not self.check_exact(zz) and not np.any(self.taboo_g(zz[None], taboo) > 0):
                    out.append(zz)
                    break
        return np.array(out) if out else np.zeros((0, self.d))

    def to_grid(self, z):
        """The design with its amounts on the lab's grid, 0.001 wt% (``Campaign.design_id`` keeps a composition to three
        decimals, and the lab makes the rounded alloy), still meeting every limit exactly. Each amount is rounded to the
        nearest thousandth as the lab rounds it (Python's ``round``, so the lab's rounding leaves it alone). Rounding
        is monotone, so a bound, the floor and every one-element or two-element rule that held still holds. Only a sum
        can grow, by up to half a thousandth per element. A cap that rounding exceeded (by its exact excess, binary
        rounding included) is met by lowering its largest member a thousandth at a time, skipping a member whose
        lowering would break another limit. Process settings are left as they are (the lab keeps them as given). None if
        that fails."""
        z = np.array(z, float)
        W = z[:self.E]
        W[:] = [round(float(w), 3) for w in W]
        for _ in range(32):
            worst = None
            for row, cap in zip(self.A, self.b):
                idx = np.where(row != 0)[0]
                ex = sum((Fraction(float(row[i])) * Fraction(float(W[i])) for i in idx), Fraction(0)) - \
                    Fraction(float(cap))
                if ex > 0:
                    worst = (idx, ex)
                    row_of = row
                    break
            if worst is None:
                break
            idx, ex = worst
            for i in sorted(idx, key=lambda j: -W[j]):
                if W[i] <= 0 or row_of[i] <= 0:
                    continue
                # thousandths to lower member i by: the excess over its coefficient (1 for a Space's caps)
                steps = max(1, math.ceil(float(ex / Fraction(float(row_of[i]))) * 1000 - 1e-9))
                old = W[i]
                W[i] = (int(round(old * 1000)) - steps) / 1000
                bad = [b for b in self.check_exact(z) if b not in self.cap_labels]
                if not bad:
                    break
                W[i] = old
            else:
                return None
        return z if not self.check_exact(z) else None

    # ---------------------------------------------------------------------------------------- uniform samples
    def sample_uniform(self, n: int, rng, relax: bool = False, mask=None, tries: int = 400) -> np.ndarray:
        """n designs uniform on the feasible region: k uniform in ``k_range``, which elements uniform, then the
        amounts uniform on the polytope the caps and rules leave for those elements (rejection from the box,
        redrawn with the same elements until one is accepted; a set of elements that fails ``tries`` times is
        replaced), the settings uniform in their encoded range. ``mask`` (E,) fixes which elements are present.
        ``relax``: every element on, amounts uniform in [0, bound], only the linear caps."""
        out = []
        need = n
        while need > 0:
            m = max(need, 8)
            if relax:
                M = np.ones((m, self.E), bool)
            elif mask is not None:
                M = np.broadcast_to(np.asarray(mask, bool), (m, self.E)).copy()
            else:
                k = rng.integers(self.k_range[0], min(self.k_range[1], self.E) + 1, size=m)
                rank = np.argsort(rng.random((m, self.E)), axis=1).argsort(axis=1)
                M = rank < k[:, None]
            lo = np.where(M, 0.0 if relax else self.floor, 0.0)
            Z = np.zeros((m, self.d))
            todo = np.arange(m)
            for _ in range(tries):
                r = rng.random((len(todo), self.E))
                Z[todo, :self.E] = np.where(M[todo], lo[todo] + r * (self.hi - lo[todo]), 0.0)
                Z[todo, self.E:] = self.from_unit(np.hstack([np.zeros((len(todo), self.E)),
                                                             rng.random((len(todo), self.P))]))[:, self.E:]
                ok = self.feasible(Z[todo], relax)
                todo = todo[~ok]
                if not len(todo):
                    break
            keep = np.setdiff1d(np.arange(m), todo)
            out.append(Z[keep])
            need -= len(keep)
        Z = np.vstack(out)[:n]
        return Z

    # ---------------------------------------------------------------------------------------- polish polytope
    def polytope(self, z):
        """The convex piece of the feasible region that holds design z, with its elements fixed: (lower, upper)
        bounds in unit coordinates (alphabetical), the fixed (absent) columns, linear inequalities ``coef . u <= rhs``
        in unit coordinates, and for copper the side of each rule's disjunction z is on (which replaces the rule)."""
        W = np.asarray(z, float)[:self.E]
        on = W > 0
        lo = np.zeros(self.d)
        hi = np.ones(self.d)
        lo[:self.E] = np.where(on, self.floor / self.hi, 0.0)
        hi[:self.E] = np.where(on, 1.0, 0.0)
        fixed = [i for i in range(self.E) if not on[i]]
        ineq, sides = [], ()
        self._nat = []
        for row, cap in zip(self.A, self.b):
            ineq.append((np.concatenate([row * self.hi, np.zeros(self.P)]), float(cap)))
        if self.cu:
            ix, h = self.ix, self.hi

            def lin(coefs, rhs):
                c = np.zeros(self.d)
                cn = np.zeros(self.E)
                for e, a in coefs.items():
                    c[ix[e]] = a * h[ix[e]]
                    cn[ix[e]] = a
                ineq.append((c, float(rhs)))
                self._nat.append((cn, float(rhs)))
            g = {e: W[ix[e]] for e in self.elements}
            s1 = bool(g["Cr"] > 0 or g["Nb"] > 0)
            if s1:
                lin({"Al": 1.0}, 3.0)
            s1b = bool(g["Si"] > 0)
            if s1b:
                lin({"Al": 1.0}, self.si_al)
            s2 = bool(g["Si"] > 0 and not g["Nb"] > 0)
            if s2:
                lin({"Si": 1.0}, 0.1)
            s3 = bool(g["Ni"] >= g["Fe"])
            if s3:
                lin({"Fe": 1.0, "Ni": -1.0}, 0.0)
            else:
                lin({"Al": 1.0}, 7.0)
            s4 = bool(g["Fe"] <= 2.3)
            if s4:
                lin({"Fe": 1.0}, 2.3)
            else:
                lin({"Al": -1.0}, -1.5)
            sides = (s1, s1b, s2, s3, s4)
        self.last_sides_nat = list(self._nat)
        if not self.cu:
            self.last_sides_nat = []
        return lo, hi, fixed, ineq, sides


def cu_liquidus_open(dom: Domain, Z) -> np.ndarray:
    """Copper's calculated liquidus (degC) of designs Z (N, d, own units) as the lab will make them: each amount on the
    lab's 0.001 wt% grid (``Campaign.design_id`` rounds so), through the open CALPHAD node the funnel's screen reads
    (``sim_open``: ``thermo.CuThermo('open')``, the mc_ni emulator, a function of the composition alone and the same in
    every seed; not the truth, which corrects it to the handbook). One call for all rows."""
    from twin import thermo
    Z = np.atleast_2d(np.asarray(Z, float))
    f, _ = thermo._cu_model()
    W = np.zeros((len(Z), len(thermo.CU_ORDER)))
    for j, e in enumerate(thermo.CU_ORDER):
        if e in dom.ix:
            W[:, j] = [round(float(w), 3) for w in Z[:, dom.ix[e]]]
    return np.asarray(f(W / thermo.CU_SCALE), float)[:, thermo.CU_KEYS.index("liquidus_C")]


def add_cu_liquidus_cap(dom: Domain, cap: float = CU_LIQUIDUS_MAX):
    """Copper's calculated-liquidus cap as a black-box limit of the search (``Domain.add_bb``): violation =
    liquidus - (cap - ``CU_LIQUIDUS_ULP``), positive above it."""
    if dom.key != "onr_cu":
        raise ValueError("the liquidus cap is copper's")
    lim = float(cap) - CU_LIQUIDUS_ULP
    return dom.add_bb(f"liquidus <= {cap:g} degC (open CALPHAD)", lambda Z: cu_liquidus_open(dom, Z) - lim)


# ================================================================================================== cost per design
class CostModel:
    """What finding out about a new design costs (``Base2.cost_new``: its powder at today's prices plus the chain
    after it) as ``c0 + s . w``. The powder's feedstock is linear in the amounts (``supply.charge_bill``: each
    element's item at its fraction, the base metal's item the rest), and with every catalogue item's fraction at 1
    except Li's master (0.05; Li <= 2 wt%), the base metal's share never reaches zero inside the caps, so the line is
    exact on the whole domain; ``from_view`` checks it against ``cost_new`` at random designs."""

    def __init__(self, c0: float, s: np.ndarray, err: float = 0.0):
        self.c0, self.s, self.err = float(c0), np.asarray(s, float), float(err)

    @classmethod
    def from_view(cls, pol, v, dom: Domain, rng=None, n_check: int = 8):
        base = {e: 0.0 for e in dom.space.elements}
        base.update(pol.proc0)
        c0 = float(pol.cost_new(v, base))
        s = np.zeros(dom.E)
        for i, e in enumerate(dom.elements):
            d = dict(base)
            d[e] = 1.0
            s[i] = float(pol.cost_new(v, d)) - c0
        cm = cls(c0, s)
        if n_check and rng is not None:
            Z = dom.sample_uniform(n_check, rng)
            ex = np.array([pol.cost_new(v, dom.to_design(z)) for z in Z])
            cm.err = float(np.max(np.abs(cm(Z) - ex) / ex))
        return cm

    def __call__(self, Z):
        Z = np.atleast_2d(np.asarray(Z, float))
        return self.c0 + Z[:, :len(self.s)] @ self.s

    def torch(self, W):
        import torch
        return self.c0 + W @ torch.as_tensor(self.s, dtype=W.dtype)

    def state(self):
        return dict(c0=self.c0, s=self.s.tolist(), err=self.err)


# ================================================================================================== the posterior
class Post:
    """A fitted GP's posterior in numpy and torch, for the acquisition and its gradient: ``TinyGP``'s RBF (BoTorch's
    default GP) or ``TinySAAS``'s mixture of Matern-5/2 draws (SAASBO), from the same fitted numbers, with the
    kriging believer's rows added by ``with_rows``. Squared distances come from direct differences, as BoTorch
    computes them, never from |a|^2 + |b|^2 - 2 a.b, which loses everything to rounding on a column with a very short
    lengthscale (issue 557's crash, PR 590); and a factorization that fails is retried with jitter scaled to the
    kernel, GPyTorch's ``psd_safe_cholesky`` way (1e-8, 1e-7, 1e-6 of the mean diagonal), each retry recorded."""

    def __init__(self, X, Yt, ls, os_, noise, c, m_ot, s_ot, ymean, ystd, kernel):
        self.X = np.asarray(X, float)
        self.Yt = np.asarray(Yt, float).reshape(-1)
        self.ls = np.atleast_2d(np.asarray(ls, float))           # (S, d)
        S = self.ls.shape[0]
        self.os = np.broadcast_to(np.asarray(os_, float).reshape(-1), (S,)).copy()
        self.noise = np.broadcast_to(np.asarray(noise, float).reshape(-1), (S,)).copy()
        self.c = np.broadcast_to(np.asarray(c, float).reshape(-1), (S,)).copy()
        self.m_ot, self.s_ot, self.ymean, self.ystd = float(m_ot), float(s_ot), float(ymean), float(ystd)
        self.kernel = kernel
        self.retries = []
        self._factor()

    @classmethod
    def from_tiny(cls, g):
        """From a ``TinyGP`` or ``TinySAAS`` (after its ``with_rows``, if any)."""
        if g.__class__.__name__ == "TinySAAS":
            return cls(g.X, g.Yt, g.ls, g.os, g.noise, g.c, g.m_ot, g.s_ot, g.ymean, g.ystd, "matern52")
        return cls(g.X, g.Yt, g.ls.reshape(1, -1), 1.0, g.noise, g.c, g.m_ot, g.s_ot, g.ymean, g.ystd, "rbf")

    @classmethod
    def from_node(cls, node):
        """From a fitted ``gp.Node`` or ``SaasNode``, without numpy's ``TinyGP``/``TinySAAS`` (and so without their
        ``np.linalg.cholesky`` that issue 557 found failing)."""
        m = node.model
        X = m.train_inputs[0].detach().numpy().astype(float)
        if X.ndim == 3:
            X = X[0]
        Yt = m.train_targets.detach().numpy().astype(float)
        Yt = Yt[0] if Yt.ndim == 2 else Yt
        ot = getattr(m, "outcome_transform", None)
        m_ot = float(ot.means.detach().numpy().reshape(-1)[0]) if ot is not None else 0.0
        s_ot = float(ot.stdvs.detach().numpy().reshape(-1)[0]) if ot is not None else 1.0
        if getattr(node, "kind", "gp") == "saas_nuts":
            ck = m.covar_module
            base = getattr(ck, "base_kernel", ck)
            ls = base.lengthscale.detach().numpy().reshape(-1, X.shape[1]).astype(float)
            S = ls.shape[0]
            os_ = ck.outputscale.detach().numpy().reshape(-1) if hasattr(ck, "outputscale") else np.ones(S)
            noise = m.likelihood.noise.detach().numpy().reshape(S, -1)[:, 0]
            c = m.mean_module.constant.detach().numpy().reshape(-1) * np.ones(S)
            return cls(X, Yt, ls, os_, noise, c, m_ot, s_ot, node.ymean, node.ystd, "matern52")
        ls = m.covar_module.lengthscale.detach().numpy().reshape(1, -1).astype(float)
        noise = float(m.likelihood.noise.detach().numpy().reshape(-1)[0])
        c = float(m.mean_module.constant.detach().numpy().reshape(-1)[0])
        return cls(X, Yt, ls, 1.0, noise, c, m_ot, s_ot, node.ymean, node.ystd, "rbf")

    def state(self) -> dict:
        return dict(X=self.X.tolist(), Yt=self.Yt.tolist(), ls=self.ls.tolist(), os=self.os.tolist(),
                    noise=self.noise.tolist(), c=self.c.tolist(), m_ot=self.m_ot, s_ot=self.s_ot, ymean=self.ymean,
                    ystd=self.ystd, kernel=self.kernel)

    @classmethod
    def from_state(cls, st):
        return cls(st["X"], st["Yt"], st["ls"], st["os"], st["noise"], st["c"], st["m_ot"], st["s_ot"], st["ymean"],
                   st["ystd"], st["kernel"])

    # ---------------------------------------------------------------------------------------------- algebra
    @staticmethod
    def _sqdist(A, B):
        out = np.empty((len(A), len(B)))
        step = max(1, (1 << 21) // max(1, B.size))
        for i in range(0, len(A), step):
            D = A[i:i + step, None, :] - B[None, :, :]
            out[i:i + step] = (D * D).sum(-1)
        return out

    def _kern(self, d2, s):
        if self.kernel == "rbf":
            return self.os[s] * np.exp(-0.5 * d2)
        r = np.sqrt(d2)
        s5 = math.sqrt(5.0) * r
        return self.os[s] * (1.0 + s5 + 5.0 / 3.0 * r * r) * np.exp(-s5)

    def _factor(self):
        n = len(self.X)
        self.L, self.alpha, self.Kinv = [], [], []
        for s in range(len(self.os)):
            K = self._kern(self._sqdist(self.X / self.ls[s], self.X / self.ls[s]), s) + (self.noise[s] + 1e-8) * np.eye(n)
            try:
                L = np.linalg.cholesky(K)
            except np.linalg.LinAlgError:
                L = None
                sc = float(np.mean(np.diag(K)))
                for i in range(3):
                    rel = 1e-8 * 10.0 ** i
                    try:
                        L = np.linalg.cholesky(K + sc * rel * np.eye(n))
                        self.retries.append(dict(n=n, draw=s, jitter_rel=rel))
                        break
                    except np.linalg.LinAlgError:
                        continue
                if L is None:
                    raise np.linalg.LinAlgError(f"GP posterior ({self.kernel}, draw {s}, {n} rows): not positive "
                                                "definite even with 1e-6 of its mean diagonal added")
            self.L.append(L)
            self.alpha.append(np.linalg.solve(L.T, np.linalg.solve(L, self.Yt - self.c[s])))
            from scipy.linalg import solve_triangular
            self.Kinv.append(solve_triangular(L, np.eye(n), lower=True))       # L^-1: V = L^-1 k* by one product
        self._torch = None

    def permuted(self, cols):
        """The same posterior with its input columns in the order ``cols`` (refactored, so that every sum over the
        columns runs in that order)."""
        cols = np.asarray(cols)
        return Post(self.X[:, cols], self.Yt, self.ls[:, cols], self.os, self.noise, self.c, self.m_ot, self.s_ot,
                    self.ymean, self.ystd, self.kernel)

    def with_rows(self, Xn, yn):
        Xn = np.asarray(Xn, float).reshape(-1, self.X.shape[1])
        if not len(Xn):
            return self
        yt = ((np.asarray(yn, float).reshape(-1) - self.ymean) / self.ystd - self.m_ot) / self.s_ot
        return Post(np.vstack([self.X, Xn]), np.concatenate([self.Yt, yt]), self.ls, self.os, self.noise, self.c,
                    self.m_ot, self.s_ot, self.ymean, self.ystd, self.kernel)

    def _draws_t(self, U):
        """Each draw's posterior mean and variance (S, N), in the GP's transformed units."""
        U = np.atleast_2d(np.asarray(U, float))
        mus, vs = [], []
        for s in range(len(self.os)):
            Ks = self._kern(self._sqdist(U / self.ls[s], self.X / self.ls[s]), s)
            mus.append(self.c[s] + Ks @ self.alpha[s])
            V = Ks @ self.Kinv[s].T
            vs.append(np.maximum(self.os[s] - (V * V).sum(1), 0.0))
        return np.array(mus), np.array(vs)

    def _post_t(self, U):
        mu, var = self._draws_t(U)
        m = mu.mean(0)
        return m, (var + mu ** 2).mean(0) - m ** 2

    def predict_draws(self, U):
        """Each draw's posterior mean and standard deviation (S, N), in the utility's units."""
        mu, var = self._draws_t(U)
        sc = self.s_ot * self.ystd
        return (mu * self.s_ot + self.m_ot) * self.ystd + self.ymean, np.sqrt(np.maximum(var, 1e-12)) * sc

    def predict(self, U):
        """Posterior mean and standard deviation in the utility's units at GP inputs U (N, d)."""
        mu, var = self._post_t(U)
        sc = self.s_ot * self.ystd
        return (mu * self.s_ot + self.m_ot) * self.ystd + self.ymean, np.sqrt(np.maximum(var, 1e-12)) * sc

    # ---------------------------------------------------------------------------------------------- torch
    def _t(self):
        if self._torch is None:
            import torch
            dt = torch.double
            self._torch = dict(X=torch.as_tensor(self.X, dtype=dt), ls=torch.as_tensor(self.ls, dtype=dt),
                               L=[torch.as_tensor(L, dtype=dt) for L in self.L],
                               alpha=[torch.as_tensor(a, dtype=dt) for a in self.alpha])
        return self._torch

    def predict_torch(self, U, draws: bool = False):
        """The same posterior in torch, differentiable in U (N, d); ``draws``: each draw's (S, N)."""
        import torch
        T = self._t()
        mus, vs = [], []
        for s in range(len(self.os)):
            A = U / T["ls"][s]
            B = T["X"] / T["ls"][s]
            d2 = ((A[:, None, :] - B[None, :, :]) ** 2).sum(-1)
            if self.kernel == "rbf":
                Ks = self.os[s] * torch.exp(-0.5 * d2)
            else:
                r = torch.sqrt(d2.clamp_min(1e-30))
                s5 = math.sqrt(5.0) * r
                Ks = self.os[s] * (1.0 + s5 + 5.0 / 3.0 * r * r) * torch.exp(-s5)
            mus.append(self.c[s] + Ks @ T["alpha"][s])
            V = torch.linalg.solve_triangular(T["L"][s], Ks.T, upper=False)
            vs.append((self.os[s] - (V * V).sum(0)).clamp_min(0.0))
        mu, var = torch.stack(mus), torch.stack(vs)
        sc = self.s_ot * self.ystd
        if draws:
            return (mu * self.s_ot + self.m_ot) * self.ystd + self.ymean, torch.sqrt(var.clamp_min(1e-12)) * sc
        m = mu.mean(0)
        v = (var + mu ** 2).mean(0) - m ** 2
        return (m * self.s_ot + self.m_ot) * self.ystd + self.ymean, torch.sqrt(v.clamp_min(1e-12)) * sc


# ================================================================================================== acquisitions
def log_ei(mu, sd, best):
    """log expected improvement over ``best`` for Gaussian marginals (BoTorch's ``_log_ei_helper``: accurate where
    the improvement is far in the tail, where plain EI underflows; round 6's GP-BO clamps EI at 1e-12)."""
    import torch
    from botorch.acquisition.analytic import _log_ei_helper
    t = torch.is_tensor(mu)
    mu_t = mu if t else torch.as_tensor(np.asarray(mu, float), dtype=torch.double)
    sd_t = sd if t else torch.as_tensor(np.asarray(sd, float), dtype=torch.double)
    out = _log_ei_helper((mu_t - best) / sd_t) + torch.log(sd_t)
    return out if t else out.numpy()


class LogEIPerCost:
    """GP-BO's acquisition (``GPBO3``: expected improvement per dollar of finding out) in log form,
    log EI(z) - log cost(z), on a ``Post`` (kriging believer included) and a ``CostModel``. The posterior is taken
    into alphabetical columns (``Post.permuted``), so a design's value is the same float whatever order the ``Space``
    lists its elements in."""

    kind = "log_ei_per_usd"
    AVERAGE = True        # several draws (SAASBO's NUTS samples): EI averaged over the draws, as BoTorch's fully
    #                       Bayesian models average an acquisition over their MCMC samples (not EI of the moment-matched
    #                       mixture); one draw (GP-BO): plain EI

    def __init__(self, post: Post, best: float, cost: CostModel, dom: Domain):
        self.post0 = post
        self.post = post.permuted(dom.canon_cols)
        self.best, self.cost, self.dom = float(best), cost, dom
        self.n_eval = 0
        self.S = len(self.post.os)

    def _log_ei(self, F):
        if self.S > 1 and self.AVERAGE:
            from scipy.special import logsumexp
            mu, sd = self.post.predict_draws(F)
            return logsumexp(log_ei(mu, sd, self.best), axis=0) - math.log(self.S)
        mu, sd = self.post.predict(F)
        return log_ei(mu, sd, self.best)

    def __call__(self, Z, chunk: int = 2048) -> np.ndarray:
        """Exact values for designs Z (N, d) in their own units (the design as it would be made)."""
        Z = np.atleast_2d(np.asarray(Z, float))
        out = np.empty(len(Z))
        for i in range(0, len(Z), chunk):
            F = self.dom.features_canon(Z[i:i + chunk])
            out[i:i + chunk] = self._log_ei(F) - np.log(self.cost(Z[i:i + chunk]))
        self.n_eval += len(Z)
        return out

    def parts(self, Z) -> dict:
        Z = np.atleast_2d(np.asarray(Z, float))
        F = self.dom.features_canon(Z)
        mu, sd = self.post.predict(F)
        return dict(mu=mu, sd=sd, log_ei=self._log_ei(F), cost=self.cost(Z))

    def torch_unit(self, X):
        """Values at alphabetical unit vectors X (N, d), differentiable (the polish works in these coordinates; they
        are the GP's inputs in alphabetical order)."""
        import torch
        hi = torch.as_tensor(self.dom.hi, dtype=X.dtype)
        self.n_eval += len(X)
        if self.S > 1 and self.AVERAGE:
            mu, sd = self.post.predict_torch(X, draws=True)
            le = torch.logsumexp(log_ei(mu, sd, self.best), dim=0) - math.log(self.S)
        else:
            mu, sd = self.post.predict_torch(X)
            le = log_ei(mu, sd, self.best)
        return le - torch.log(self.cost.torch(X[:, :self.dom.E] * hi))


# ================================================================================================== the GA (pymoo)
def _pymoo():
    from pymoo.config import Config
    Config.warnings["not_compiled"] = False


class GAConfig:
    def __init__(self, pop=96, gens=60, n_seed=12, p_struct=0.35, sigma=(0.02, 0.08, 0.25), p_cross=0.9,
                 polish_top=6, polish_rand=3, polish_iter=150, keep_log=True):
        self.pop, self.gens, self.n_seed, self.p_struct, self.sigma = pop, gens, n_seed, p_struct, tuple(sigma)
        self.p_cross, self.polish_top, self.polish_rand, self.polish_iter = p_cross, polish_top, polish_rand, polish_iter
        self.keep_log = keep_log

    def state(self):
        return dict(vars(self))


def _ops(dom: Domain, cfg: GAConfig):
    """pymoo operators on designs in their own units (see the module docstring)."""
    _pymoo()
    from pymoo.core.crossover import Crossover
    from pymoo.core.mutation import Mutation
    from pymoo.core.repair import Repair
    from pymoo.core.sampling import Sampling

    kmin, kmax = dom.k_range
    lo_u = dom.floor / dom.hi

    def repair(Z):
        Z = np.array(Z, float)
        W = Z[:, :dom.E]
        W[:] = np.clip(W, 0.0, dom.hi)
        low = (W > 0) & (W < dom.floor)
        W[low] = np.where(W[low] >= dom.floor / 2, dom.floor, 0.0)
        U = W / dom.hi
        k = (W > 0).sum(1)
        for r in np.where(k > kmax)[0]:                       # the largest k_max (unit amounts): the nearest point
            on = np.where(W[r] > 0)[0]
            drop = on[np.argsort(U[r, on], kind="stable")[:len(on) - kmax]]
            W[r, drop] = 0.0
        Z[:, dom.E:] = np.clip(Z[:, dom.E:], dom.plo, dom.phi)
        return Z

    class _Repair(Repair):
        def _do(self, problem, X, **kw):
            return repair(X)

    class _Sampling(Sampling):
        def __init__(self, seeds, seed_rng):
            super().__init__()
            self.seeds, self.seed_rng = seeds, seed_rng

        def _do(self, problem, n_samples, random_state=None, **kw):
            S = self.seeds[:min(len(self.seeds), cfg.n_seed)]
            U = dom.sample_uniform(n_samples - len(S), random_state)
            return repair(np.vstack([S, U]) if len(S) else U)

    class _Crossover(Crossover):
        def __init__(self):
            super().__init__(2, 2, prob=cfg.p_cross)

        def _do(self, problem, X, random_state=None, **kw):
            rng, E = random_state, dom.E
            A, B = dom.to_unit(X[0]), dom.to_unit(X[1])
            n = len(A)
            take = rng.random((n, dom.d)) < 0.5                  # element by element (and setting by setting)
            C1, C2 = np.where(take, A, B), np.where(take, B, A)
            both = (A[:, :E] > 0) & (B[:, :E] > 0) & (rng.random((n, E)) < 0.5)
            g = rng.uniform(-0.25, 1.25, (n, E))                 # BLX-0.25 on amounts both parents have
            C1[:, :E] = np.where(both, A[:, :E] + g * (B[:, :E] - A[:, :E]), C1[:, :E])
            C2[:, :E] = np.where(both, B[:, :E] + g * (A[:, :E] - B[:, :E]), C2[:, :E])
            gp = rng.uniform(-0.25, 1.25, (n, dom.P))
            C1[:, E:] = A[:, E:] + gp * (B[:, E:] - A[:, E:])
            C2[:, E:] = B[:, E:] + gp * (A[:, E:] - B[:, E:])
            on_ab = (A[:, :E] > 0) | (B[:, :E] > 0)
            for C in (C1, C2):                                    # a blended amount stays on: at least the floor
                C[:, :E] = np.where((C[:, :E] > 0) & on_ab, np.maximum(C[:, :E], lo_u), np.maximum(C[:, :E], 0.0))
            return np.stack([dom.from_unit(C1), dom.from_unit(C2)])

    class _Mutation(Mutation):
        def __init__(self):
            super().__init__(prob=1.0)

        def _do(self, problem, X, random_state=None, **kw):
            rng, E, P = random_state, dom.E, dom.P
            U = dom.to_unit(X)
            n = len(U)
            sig = np.asarray(cfg.sigma, float)
            on = U[:, :E] > 0
            k = on.sum(1)
            # a structural move (add, drop or swap an element) with probability p_struct, uniform among those allowed
            sc = rng.random((n, 3))
            sc[~((k < kmax) & (k < E)), 0] = -1.0
            sc[~(k > kmin), 1] = -1.0
            sc[~((k > 0) & (k < E)), 2] = -1.0
            mv = np.argmax(sc, 1)
            go = (rng.random(n) < cfg.p_struct) & (sc.max(1) >= 0)
            e_on = np.argmax(np.where(on, rng.random((n, E)), -1.0), 1)      # a random element present
            e_off = np.argmax(np.where(~on, rng.random((n, E)), -1.0), 1)    # a random element absent
            r = np.arange(n)
            add, drop, swap = go & (mv == 0), go & (mv == 1), go & (mv == 2)
            U[r[add], e_off[add]] = rng.uniform(lo_u[e_off[add]], 1.0)
            U[r[drop], e_on[drop]] = 0.0
            U[r[swap], e_off[swap]] = np.clip(U[r[swap], e_on[swap]], lo_u[e_off[swap]], 1.0)
            U[r[swap], e_on[swap]] = 0.0
            # amounts: each element present moves with probability 1/k (at least one), by a step of a random scale
            on = U[:, :E] > 0
            k = on.sum(1)
            pick = on & (rng.random((n, E)) < 1.0 / np.maximum(k, 1)[:, None])
            none = (pick.sum(1) == 0) & (k > 0)
            e2 = np.argmax(np.where(on, rng.random((n, E)), -1.0), 1)
            pick[r[none], e2[none]] = True
            step = rng.normal(0.0, 1.0, (n, E)) * sig[rng.integers(len(sig), size=(n, E))]
            U[:, :E] = np.where(pick, np.clip(U[:, :E] + step, lo_u, 1.0), U[:, :E])
            # settings: each moves with probability 1/P
            pk = rng.random((n, P)) < 1.0 / P
            step = rng.normal(0.0, 1.0, (n, P)) * sig[rng.integers(len(sig), size=(n, P))]
            U[:, E:] = np.where(pk, np.clip(U[:, E:] + step, 0.0, 1.0), U[:, E:])
            return dom.from_unit(U)

    return _Sampling, _Crossover, _Mutation, _Repair, repair


def run_ga(acq, dom: Domain, seeds, seed: int, cfg: GAConfig, relax: bool = False, taboo=None):
    """The GA on ``acq`` (exact values of designs in their own units; maximized). Returns the final population
    (designs, values, violations) and the log of every generation. ``taboo`` (``Domain.taboo_g``) adds constraints:
    keep away from designs made, in flight or already picked; seeds inside them are first moved out (``move_out``)."""
    taboo = list(taboo or [])
    _pymoo()
    from pymoo.algorithms.soo.nonconvex.ga import GA
    from pymoo.core.callback import Callback
    from pymoo.core.problem import Problem
    from pymoo.optimize import minimize

    Smp, Cx, Mut, Rep, _ = _ops(dom, cfg)

    class _P(Problem):
        def __init__(self):
            xl = np.concatenate([np.zeros(dom.E), dom.plo])
            xu = np.concatenate([dom.hi, dom.phi])
            super().__init__(n_var=dom.d, n_obj=1, n_ieq_constr=dom.m + len(taboo), xl=xl, xu=xu)

        def _evaluate(self, X, out, *a, **kw):
            G = dom.violations(X, relax)
            if taboo:
                G = np.hstack([G, dom.taboo_g(X, taboo)])
            f = np.full(len(X), np.inf)
            ok = ~np.any(G > 0, axis=1)
            vals = np.full(len(X), -np.inf)
            if ok.any():
                vals[ok] = acq(X[ok])
            f = -vals
            f[~ok] = 1e30                                  # not scored: ranked by violation alone
            out["F"] = f.reshape(-1, 1)
            out["G"] = G

    log = []

    class _Log(Callback):
        def notify(self, algorithm):
            pop = algorithm.pop
            F = pop.get("F")[:, 0]
            CV = pop.get("CV")[:, 0]
            if cfg.keep_log:
                log.append(dict(gen=int(algorithm.n_gen), n_eval=int(algorithm.evaluator.n_eval),
                                X=np.asarray(pop.get("X"), np.float32), F=np.asarray(-F, np.float32),
                                CV=np.asarray(CV, np.float32)))
            else:
                ok = CV <= 0
                log.append(dict(gen=int(algorithm.n_gen), n_eval=int(algorithm.evaluator.n_eval),
                                best=float(-F[ok].min()) if ok.any() else None, n_feasible=int(ok.sum())))

    seeds = np.asarray(seeds, float).reshape(-1, dom.d) if seeds is not None and len(seeds) else np.zeros((0, dom.d))
    if taboo and len(seeds):                       # seeds inside the rule's balls, moved just outside (move_out)
        seeds = dom.move_out(seeds, taboo, np.random.default_rng([int(seed), 592]))
    alg = GA(pop_size=cfg.pop, sampling=Smp(seeds, None), crossover=Cx(), mutation=Mut(), repair=Rep(),
             eliminate_duplicates=True)
    res = minimize(_P(), alg, ("n_gen", cfg.gens), seed=int(seed), callback=_Log(), verbose=False)
    pop = res.pop
    X = np.asarray(pop.get("X"), float)
    F = -np.asarray(pop.get("F"), float)[:, 0]
    CV = np.asarray(pop.get("CV"), float)[:, 0]
    return dict(X=X, F=F, CV=CV, log=log, n_eval=int(res.algorithm.evaluator.n_eval))


# ================================================================================================== the polish
def _acq_module(acq):
    import torch
    from botorch.acquisition import AcquisitionFunction

    class _A(AcquisitionFunction):
        def __init__(self):
            torch.nn.Module.__init__(self)
            self.model = torch.nn.Module()

        def forward(self, X):
            b = X.shape[:-2]
            return acq.torch_unit(X.reshape(-1, X.shape[-1])).reshape(b)

    return _A()


def _botorch_ineq(ineq, d):
    """``coef . u <= rhs`` as BoTorch's ``(indices, coefficients, rhs)`` meaning ``sum coef_i x_i >= rhs``."""
    import torch
    out = []
    for coef, rhs in ineq:
        idx = np.where(coef != 0)[0]
        if not len(idx):
            continue
        out.append((torch.as_tensor(idx, dtype=torch.long), torch.as_tensor(-coef[idx], dtype=torch.double),
                    float(-rhs)))
    return out


def polish(acq, dom: Domain, z0, rng, n_rand: int = 3, maxiter: int = 150, relax: bool = False):
    """Gradient steps on ``acq`` from design z0 with its elements (and copper's rule sides) fixed: BoTorch's
    ``optimize_acqf`` with the bounds, the absent elements held at zero and the linear constraints passed in, from z0
    and ``n_rand`` uniform points of the same piece. Returns (design or None, value, info)."""
    import torch
    from botorch.optim import optimize_acqf
    lo, hi, fixed, ineq, _ = dom.polytope(z0)
    sides_nat = list(dom.last_sides_nat)
    u0 = dom.to_unit(z0)[0]
    starts = [u0]
    if n_rand:
        on = np.asarray(z0)[:dom.E] > 0
        R = dom.sample_uniform(n_rand * 4, rng, mask=on)
        Rf = [r for r in R if not dom.check_exact(r) and _in_poly(dom.to_unit(r)[0], lo, hi, ineq)]
        starts += [dom.to_unit(r)[0] for r in Rf[:n_rand]]
    ff = {i: 0.0 for i in fixed}
    free = [i for i in range(dom.d) if i not in ff]
    if not free:
        return None, -np.inf, dict(reason="nothing free")
    B = torch.as_tensor(np.vstack([lo, hi]), dtype=torch.double)
    ic = torch.as_tensor(np.clip(np.vstack(starts), lo, hi), dtype=torch.double).unsqueeze(1)
    A = _acq_module(acq)
    t0 = time.perf_counter()
    try:
        cand, val = optimize_acqf(A, bounds=B, q=1, num_restarts=len(starts), batch_initial_conditions=ic,
                                  inequality_constraints=_botorch_ineq(ineq, dom.d) or None, fixed_features=ff,
                                  options=dict(maxiter=int(maxiter)), retry_on_optimization_warning=False)
    except Exception as e:                                   # an optimizer failure leaves the GA's design
        return None, -np.inf, dict(reason=f"optimize_acqf: {type(e).__name__}: {e}"[:300])
    u = cand.detach().numpy().reshape(-1)
    z = dom.from_unit(u)[0]
    z[:dom.E][np.asarray(z0)[:dom.E] <= 0] = 0.0
    ze = dom.make_exact(z, relax, extra=sides_nat)
    info = dict(starts=len(starts), s=round(time.perf_counter() - t0, 4), acq_opt=float(val))
    if ze is None:
        info["reason"] = "not exactly feasible after rounding"
        return None, -np.inf, info
    return ze, float(acq(ze[None])[0]), info


def _in_poly(u, lo, hi, ineq):
    if np.any(u < lo - 1e-12) or np.any(u > hi + 1e-12):
        return False
    return all(float(c @ u) <= r + 1e-12 for c, r in ineq)


# ================================================================================================== the search
def optimize(acq, dom: Domain, seeds=None, seed: int = 0, cfg: GAConfig | None = None, polish_on: bool = True,
             exclude=None, taboo=None):
    """The GA, then the gradient polish of its best few designs. Returns the best design (in its own units), its
    exact value and a log. ``exclude``: designs (own units) the search may not return. ``taboo``: designs it must keep
    away from (``Domain.taboo_g``: made or in flight, a batch's earlier picks), a constraint in the GA and a check on
    each polished design."""
    cfg = cfg or GAConfig()
    taboo = list(taboo or [])
    t0 = time.perf_counter()
    rng = np.random.default_rng([int(seed), 591])
    n_acq0 = getattr(acq, "n_eval", 0)
    ga = run_ga(acq, dom, seeds, seed, cfg, taboo=taboo)
    t_ga = time.perf_counter() - t0
    n_acq_ga = getattr(acq, "n_eval", 0) - n_acq0          # the acquisition's evaluations in the GA (feasible designs)
    ok = np.array([not dom.check_exact(x) for x in ga["X"]]) & np.isfinite(ga["F"])
    if taboo:
        ok &= ~np.any(dom.taboo_g(ga["X"], taboo) > 0, axis=1)
    if exclude is not None and len(exclude):
        Ex = np.asarray(exclude, float).reshape(-1, dom.d)
        same = np.array([np.any(np.all(Ex == x, axis=1)) for x in ga["X"]])
        ok &= ~same
    out = dict(ga_n_eval=ga["n_eval"], ga_acq_evals=int(n_acq_ga), ga_s=round(t_ga, 4), log=ga["log"], seed=int(seed),
               cfg=cfg.state(), pop=ga["X"][np.argsort(-ga["F"], kind="stable")])  # the last population, best first
    if not ok.any():
        out.update(z=None, value=-np.inf, source="none")
        return out
    order = [i for i in np.argsort(-ga["F"]) if ok[i]]
    zb, vb = ga["X"][order[0]].copy(), float(acq(ga["X"][order[0]][None])[0])
    out.update(ga_value=vb, ga_z=zb.copy())
    src, pol = "ga", []
    if polish_on and cfg.polish_top > 0:                  # polish_top=0: the GA's best as it is (round 8)
        t1 = time.perf_counter()
        seen = set()
        for i in order:
            z = ga["X"][i]
            key = tuple((z[:dom.E] > 0).tolist()) + dom.polytope(z)[4]
            if key in seen:
                continue
            seen.add(key)
            zp, vp, info = polish(acq, dom, z, rng, cfg.polish_rand, cfg.polish_iter)
            if zp is not None and taboo and np.any(dom.taboo_g(zp[None], taboo) > 0):
                zp, vp, info["reason"] = None, -np.inf, "too close to a design made, in flight or picked"
            info.update(start_value=float(ga["F"][i]), value=vp, k=int((z[:dom.E] > 0).sum()))
            pol.append(info)
            if zp is not None and vp > vb:
                zb, vb, src = zp, vp, "ga+polish"
            if len(seen) >= cfg.polish_top:
                break
        out["polish_s"] = round(time.perf_counter() - t1, 4)
    out.update(z=zb, value=vb, source=src, polish=pol, s=round(time.perf_counter() - t0, 4))
    assert not dom.check_exact(zb), dom.check_exact(zb)
    assert not taboo or not np.any(dom.taboo_g(zb[None], taboo) > 0)
    return out


def relaxed(acq, dom: Domain, seed: int = 0, num_restarts: int = 16, raw_samples: int = 1024, maxiter: int = 200):
    """The gradient search alone on the relaxed problem: every element free in [0, bound], only the linear caps (no
    element limit, floor or copper rules). BoTorch's ``optimize_acqf`` with its own initial conditions (raw samples
    from the polytope, Boltzmann-selected restarts). Returns (design in own units, value, info)."""
    import torch
    from botorch.optim import optimize_acqf
    lo, hi = np.zeros(dom.d), np.ones(dom.d)
    ineq = [(np.concatenate([row * dom.hi, np.zeros(dom.P)]), float(cap)) for row, cap in zip(dom.A, dom.b)]
    B = torch.as_tensor(np.vstack([lo, hi]), dtype=torch.double)
    A = _acq_module(acq)
    torch.manual_seed(int(seed))
    t0 = time.perf_counter()
    cand, val = optimize_acqf(A, bounds=B, q=1, num_restarts=num_restarts, raw_samples=raw_samples,
                              inequality_constraints=_botorch_ineq(ineq, dom.d), options=dict(maxiter=maxiter),
                              retry_on_optimization_warning=False)
    z = dom.from_unit(cand.detach().numpy().reshape(-1))[0]
    ze = dom.make_exact(z, relax=True)
    if ze is None:
        return None, -np.inf, dict(s=round(time.perf_counter() - t0, 4))
    return ze, float(acq(ze[None])[0]), dict(s=round(time.perf_counter() - t0, 4), acq_opt=float(val),
                                             k=int((ze[:dom.E] > 0).sum()), strict=dom.check_exact(ze))

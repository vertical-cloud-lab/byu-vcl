"""Uniform samples of the constrained design spaces, for the random-search baseline (issue 592).

**What "uniform" means here.** A design is a composition (one amount per alloying element, the base metal the
remainder) plus process settings. An element is either absent (exactly 0) or present at least at the activity floor
(0.05 wt%), so the space is a union of polytopes, one per set of present elements, of different dimensions. Lebesgue
measure alone would put all of the probability on the largest sets, so the sampler fixes a reference measure and is
uniform with respect to it:

* each element has one coordinate ``u`` in [0, 1]: below 1/2 it is absent; otherwise its amount is
  ``floor + (2u - 1) (hi - floor)``. So every element is present with probability 1/2, independently, and when present
  its amount is uniform between the floor and the element's bound;
* each process setting is uniform in the planners' own encoding (``Var.from_unit``: log-uniform where the space says
  ``log``, i.e. scan speed and DED travel speed);
* a draw that breaks any limit is thrown away **whole** and drawn again. Rejection keeps the distribution uniform on
  what is accepted; nothing is rescaled, projected or repaired.

The result is the uniform distribution on the feasible set, with every set of present elements given the same
weight before the limits are applied (after them, a set keeps the share of its box that is feasible). The limits are
those of ``Space.check`` (each element's bound, the floor, the base metal's minimum, the joint caps and copper's
conditional rules: twin/spaces.py), plus the number of elements present (``K_LIMITS``):

* aluminum, 2 to 8 alloying elements: FLAIME's plan searches subsystems from ternary to 9-component (DAL
  ``consolidation-2``, flaime-genesis-proposal.tex, Activity 1), kept as a real constraint (Sterling, issue 591);
* copper, 1 to 8 (all of them): the ONR proposal searches all eight elements and sets no cap on how many are used
  at once; ``Space.sample``'s 6 has no source (Sterling, issue 591). ``k_max`` is an option, off (8) by default.

**The old sampler** (``Space.sample``, kept unchanged and used by every planner's candidate lists): draw the number of
elements ``k`` uniformly in ``k_range`` (2-8 for aluminum, 1-6 for copper), then which ones, then their amounts
uniformly between the floor and the bound, then ``repair``: copper's rules are enforced by moving amounts (``Ni = Fe``
above 7 % Al, ``Fe = 2.3`` below 1.5 % Al, ``Si = 0.1`` without Nb, Cr/Nb/Si zeroed above 3 % Al) and a design over a
joint cap or the base metal's minimum is scaled down onto it. That puts a share of the draws exactly on the caps and
planes, gives each ``k`` the same weight and never makes a copper alloy with 7 or 8 elements. ``compare()`` measures
the difference (``python -m twin.uniform6 compare``: out/twin6/random/sampler.md).

``kind="sobol"`` draws the same coordinates from a scrambled Sobol sequence instead of a pseudo-random stream, with
the same rejection (as Ax does for linear constraints): a space-filling version of the same distribution.
"""
from __future__ import annotations

import json
import math
import sys
import warnings
from pathlib import Path

import numpy as np

from twin import spaces as SP

K_LIMITS = {"flaime_al": (2, 8), "onr_cu": (1, 8)}
K_SOURCES = {
    "flaime_al": "FLAIME's ternary to 9-component subsystems (DAL consolidation-2, flaime-genesis-proposal.tex, "
                 "Activity 1); a real constraint (Sterling, issue 591)",
    "onr_cu": "no cap: the ONR proposal searches all eight elements (DAL PR 117, Table tab:space) and sets none "
              "(Sterling, issue 591); at least one alloying element",
}
TOL = 1e-9


def k_limits(key, k_max=None):
    lo, hi = K_LIMITS[key]
    n = len(SP.SPACES[key].elements)
    hi = min(hi, n) if k_max is None else min(int(k_max), n)
    return lo, hi


def n_present(space, d) -> int:
    return sum(1 for e in space.elements if d.get(e, 0.0) > 0.0)


def violations(space, d, k_lim) -> list:
    """Every limit a design breaks: ``Space.check``'s, and the number of elements present."""
    bad = list(space.check(d))
    k = n_present(space, d)
    if not (k_lim[0] <= k <= k_lim[1]):
        bad.append(f"{k} alloying elements, outside {k_lim[0]}-{k_lim[1]}")
    for v in space.process:
        x = d.get(v.name)
        if x is None or not (v.lo - TOL <= x <= v.hi + TOL):
            bad.append(f"{v.name} outside {v.lo}-{v.hi}")
    return bad


class Uniform:
    """Uniform draws of one space's feasible designs (module docstring). ``kind``: 'random' (numpy's PCG64 stream)
    or 'sobol' (scrambled Sobol). Every draw, accepted or not, is counted (``n_drawn``, ``n_rejected``,
    ``why``: the limits the rejected draws broke, by text)."""

    def __init__(self, key, seed=0, kind="random", k_max=None):
        self.key = key
        self.space = SP.SPACES[key]
        self.kind = kind
        self.k_lim = k_limits(key, k_max)
        self.ne = len(self.space.elements)
        self.dim = self.ne + len(self.space.process)
        self.rng = np.random.default_rng(seed)
        self.sob = None
        if kind == "sobol":
            from scipy.stats import qmc
            self.sob = qmc.Sobol(self.dim, scramble=True, seed=seed)
        elif kind != "random":
            raise ValueError(kind)
        self.n_drawn = self.n_rejected = 0
        self.why = {}

    def _point(self):
        if self.sob is not None:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")          # draws of one: Sobol's balance warning
                return self.sob.random(1)[0]
        return self.rng.random(self.dim)

    def decode(self, u) -> dict:
        """The design a point of [0, 1]^dim stands for (module docstring); no repair."""
        sp = self.space
        d = {}
        for i, e in enumerate(sp.elements):
            hi = sp.bounds[e][1]
            d[e] = 0.0 if u[i] < 0.5 else float(sp.floor + (2.0 * u[i] - 1.0) * (hi - sp.floor))
        for j, v in enumerate(sp.process):
            d[v.name] = float(v.from_unit(u[self.ne + j]))
        return d

    def draw(self) -> dict:
        for _ in range(1_000_000):
            d = self.decode(self._point())
            self.n_drawn += 1
            bad = violations(self.space, d, self.k_lim)
            if not bad:
                return d
            self.n_rejected += 1
            for b in bad:
                self.why[b] = self.why.get(b, 0) + 1
        raise RuntimeError(f"{self.key}: no feasible draw in a million")

    def sample(self, n) -> list:
        return [self.draw() for _ in range(n)]

    def stats(self) -> dict:
        return dict(kind=self.kind, k_limits=list(self.k_lim), drawn=self.n_drawn, rejected=self.n_rejected,
                    acceptance=round((self.n_drawn - self.n_rejected) / self.n_drawn, 4) if self.n_drawn else None)


def old_sample(key, n, seed=0) -> list:
    """The old sampler, as the planners' candidate lists and round 1-3's random arm use it: one ``Space.sample``
    call per design with a fresh seed from ``seed``'s stream (``policies.Base.new_design``)."""
    sp = SP.SPACES[key]
    rng = np.random.default_rng(seed)
    return [sp.sample(1, seed=int(rng.integers(1 << 30)))[0] for _ in range(n)]


# --------------------------------------------------------------------------------------- how much the two differ
OUT = Path(__file__).resolve().parent.parent / "out" / "twin6" / "random"


def _on_cap(space, d, tol=1e-6) -> list:
    """The joint caps, base-metal minimum and copper planes a design sits exactly on (within ``tol``)."""
    out = []
    els = space.elements
    tot = sum(d[e] for e in els)
    if abs(tot - (100.0 - space.min_balance)) < tol:
        out.append(f"{space.balance} at its minimum ({space.min_balance:g} %)")
    if space.key == "flaime_al":
        for g, cap in ((("Mg", "Zn", "Li"), 10.0), (("Cu", "Mg"), 5.0), (("Sc", "Zr"), 1.5)):
            if abs(sum(d[e] for e in g) - cap) < tol:
                out.append(" + ".join(g) + f" = {cap:g}")
    else:
        if d["Al"] > 7.0 and d["Fe"] > 0 and abs(d["Ni"] - d["Fe"]) < tol:
            out.append("Ni = Fe (above 7 % Al)")
        if d["Al"] < 1.5 and abs(d["Fe"] - 2.3) < tol:
            out.append("Fe = 2.3 (below 1.5 % Al)")
        if d["Nb"] <= 0 and abs(d["Si"] - 0.1) < tol:
            out.append("Si = 0.1 (without Nb)")
    return out


def summarize(key, designs) -> dict:
    sp = SP.SPACES[key]
    els = sp.elements
    W = np.array([[d.get(e, 0.0) for e in els] for d in designs])
    k = (W > 0).sum(1)
    caps = {}
    for d in designs:
        for c in _on_cap(sp, d):
            caps[c] = caps.get(c, 0) + 1
    on = (W > 0)
    mean_on = {e: (float(W[on[:, j], j].mean()) if on[:, j].any() else None) for j, e in enumerate(els)}
    P = np.array([[sp.process[j].to_unit(d[v.name]) for j, v in enumerate(sp.process)] for d in designs])
    return dict(
        n=len(designs),
        k_hist={int(i): int((k == i).sum()) for i in range(0, len(els) + 1) if (k == i).any()},
        k_mean=float(k.mean()),
        p_present={e: float(on[:, j].mean()) for j, e in enumerate(els)},
        mean_if_present=mean_on,
        solute_total_mean=float(W.sum(1).mean()),
        on_a_cap=caps,
        on_any_cap=int(sum(1 for d in designs if _on_cap(sp, d))),
        process_unit_mean={v.name: float(P[:, j].mean()) for j, v in enumerate(sp.process)},
    )


def _ks(a, b):
    from scipy.stats import ks_2samp
    return float(ks_2samp(a, b).statistic)


def compare(n=20000, seed=0) -> dict:
    """The new sampler against the old one, ``n`` designs each, both campaigns."""
    out = {}
    for key in SP.SPACES:
        u = Uniform(key, seed=seed)
        new = u.sample(n)
        old = old_sample(key, n, seed=seed)
        sp = SP.SPACES[key]
        bad_old = sum(1 for d in old if violations(sp, d, k_limits(key)))
        rn, ro = summarize(key, new), summarize(key, old)
        ks = {}
        for e in sp.elements:
            ks[e] = _ks(np.array([d[e] for d in new]), np.array([d[e] for d in old]))
        ks["solute total"] = _ks(np.array([sum(d[e] for e in sp.elements) for d in new]),
                                 np.array([sum(d[e] for e in sp.elements) for d in old]))
        kn = np.array([n_present(sp, d) for d in new])
        ko = np.array([n_present(sp, d) for d in old])
        ks["elements present"] = _ks(kn, ko)
        out[key] = dict(new=rn, old=ro, sampler=u.stats(), ks=ks, old_outside_new_limits=bad_old,
                        k_source=K_SOURCES[key])
    return out


def write_compare(res, path=OUT):
    path.mkdir(parents=True, exist_ok=True)
    (path / "sampler.json").write_text(json.dumps(res, indent=1) + "\n")
    L = ["# The uniform sampler against the old `Space.sample` (issue 592)", "",
         "Made by `python -m twin.uniform6 compare` (twin/uniform6.py). 20,000 designs from each sampler and campaign, "
         "seed 0. The new sampler is the random-search arms' (`random6`, `sobol6`); the old one is what every "
         "planner's candidate list draws from and what `random6_old` uses. Everything is simulated.", ""]
    for key, r in res.items():
        sp = SP.SPACES[key]
        n, o = r["new"], r["old"]
        L += [f"## {key} ({sp.balance} base)", "",
              f"Elements present: new {r['sampler']['k_limits'][0]}-{r['sampler']['k_limits'][1]} "
              f"({r['k_source']}); old `k_range` {sp.k_range[0]}-{sp.k_range[1]}. The new sampler accepted "
              f"{r['sampler']['acceptance']:.1%} of its draws.", "",
              "| | new (uniform) | old (`Space.sample`) |", "|---|---|---|",
              f"| mean elements present | {n['k_mean']:.2f} | {o['k_mean']:.2f} |",
              f"| mean total solute, wt% | {n['solute_total_mean']:.2f} | {o['solute_total_mean']:.2f} |",
              f"| designs exactly on a cap or rule plane | {n['on_any_cap'] / n['n']:.1%} | "
              f"{o['on_any_cap'] / o['n']:.1%} |"]
        for c in sorted(set(n["on_a_cap"]) | set(o["on_a_cap"])):
            L.append(f"| ... on {c} | {n['on_a_cap'].get(c, 0) / n['n']:.1%} | {o['on_a_cap'].get(c, 0) / o['n']:.1%} |")
        L.append(f"| old designs outside the new limits | | {r['old_outside_new_limits'] / o['n']:.1%} |")
        L += ["", "Elements present, share of designs:", "", "| k | " + " | ".join(
            str(k) for k in range(1, len(sp.elements) + 1)) + " |", "|---|" + "---|" * len(sp.elements)]
        for lab, s in (("new", n), ("old", o)):
            L.append(f"| {lab} | " + " | ".join(f"{s['k_hist'].get(str(k), s['k_hist'].get(k, 0)) / s['n']:.1%}"
                                                 for k in range(1, len(sp.elements) + 1)) + " |")
        L += ["", "Each element: how often present, its mean amount when present (wt%), and the two-sample "
                  "Kolmogorov-Smirnov distance between the samplers' amounts (0: the same distribution, 1: disjoint):",
              "", "| element | bound | present, new | present, old | mean if present, new | mean if present, old "
                  "| KS |", "|---|---|---|---|---|---|---|"]
        for e in sp.elements:
            mn, mo = n["mean_if_present"][e], o["mean_if_present"][e]
            L.append(f"| {e} | {sp.bounds[e][1]:g} | {n['p_present'][e]:.1%} | {o['p_present'][e]:.1%} | "
                     f"{'-' if mn is None else f'{mn:.3f}'} | {'-' if mo is None else f'{mo:.3f}'} | "
                     f"{r['ks'][e]:.3f} |")
        L += [f"| total solute | | | | | | {r['ks']['solute total']:.3f} |",
              f"| elements present | | | | | | {r['ks']['elements present']:.3f} |", ""]
    (path / "sampler.md").write_text("\n".join(L) + "\n")
    return path / "sampler.md"


def main(argv):
    if argv[:1] == ["compare"]:
        n = int(argv[1]) if len(argv) > 1 else 20000
        res = compare(n)
        print(write_compare(res))
        for key, r in res.items():
            print(key, "acceptance", r["sampler"]["acceptance"], "k mean new/old", round(r["new"]["k_mean"], 2),
                  round(r["old"]["k_mean"], 2), "on a cap new/old", r["new"]["on_any_cap"], r["old"]["on_any_cap"])
        return 0
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

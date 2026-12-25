"""Random search, the baseline every campaign comparison includes (issue 592).

Rounds 1-3 had random and Sobol arms; rounds 4-6 dropped them. These put them back on round 6's engine, as planners
that are not smart about alloys:

* ``random6``: each new alloy and its process settings are one draw from the uniform distribution on the space the
  planners may use, with every limit met (twin/uniform6.py: each element present with probability 1/2 and then
  uniform between the 0.05 wt% floor and its bound, process settings uniform in the planners' encoding, a draw that
  breaks any limit thrown away whole; aluminum 2-8 alloying elements, copper 1-8);
* ``sobol6``: the same distribution drawn from a scrambled Sobol sequence (rejection as above), a design of
  experiments instead of a random stream;
* ``random6_old``: the old sampler (``Space.sample``: the number of elements first, then a repair that scales designs
  onto the caps; copper at most 6 elements), kept so the two can be compared on campaigns as well as on draws.

**Every decision after the alloy is chosen** is the engine's routine rule (``Base2.advance2``), the same one the
heuristic and the conventional planner (``expert``) use, and none of it looks at the alloy:

* *atomize*: the new design's powder is made at its own drawn atomizer settings (superheat, pour pressure,
  amplitude), with the lab's number of runs per charge (``Base2.runs_for``: aluminum 2, copper 3, at the standard
  crucible);
* *aluminum print*: every lot with at least 30 g left is printed once, at nine settings: the design's own drawn LPBF
  settings and eight random moves around them (``policies.perturb``, 0.15 of each range, atomizer settings unchanged);
* *aluminum test*: each build whose bars came out sound (relative density >= 0.98, crack density < 0.3) is tensile
  tested; unsound builds are not;
* *copper*: each lot with 450 g goes to a small DED deposit at four settings (its own and three random moves, 0.2);
  the soundest block (density >= 0.98, cracks < 0.3, ranked by density) is the one carried on: powder topped up to
  2 kg if needed (``go_large``), NSL's large deposit in the conventional lab or the cell's own in the automated lab, at
  that block's settings; a sound large deposit (>= 0.97, cracks < 0.5) gets the tensile and immersion tests;
* *when to start a new alloy*: whenever the engine asks and capacity allows, at most four new designs offered at a
  time (round 3's ``Async`` adapter); a design the engine turns away for capacity is offered again first.

Who decides is the engine's rule for a planner that is a program (round 5's ``Decide``): in the conventional lab every
step waits for the lab's review windows and meetings, as every planner's does; in the automated lab it is ``auto``, as
BOFN's and pKGFN's are (only the heuristic and the conventional planner are a person's choices there). Spends over the
sign-off limit wait for the working day's sign-off, as theirs do. Nothing here fits a model or reads the truth.
"""
from __future__ import annotations

from twin import uniform6 as U6
from twin.opt import policies2 as P2
from twin.opt import policies3 as P3


class Random6(P2.Base2):
    """Uniform random search: a fresh uniform draw whenever a new design can start; the routine steps after it."""
    name = "random6"
    sampler = "random"            # twin/uniform6.py ``Uniform(kind=...)``, or "old" (``Space.sample``)
    label = "random design (uniform on the constrained space)"

    def __init__(self, key, seed=0, crucible=None, k_max=None):
        super().__init__(key, seed, crucible)
        # its own stream, apart from the downstream steps' (``rng``, ``gen``), so that the alloys a seed draws do not
        # depend on how many prints or deposits came before
        s = 592_000 + 1000 * int(seed) + (1 if self.al else 2)
        self.uniform = None if self.sampler == "old" else U6.Uniform(key, seed=s, kind=self.sampler, k_max=k_max)
        self._old_rng = None
        if self.sampler == "old":
            import numpy as np
            self._old_rng = np.random.default_rng(s)
        self.counts = dict(new=0)

    def draw(self):
        if self.uniform is not None:
            return self.uniform.draw()
        return self.space.sample(1, seed=int(self._old_rng.integers(1 << 30)))[0]

    def propose(self, v, n):
        self.advance2(v)
        acts = self.take(n)
        while len(acts) < n and self.can_start_new(v):
            acts.append(P2._ann(self.powder_action(self.draw(), v=v), self.label))
            self.counts["new"] += 1
        return acts[:n]

    def sampler_stats(self):
        return dict(self.uniform.stats(), why=dict(self.uniform.why)) if self.uniform is not None else \
            dict(kind="old (Space.sample)")


class Sobol6(Random6):
    name = "sobol6"
    sampler = "sobol"
    label = "Sobol design (scrambled, uniform on the constrained space)"


class Random6Old(Random6):
    name = "random6_old"
    sampler = "old"
    label = "random design (old Space.sample: k first, repaired onto the caps)"


CLASSES = {"random6": Random6, "sobol6": Sobol6, "random6_old": Random6Old}
POLICIES = tuple(CLASSES)
LABELS = {"random6": "random search", "sobol6": "Sobol", "random6_old": "random search (old sampler)"}


def make(name, key, seed, crucible=None):
    if name not in CLASSES:
        raise ValueError(name)
    return P3.Async(CLASSES[name](key, seed, crucible), name)

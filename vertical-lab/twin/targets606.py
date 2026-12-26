"""PR 606 (step 5): each seed's targets and oracle from a search that no run beats; ``targets7``'s interface.

Round 7's oracle (``targets7``) searched compositions by random draws and a composition-only climb, with every print
or deposit setting from one fixed random grid of 400 and the atomizer held at its defaults. The planners search every
setting, the atomizer's included, and go to the settings' limits, which a random grid never reaches, so runs beat it:
``gpbo7`` in issue 605's automated lab, seed 1, reached 0.863 against that seed's oracle of 0.825 (its part was
printed at four settings' limits from a lot poured at 115 mbar; the same truth scores it 0.862 at its own settings).

Here the oracle is searched over the planners' own space, every setting free (``acqopt.Domain``: element bounds, the
floor, element counts, caps, copper's rules, every atomizer and print or deposit setting between its limits), by
``acqopt``'s GA restarted from every finished run's best part (rounds 7 and 8 and issue 605, every arm and lab, from
every seed), round 7's oracle designs, the reference alloys and the best of random designs, then a local climb; a
design's value is ``oracle.true_utility`` at its own settings (a lot atomized at the true liquidus plus its
superheat) averaged over atomizer draws. T1 is the best reference alloy at its best settings, searched the same way
with the composition fixed; T2 is halfway from T1 to the oracle (round 7's definitions). The search is
``out/twin6/checks/pilot606/oracle/oracle606.py``; its table, ``oracle606.json`` there, is what this module reads.
Copper's 1,250 degC liquidus cap is not a limit of the oracle (an oracle without it is at least as high); the table
gives each copper oracle design's open-node liquidus.

    from twin import targets606
    targets606.targets(seed)      # {"T1": {campaign: u}, "T2": {...}}, as targets7.targets
    targets606.oracle(seed)       # {campaign: u}

Seeds outside the table raise ``KeyError``: run ``oracle606.py job SEED KEY`` and ``oracle606.py report`` first.
Everything is simulated.
"""
from __future__ import annotations

import json
from pathlib import Path

TABLE = Path(__file__).resolve().parent.parent / "out" / "twin6" / "checks" / "pilot606" / "oracle" / "oracle606.json"
_T = None


def _table() -> dict:
    global _T
    if _T is None:
        _T = json.loads(TABLE.read_text())["seeds"]
    return _T


def seed_record(seed: int) -> dict:
    """``targets7``'s per-seed record shape: ``{"seed": s, "campaigns": {key: {T1, T2, oracle, sota, references,
    oracle_design, ...}}}``."""
    t = _table()
    if str(int(seed)) not in t:
        raise KeyError(f"seed {seed} is not in {TABLE}: run oracle606.py job {seed} KEY for both campaigns, then report")
    return dict(seed=int(seed), campaigns=t[str(int(seed))])


def targets(seed: int) -> dict:
    """``bench2.targets``'s shape ({"T1": {campaign: u}, "T2": ...}) for one seed."""
    o = seed_record(seed)
    return {t: {k: o["campaigns"][k][t] for k in o["campaigns"]} for t in ("T1", "T2")}


def oracle(seed: int) -> dict:
    o = seed_record(seed)
    return {k: o["campaigns"][k]["oracle"] for k in o["campaigns"]}


if __name__ == "__main__":
    import sys
    for s in sys.argv[1:]:
        print(s, json.dumps(dict(targets(int(s)), oracle=oracle(int(s)))), flush=True)

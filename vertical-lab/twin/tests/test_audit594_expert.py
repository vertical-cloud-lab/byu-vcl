"""Audit of issue 594: the conventional planner (``expert``, round 6g) runs out of moves and then chooses nothing.

Its search is finite: each family's one-factor moves at three step sizes, then pairs of factors at the smallest step
around the last base. When no tested alloy beats its best, that list ends, ``Expert._next`` returns ``None`` at every
later meeting, and the lab makes no new alloy for the rest of the campaign. In the committed five-year rows of the
2 x 2 (``g_arms``) the automated lab's expert arm tests its last aluminum part on day 583 (median of 16 seeds) and
tests nothing at all in years four and five, in either campaign.

No twin run is started here. The counts read committed result rows.
"""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from audit594_lib import EARLY_ROWS, RUNS, make_view, read_rows  # noqa: E402
from twin.opt import expert6  # noqa: E402

YEAR_H = 8760.0


def _meetings(n=120):
    """The expert at ``n`` weekly meetings on a fixed view, with everything it chooses started at once (the best
    case for it) and a CALPHAD screen that passes everything. Returns the number chosen at each meeting."""
    v = make_view(EARLY_ROWS)
    p = expert6.Expert("flaime_al", seed=0)
    p.bind(None, None)
    chosen = []
    for m in range(1, n + 1):
        before = p.counts["chosen"]
        p._choose(v, 168.0 * m)
        p.queue.clear()
        p.unstarted.clear()
        chosen.append(p.counts["chosen"] - before)
    return chosen


@pytest.mark.xfail(strict=True, reason="audit 594 X1: the expert's move list is finite; once it is used up the "
                   "planner chooses nothing at every later meeting, with the lab free")
def test_expert_chooses_something_at_every_meeting():
    chosen = _meetings()
    empty = [i + 1 for i, c in enumerate(chosen) if c == 0]
    assert not empty, f"nothing chosen at {len(empty)} of {len(chosen)} meetings, from meeting {empty[0]} on"


def test_expert_runs_dry_for_good():
    """Once it has chosen nothing, it never chooses again unless a new result beats its best (and none can arrive,
    because nothing is being made)."""
    chosen = _meetings()
    first_empty = chosen.index(0)
    assert sum(chosen[:first_empty]) == 128 and first_empty == 32
    assert sum(chosen[first_empty:]) == 0


def _g_rows():
    rows = []
    for p in sorted(RUNS.glob("g_arms.slice-r6g_arms-*.jsonl")):
        rows += read_rows(p)
    return rows


def _by_arm(rows, key):
    """(policy, lab) -> seed -> hours of every tested part of campaign ``key``."""
    out = {}
    for r in rows:
        cfg = r["cfg"]
        if r.get("days_run", 0) < 1800:
            continue
        t = [d["t_h"] for d in r["campaigns"][key].get("demonstrated") or []]
        out.setdefault((cfg["policy"], cfg["lab"]), {})[cfg["seed"]] = t
    return out


@pytest.mark.xfail(strict=True, reason="audit 594 X1: in the committed five-year rows the automated lab's expert arm "
                   "tests no aluminum part in years four and five, in any of 16 seeds")
def test_committed_expert_rows_keep_testing_through_year_five():
    rows = _g_rows()
    if not rows:
        pytest.skip("the g_arms slices are not in this checkout")
    arm = _by_arm(rows, "flaime_al")[("expert", "vertical")]
    idle = [s for s, t in arm.items() if not any(x >= 3 * YEAR_H for x in t)]
    assert not idle, f"{len(idle)} of {len(arm)} seeds test nothing after year three"


def test_committed_expert_rows_counts():
    """The counts quoted in the audit."""
    rows = _g_rows()
    if not rows:
        pytest.skip("the g_arms slices are not in this checkout")
    al, cu = _by_arm(rows, "flaime_al"), _by_arm(rows, "onr_cu")

    def last_day(arm):
        return sorted(round(max(t) / 24) for t in arm.values())

    def idle_45(arm):
        return sum(1 for t in arm.values() if not any(x >= 3 * YEAR_H for x in t))

    a = al[("expert", "vertical")]
    assert len(a) == 16 and idle_45(a) == 16
    assert (last_day(a)[0], int(np.median(last_day(a))), last_day(a)[-1]) == (408, 583, 1081)
    assert idle_45(cu[("expert", "vertical")]) == 16
    assert int(np.median(last_day(cu[("expert", "vertical")]))) == 510
    c = al[("expert", "conventional")]
    assert len(c) == 16 and idle_45(c) == 12 and int(np.median(last_day(c))) == 857
    # the networks, same lab, same horizon: every seed still testing aluminum in years four and five
    for pol in ("bofn3", "pkgfn3"):
        n = al[(pol, "conventional")]
        assert idle_45(n) == 0 and min(last_day(n)) > 1700

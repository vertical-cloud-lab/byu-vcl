"""Round 6's two-year cut (PR 512): the experiment chapter's four new parts, round 5 left as it was, the baseline mark,
and the replay's room after its why day.

    TWIN_VIDEO_ROUND=6 python -m pytest -q twin/tests/test_video_round6.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

if os.environ.get("TWIN_VIDEO_ROUND", "") != "6":
    pytest.skip("round 6's cut: run with TWIN_VIDEO_ROUND=6", allow_module_level=True)

HERE = Path(__file__).resolve().parents[2]
NEW = {"see1", "see2", "fai1", "fai2", "fai3", "ded1", "ded2", "ded3", "pip1", "pip2", "pip3"}


def test_the_new_parts_draw_and_say_where_they_come_from():
    from twin.video import experiments as E
    keys = [k for k, _, _ in E.PARTS]
    assert keys.index("seeding") < keys.index("composition")
    assert keys.index("atomize") < keys.index("failures") < keys.index("print") < keys.index("ded") < keys.index("sem")
    assert keys.index("sem") < keys.index("pip") < keys.index("mech")
    for k in ("seeding", "failures", "ded", "pip"):
        s = E.segment(k)
        assert s.sources and s.captions and s.marks, k
        assert all(name.startswith(k + ".") and not name.endswith(".start") for name in s.marks), k
        for t in (0.5, s.DURATION / 2, s.DURATION - 0.5):
            fr = s.frame(t)
            assert fr.ndim == 3 and fr.shape[2] == 3


def test_the_new_lines_are_round_6s_only():
    code = "from twin.video import experiments as E; print(','.join(r['id'] for r in E.script(write=False)))"
    out = subprocess.run([sys.executable, "-c", code], cwd=HERE, env=dict(os.environ, TWIN_VIDEO_ROUND="5"),
                         capture_output=True, text=True, check=True).stdout
    assert not set(out.strip().split(",")) & NEW
    from twin.video import experiments as E
    assert NEW <= {r["id"] for r in E.script(write=False)}


def test_every_line_fits_its_part():
    """No new line runs past the end of its part, and each is placed (it has a recording, or one can be made)."""
    from twin.video import experiments as E
    N = E.narration()
    rec = N._record()
    if any(not N._reusable(ln, rec) for ln in N.lines() if ln["id"] in NEW):
        pytest.skip("the new lines have no recording: python -m twin.video.experiments tts")
    import tempfile
    placed = N.track(E.record_plan(), E.marks(), E.total(), Path(tempfile.gettempdir()) / "exp_narration_test.wav")
    for p in placed:
        if p["id"] in NEW:
            assert not any("past the end" in w for w in p["warn"]), (p["id"], p["warn"])


def test_the_baseline_line_needs_the_baseline():
    """'These baseline runs leave it out' is true only while like6.json's rows are tier 1's."""
    from twin.video import data as D
    from twin.video import exp_data as X
    from twin.video import experiments as E
    tier = str((json.loads((D.RES / "like6.json").read_text()).get("basis") or {}).get("tier"))
    assert E.CONDITIONS["baseline"](dict(X.load_facts())) == (tier == "1")


def test_a_baseline_cut_marks_every_frame_and_hides_nothing():
    """Every frame of a cut on tier 1's rows carries the same band, and the picture inside it is whole."""
    import numpy as np
    from twin.video import cut5 as C5
    if C5.BASELINE is None:
        pytest.skip("round 6's rows are not tier 1's baseline")
    x, y, w, h = C5._inner()
    assert y > 0 and 0 < w < C5.W and 0 < h < C5.H
    band = C5.mark(np.zeros((h, w, 3), np.uint8))
    assert band[:y].std() > 0                                   # the band has its words on it
    for t in (1.0, 100.0):
        fr = C5.frame_at(t)
        assert fr.shape == (C5.H, C5.W, 3)
        assert (fr[:y] == band[:y]).all()                       # nothing is drawn over the band
        assert (fr[y:y + h, x:x + w] != 0).any()                # and the picture is inside it
    pic = C5.fit(C5.segment("title")["fn"](1.0))
    assert (C5.mark(pic)[y:y + h, x:x + w] == pic).all()        # the band covers none of the picture


def test_the_replay_has_room_after_its_why_day():
    from twin.video import replay5 as R5
    T = R5.tl()
    assert T.dur - T.video(R5.why_day() * R5.HPD) >= R5.WHY_TAIL_S - 1.0
    assert all(b >= a for a, b in zip(T.vg, T.vg[1:]))           # the clock never runs backwards or jumps

"""The floor-space segment's text-free cut (twin/video/floorspace_textfree.py): no VTK needed.

    cd vertical-lab && python -m pytest -q twin/tests/test_floorspace_textfree.py
"""
from __future__ import annotations

import numpy as np
import pytest
from PIL import ImageDraw

from twin.video import floorspace_story as FSS
from twin.video import floorspace_textfree as TF
from twin.video import style as ST


@pytest.fixture(scope="module")
def cut():
    return TF.CutTF()


def test_only_the_layouts_names_are_drawn(cut, monkeypatch):
    """Every string drawn anywhere in the cut, at every half second, is a label naming a layout or a row."""
    drawn = []
    orig = ImageDraw.ImageDraw.text

    def spy(self, xy, text, *a, **k):
        drawn.append(text)
        return orig(self, xy, text, *a, **k)
    monkeypatch.setattr(ImageDraw.ImageDraw, "text", spy)
    grey = np.full((1080, 1920, 3), 200, np.uint8)
    for t in np.arange(0.0, cut.T, 0.5):
        cut.frame(float(t), grey if t < FSS.T3D_END else None)
    assert drawn, "no labels at all"
    assert set(drawn) <= TF.WORDS, set(drawn) - TF.WORDS
    assert not any(ch.isdigit() for s in drawn for ch in s)
    assert all(len(s.split()) <= 5 for s in drawn)


def test_labels_fit_their_plans(cut):
    """Each plan's label is no wider than its plan and the gap after it, so no two labels touch."""
    k, pos, wid, _ = cut.geometry()
    gap = 1800.0 * k
    f = ST.font(TF.F_PLAN, bold=True)
    for n, lines in TF.PLAN.items():
        w = max(f.getlength(s) for s in lines)
        assert w <= wid[n] + gap - 8, (n, w, wid[n])
        assert pos[n][0] + w <= 1920 - 20, n


def test_bars_one_scale_inside_their_plans(cut):
    """Every bar is at one scale (px per m2) and ends inside its plan's width; the floor machines' block is the same
    in the vertical lab and both layouts for robots, and the vertical lab is the shortest bar in each row."""
    _, _, wid, _ = cut.geometry()
    parts = cut.bar_parts()
    for n, (whole, mb) in parts.items():
        assert whole * TF.BAR_K <= wid[n], n
        if mb is not None:
            assert 0 < mb < whole
    assert len({mb for _, mb in parts.values() if mb is not None}) == 1
    assert parts["vertical"][0] == min(parts[n][0] for n in ("conventional", "flat", "robots", "vertical"))
    assert parts["vertical2"][0] < parts["capacity"][0]


def test_emerald_beat_cut(cut):
    """The cut ends 2.5 s after f9 (Emerald Cloud Lab's beat, f10, was a text panel alone), with f1-f9 in it."""
    ids = [ln["id"] for ln in cut.lines]
    assert "f10" not in ids and ids[-1] == "f9"
    assert cut.T == pytest.approx(cut.lines[-1]["t1"] + 2.5, abs=0.06)
    assert all(ln["t1"] <= cut.T for ln in cut.lines)
    b = cut.beats()
    assert b["bars1"] < b["f11"] < b["rowB"] < b["bars2"] < b["f9"] < b["split"] < cut.T

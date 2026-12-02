"""Periodic-table heatmap: one value per element, one blue ramp, a value label in every cell.

Every cell carries its value as text, so the figure is its own table view; the CSV the
values come from is committed next to it.
"""

from __future__ import annotations

from typing import Callable

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LogNorm, Normalize
from matplotlib.patches import FancyBboxPatch

import style as S
from elements import ELEMENTS, position


def ptable(values: dict[str, float], *, title: str, subtitle: str, fmt: Callable[[float], str],
           out: str, log: bool = True, vmin: float | None = None, vmax: float | None = None,
           labels: dict[str, str] | None = None, cbar_label: str = "", footnote: str = "",
           marks: dict[str, str] | None = None, ticks: list[float] | None = None) -> None:
    """values: symbol -> number (missing or <=0 for log => grey cell).
    labels: optional override of the value text per symbol.
    marks:  optional short flag drawn in the cell's top-right corner (e.g. '*' = low confidence)."""
    S.setup()
    labels = labels or {}
    marks = marks or {}
    vals = {k: v for k, v in values.items() if v is not None and np.isfinite(v) and (v > 0 or not log)}
    arr = np.array(list(vals.values()))
    lo = vmin if vmin is not None else (arr[arr > 0].min() if log else arr.min())
    hi = vmax if vmax is not None else arr.max()
    norm = LogNorm(lo, hi) if log else Normalize(lo, hi)

    fig = plt.figure(figsize=(15, 9.4))
    ax = fig.add_axes([0.02, 0.10, 0.96, 0.76])
    ax.set_xlim(0.5, 18.5)
    ax.set_ylim(10.0, 0.5)
    ax.axis("off")
    w = 0.94
    for z, sym, name, _ in ELEMENTS:
        r, c = position(z)
        y = r + (0.35 if r >= 8 else 0)
        v = vals.get(sym)
        if v is None:
            fc, tc, txt = S.EMPTY, S.EMPTY_INK, labels.get(sym, "")
        else:
            rgba = S.BLUES(norm(np.clip(v, lo, hi)))
            fc, tc, txt = rgba, S.ink_on(rgba), labels.get(sym, fmt(v))
        ax.add_patch(FancyBboxPatch((c - w / 2, y - w / 2), w, w, boxstyle="round,pad=0,rounding_size=0.06",
                                    fc=fc, ec="none"))
        ax.text(c - w / 2 + 0.06, y - w / 2 + 0.07, str(z), fontsize=6, color=tc, va="top", ha="left", alpha=0.85)
        ax.text(c, y - 0.05, sym, fontsize=13, fontweight="bold", color=tc, ha="center", va="center")
        if txt:
            ax.text(c, y + 0.29, txt, fontsize=6.8, color=tc, ha="center", va="center")
        if sym in marks:
            ax.text(c + w / 2 - 0.06, y - w / 2 + 0.05, marks[sym], fontsize=8, color=tc, ha="right", va="top")

    fig.text(0.02, 0.965, title, fontsize=17, fontweight="bold", color=S.INK, va="top")
    fig.text(0.02, 0.925, subtitle, fontsize=10.5, color=S.INK2, va="top")
    cax = fig.add_axes([0.19, 0.775, 0.36, 0.022])
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=S.BLUES), cax=cax, orientation="horizontal")
    cb.outline.set_visible(False)
    cb.ax.tick_params(labelsize=8, color=S.AXIS, length=3)
    if log and ticks is None:
        ticks = [10 ** k for k in range(int(np.ceil(np.log10(lo))), int(np.floor(np.log10(hi))) + 1)]
    if ticks is not None:
        cb.set_ticks(ticks)
        cb.set_ticklabels([fmt(t) for t in ticks])
    if cbar_label:
        cax.set_title(cbar_label, fontsize=8.5, color=S.INK2, loc="left", fontweight="normal", pad=4)
    if footnote:
        fig.text(0.02, 0.035, footnote, fontsize=8, color=S.INK2, va="bottom", wrap=True)
    fig.savefig(out)
    plt.close(fig)

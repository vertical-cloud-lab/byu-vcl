"""Shared chart style: the reference palette from the dataviz skill (light mode).

Sequential magnitude = one blue ramp, light to dark. Categories = the eight slots in
fixed order, never cycled; a ninth category folds into "Other".
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

INK = "#191919"
INK2 = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
SURFACE = "#ffffff"
EMPTY = "#f3f3f3"  # no-data cell
EMPTY_INK = "#9c9c9c"

SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
OTHER = "#b5b5b5"  # neutral for the folded "Other" category

BLUE_RAMP = ["#cce3fd", "#b6d5f8", "#9dc8f7", "#84b9f3", "#6aabf1", "#519ced", "#338ced",
             "#257de0", "#2370cd", "#1b64be", "#1757ac", "#0f4a96", "#0e3d7e"]
BLUES = LinearSegmentedColormap.from_list("vcl_blues", BLUE_RAMP)


def setup() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "text.color": INK,
        "axes.labelcolor": INK2,
        "axes.edgecolor": AXIS,
        "axes.linewidth": 0.8,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "xtick.color": INK2,
        "ytick.color": INK2,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "savefig.dpi": 150,
        "legend.frameon": False,
    })


def ink_on(rgba) -> str:
    """White text on dark fills, primary ink on light ones (relative luminance test)."""
    r, g, b = rgba[:3]
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return "#ffffff" if lum < 0.5 else INK


def tidy_axes(ax, grid_axis: str = "x") -> None:
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if grid_axis:
        ax.grid(axis=grid_axis)
        ax.set_axisbelow(True)


def fmt_tonnes(t: float) -> str:
    if t >= 1e9:
        return f"{t/1e9:.1f} Gt" if t < 1e10 else f"{t/1e9:.0f} Gt"
    if t >= 1e6:
        return f"{t/1e6:.0f} Mt" if t >= 1e7 else f"{t/1e6:.1f} Mt"
    if t >= 1e3:
        return f"{t/1e3:.0f} kt" if t >= 1e4 else f"{t/1e3:.1f} kt"
    return f"{t:.0f} t" if t >= 10 else f"{t:.1f} t"


def fmt_usd(v: float) -> str:
    if v >= 1e12:
        return f"${v/1e12:.1f}T"
    if v >= 1e9:
        return f"${v/1e9:.0f}B" if v >= 1e10 else f"${v/1e9:.1f}B"
    if v >= 1e6:
        return f"${v/1e6:.0f}M"
    return f"${v/1e3:.0f}k"


def fmt_share(s: float) -> str:
    if s >= 0.0995:
        return f"{s*100:.0f}%"
    if s >= 0.00995:
        return f"{s*100:.1f}%"
    if s >= 1e-4:
        return f"{s*100:.2f}%"
    if s >= 1e-6:
        return f"{s*1e6:.0f} ppm"
    return f"{s*1e9:.0f} ppb" if s >= 1e-9 else f"{s*1e9:.1f} ppb"


def fit_text(ax, x: float, y: float, name: str, sub: str, width: float, height: float,
             sizes: tuple[float, ...] = (8, 6.5), shorten: bool = True, **kw):
    """Draw "name\nsub" at (x, y), data coordinates, only if it fits in width x height.

    The rendered text is measured, not estimated. The full name is tried at each font size
    in turn; if it fits at none and shorten is set, the name is shortened with an ellipsis
    at the smallest size. If even that does not fit, nothing is drawn and None is returned.
    """
    r = ax.figure.canvas.get_renderer()
    (x0, y0), (x1, y1) = ax.transData.transform([(x, y), (x + width, y + height)])
    wpx, hpx = abs(x1 - x0), abs(y1 - y0)

    def attempt(n: str, fs: float):
        t = ax.text(x, y, f"{n}\n{sub}" if sub else n, fontsize=fs, linespacing=1.05, **kw)
        bb = t.get_window_extent(renderer=r)
        if bb.width <= wpx and bb.height <= hpx:
            return t, bb
        t.remove()
        return None, bb

    for fs in sizes:
        t, bb = attempt(name, fs)
        if t is not None:
            return t
    n = name
    while shorten and len(n.rstrip("…")) > 4 and bb.height <= hpx:
        n = n.rstrip("…")[:-2].rstrip(" ,(") + "…"
        t, bb = attempt(n, sizes[-1])
        if t is not None:
            return t
    return None

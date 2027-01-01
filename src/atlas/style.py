"""The atlas's visual language: one palette, one title block, and the atlas-specific marks.

* Four asset colours that stay the same on every page: equities navy, housing brick, bonds teal,
  bills grey.
* One diverging scale for returns, brick-red for losses through paper white to deep teal for
  gains, centred on zero.
* Tile cartograms: each of the 18 countries is one square, placed roughly where it sits on the
  map, so a value per country reads like a map without a shapefile.
* Return stripes: one cell per year, coloured by that year's real return (after Ed Hawkins's
  warming stripes).
"""

from __future__ import annotations

import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402  (the backend is chosen first)
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

PALETTE: dict[str, str] = {
    "ink": "#1d2433",
    "muted": "#7a8394",
    "faint": "#c9cfd8",
    "grid": "#e7eaef",
    "paper": "#fbfaf7",
    "band": "#f1efe9",
    "navy": "#1f4e9c",
    "brick": "#b5523b",
    "teal": "#2a9d8f",
    "grey": "#8a8f98",
    "gold": "#c99a2e",
    "violet": "#6d4fa3",
    "accent": "#e0632b",
}
ASSET_COLOURS = {
    "equity": PALETTE["navy"],
    "housing": PALETTE["brick"],
    "bonds": PALETTE["teal"],
    "bills": PALETTE["grey"],
    "wealth": PALETTE["gold"],
}
RETURNS_CMAP = LinearSegmentedColormap.from_list(
    "atlas_returns", ["#7f1d1d", "#c2573f", "#eab59f", "#f7f5f0", "#a8d5cf", "#2a9d8f", "#0b4f4a"]
)
SOURCE = (
    "Jorda-Schularick-Taylor Macrohistory Database, Release 6 (CC BY-NC-SA 4.0); real returns deflated by each country's CPI."
)


def apply_style() -> None:
    plt.rcParams.update(
        {
            "figure.dpi": 110,
            "font.family": "DejaVu Sans",
            "font.size": 9.5,
            "axes.titlesize": 10.5,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.labelcolor": PALETTE["ink"],
            "axes.edgecolor": PALETTE["faint"],
            "axes.facecolor": "white",
            "axes.grid": True,
            "grid.color": PALETTE["grid"],
            "grid.linewidth": 0.7,
            "xtick.color": PALETTE["muted"],
            "ytick.color": PALETTE["muted"],
            "legend.frameon": False,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.facecolor": PALETTE["paper"],
            "savefig.facecolor": PALETTE["paper"],
        }
    )


def new_figure(width: float, height: float) -> Figure:
    apply_style()
    return plt.figure(figsize=(width, height))


def title_block(fig: Figure, title: str, subtitle: str | None = None, kicker: str | None = None) -> None:
    """Kicker (small caps chapter label), bold title, wrapped grey subtitle, all left-aligned."""
    top = 0.975
    if kicker:
        fig.text(0.02, top, kicker.upper(), fontsize=8.5, color=PALETTE["brick"], fontweight="bold", va="top")
        top -= 0.035
    fig.text(0.02, top, title, fontsize=14.5, fontweight="bold", color=PALETTE["ink"], va="top")
    if subtitle:
        fig.text(0.02, top - 0.055, textwrap.fill(subtitle, 175), fontsize=9.5, color=PALETTE["muted"], va="top")


def caption(fig: Figure, text: str = SOURCE) -> None:
    fig.text(0.02, 0.012, textwrap.fill(text, 210), fontsize=7.5, color=PALETTE["muted"], va="bottom")


def tidy(ax: Axes, *, title: str | None = None, xlabel: str | None = None, ylabel: str | None = None) -> Axes:
    if title:
        ax.set_title(title, color=PALETTE["ink"])
    if xlabel:
        ax.set_xlabel(xlabel)
    if ylabel:
        ax.set_ylabel(ylabel)
    return ax


def pct(ax: Axes, axis: str = "y", decimals: int = 0) -> None:
    from matplotlib.ticker import FuncFormatter

    f = FuncFormatter(lambda v, _: f"{100 * v:.{decimals}f}%")
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(f)


def save(fig: Figure, path: str | Path, dpi: int = 150) -> Path:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=dpi)
    plt.close(fig)
    return out


# ------------------------------------------------------------------ atlas marks


def returns_norm(lo: float = -0.3, hi: float = 0.3) -> TwoSlopeNorm:
    return TwoSlopeNorm(vcenter=0.0, vmin=lo, vmax=hi)


def tile_map(
    ax: Axes,
    values: pd.Series,
    tiles: dict[str, tuple[int, int]],
    *,
    norm: TwoSlopeNorm,
    fmt: str = "{:.1%}",
    title: str | None = None,
    cmap: LinearSegmentedColormap = RETURNS_CMAP,
) -> None:
    """Draw one square per country at its tile position, coloured by its value and labelled."""
    from matplotlib.patches import FancyBboxPatch

    ax.set_aspect("equal")
    ax.axis("off")
    for country, (cx, cy) in tiles.items():
        v = values.get(country, np.nan)
        face = cmap(norm(v)) if np.isfinite(v) else PALETTE["band"]
        ax.add_patch(
            FancyBboxPatch(
                (cx + 0.05, -cy + 0.05), 0.9, 0.9, boxstyle="round,pad=0,rounding_size=0.08", fc=face, ec="white", lw=1.5
            )
        )
        dark = np.isfinite(v) and abs(norm(v) - 0.5) > 0.3
        col = "white" if dark else PALETTE["ink"]
        label = {"Netherlands": "Neth.", "Switzerland": "Switz.", "Australia": "Austral."}.get(country, country)
        ax.text(cx + 0.5, -cy + 0.66, label, ha="center", va="center", fontsize=7.2, color=col)
        ax.text(
            cx + 0.5,
            -cy + 0.36,
            fmt.format(v) if np.isfinite(v) else "n/a",
            ha="center",
            va="center",
            fontsize=9.5,
            fontweight="bold",
            color=col,
        )
    xs = [c for c, _ in tiles.values()]
    ys = [r for _, r in tiles.values()]
    ax.set_xlim(min(xs) - 0.1, max(xs) + 1.1)
    ax.set_ylim(-max(ys) - 0.1, 1.1)
    if title:
        ax.set_title(title, color=PALETTE["ink"], loc="left")


def stripes(ax: Axes, frame: pd.DataFrame, *, norm: TwoSlopeNorm, cmap: LinearSegmentedColormap = RETURNS_CMAP) -> None:
    """Rows = columns of ``frame`` (countries), cells = years; missing years stay blank."""
    m = frame.T.to_numpy(dtype=np.float64)
    masked = np.ma.masked_invalid(m)
    cm = cmap.copy()
    cm.set_bad(PALETTE["band"])
    years = frame.index.to_numpy()
    ax.pcolormesh(np.append(years, years[-1] + 1) - 0.5, np.arange(m.shape[0] + 1), masked, cmap=cm, norm=norm, shading="flat")
    ax.set_yticks(np.arange(m.shape[0]) + 0.5, list(frame.columns))
    ax.invert_yaxis()
    ax.grid(False)
    ax.tick_params(axis="y", length=0)
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)


def colorbar(
    fig: Figure,
    mappable_norm: TwoSlopeNorm,
    rect: tuple[float, float, float, float],
    label: str,
    cmap: LinearSegmentedColormap = RETURNS_CMAP,
) -> None:
    from matplotlib.cm import ScalarMappable

    cax = fig.add_axes(rect)
    cb = fig.colorbar(ScalarMappable(norm=mappable_norm, cmap=cmap), cax=cax, orientation="horizontal")
    cb.ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{100 * v:.0f}%"))
    cb.outline.set_visible(False)
    cb.set_label(label, fontsize=8, color=PALETTE["muted"])
    cb.ax.tick_params(labelsize=7.5, colors=PALETTE["muted"])

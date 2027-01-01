"""Every chart in the atlas, registered once: file name, title, description, chapter and source."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from matplotlib.figure import Figure

from .. import data
from ..style import save

CHAPTERS: dict[int, str] = {1: "The rate of return on everything"}
JST = (data.JST_FILE,)


@dataclass(frozen=True)
class Item:
    filename: str
    title: str
    description: str
    build: Callable[[], Figure]
    day: int
    requires: tuple[str, ...] = JST

    def available(self) -> bool:
        return data.available(list(self.requires))


def items() -> tuple[Item, ...]:
    from . import day01 as c1

    rows = [
        ("hero", "One unit since 1870", "Growth of one real unit in each asset class, equal-weighted across countries.", c1.hero),
        ("ridgeline", "Distributions of annual returns", "Ridgeline of annual real returns, common sample.", c1.ridgeline),
        (
            "tiles",
            "An atlas of returns",
            "Tile maps of each country's geometric mean real return, four asset classes.",
            c1.tiles_assets,
        ),
        ("stripes-equity", "Equity stripes", "Every country-year's real equity return as a coloured cell.", c1.stripes_equity),
        (
            "stripes-housing",
            "Housing stripes",
            "Every country-year's real housing return as a coloured cell.",
            c1.stripes_housing,
        ),
        ("decades", "Decade by decade", "Geometric mean real equity return by country and decade.", c1.decades),
        ("small-multiples", "Eighteen histories", "Real wealth paths of four asset classes in each country.", c1.small_multiples),
        ("risk-return", "Risk and return", "Volatility against geometric mean for 72 country-asset pairs.", c1.risk_return),
        ("bump", "The winner of each decade", "Rank of the four asset classes by decade.", c1.bump),
        (
            "drag",
            "Volatility drag (CFA model)",
            "Arithmetic versus geometric means and the sigma^2/2 approximation.",
            c1.volatility_drag,
        ),
        (
            "building-blocks",
            "Grinold-Kroner building blocks (CFA model)",
            "Equity returns split into income, growth and valuation.",
            c1.building_blocks,
        ),
        ("housing-blocks", "Rent and price", "Housing returns split into rental income and price growth.", c1.housing_blocks),
        ("shortfall", "Time diversification (CFA model)", "Probability of a real loss by holding period.", c1.shortfall),
        ("rolling30", "Thirty-year returns", "Trailing 30-year real returns, equities and housing.", c1.rolling30),
        ("premia", "Risk premia", "Equity and housing premia over bills by country.", c1.premia),
        ("r-minus-g", "r > g", "Return on wealth against GDP growth by country.", c1.r_minus_g),
        (
            "correlation",
            "How the assets move together",
            "Pooled and within-country correlations of real returns.",
            c1.correlation,
        ),
        ("coverage", "What the atlas stands on", "Data coverage by country, asset and year.", c1.coverage),
        ("extremes", "The worst years", "The twelve worst real returns for equities and bonds.", c1.extremes),
        (
            "map-still",
            "The map in its worst decade",
            "Tile map of trailing ten-year real equity returns in the worst decade.",
            c1.map_still,
        ),
    ]
    return tuple(Item(f"d01-{f}.png", t, d, b, 1) for f, t, d, b in rows)


ANIMATIONS = {
    "d01-map-through-time.gif": (
        "The map through time",
        "Trailing ten-year real equity returns, 1880-2020, as an animated tile map.",
        1,
    )
}


def build(out_dir: str | Path = "docs/images", only: str | None = None, animations: bool = True) -> list[Path]:
    written = []
    for item in items():
        if only and only not in (item.filename, str(item.day)):
            continue
        if not item.available():
            print(f"skipped {item.filename}: needs the JST file (atlas data fetch)")
            continue
        written.append(save(item.build(), Path(out_dir) / item.filename))
    if animations and (only is None or only == "1" or only in ANIMATIONS) and data.available(list(JST)):
        from . import day01

        written.append(day01.animate_map(Path(out_dir) / "d01-map-through-time.gif"))
    return written


def markdown(prefix: str = "images") -> str:
    lines = ["# Gallery", "", "Every image is rebuilt from source with `atlas gallery` after `atlas data fetch`.", ""]
    for day, title in CHAPTERS.items():
        lines += [f"## Chapter {day}: {title}", ""]
        for name, (t, desc, d) in ANIMATIONS.items():
            if d == day:
                lines += [f"**{t}** - {desc}", "", f"![{t}]({prefix}/{name})", ""]
        for item in items():
            if item.day == day:
                lines += [f"**{item.title}** - {item.description}", "", f"![{item.title}]({prefix}/{item.filename})", ""]
    return "\n".join(lines)

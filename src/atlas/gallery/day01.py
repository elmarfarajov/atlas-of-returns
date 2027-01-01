"""Chapter 1: the rate of return on everything, 1870-2020.

Eighteen countries, four asset classes, 150 years. Every number in a title or subtitle is
computed from the data when the chart is drawn.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from .. import data
from .. import returns as R
from ..style import (
    ASSET_COLOURS,
    PALETTE,
    RETURNS_CMAP,
    caption,
    colorbar,
    new_figure,
    pct,
    returns_norm,
    stripes,
    tidy,
    tile_map,
    title_block,
)

KICKER = "Chapter 1 · The rate of return on everything"
ORDER = ("equity", "housing", "bonds", "bills")


@lru_cache(maxsize=1)
def _d() -> pd.DataFrame:
    return data.jst()


@lru_cache(maxsize=1)
def _p() -> pd.DataFrame:
    return R.real_panel(_d())


def _geo_by_country(asset: str) -> pd.Series:
    p = _p().dropna(subset=[asset])
    return p.groupby("country")[asset].apply(R.geometric)


# ------------------------------------------------------------------ charts


def hero() -> Figure:
    idx = {a: R.pooled_index(_p(), a) for a in ORDER}
    fig = new_figure(14.5, 7.2)
    end = {a: float(s.iloc[-1]) for a, s in idx.items()}
    yrs = idx["equity"].index
    title_block(
        fig,
        f"One unit in 1870 became {end['housing']:,.0f} in housing, {end['equity']:,.0f} in equities, {end['bonds']:,.1f} in bonds and {end['bills']:,.1f} in bills",
        f"Growth of one real unit in an equal-weighted portfolio of every country with data that year, {yrs[0]}-{yrs[-1]}, log scale; dividends and rents reinvested, "
        "each country's return deflated by its own inflation. Shaded: the two world wars.",
        KICKER,
    )
    ax = fig.add_axes((0.06, 0.1, 0.8, 0.7))
    for lo, hi in ((1914, 1918), (1939, 1945)):
        ax.axvspan(lo, hi, color=PALETTE["band"], zorder=0)
    for a, s in idx.items():
        ax.plot(s.index, s, color=ASSET_COLOURS[a], lw=2.4 if a in ("equity", "housing") else 1.8)
        ax.text(
            s.index[-1] + 1.5,
            s.iloc[-1],
            f"{R.NAMES[a]}\n{s.iloc[-1]:,.0f}x" if s.iloc[-1] >= 10 else f"{R.NAMES[a]}\n{s.iloc[-1]:,.1f}x",
            color=ASSET_COLOURS[a],
            va="center",
            fontsize=9.5,
            fontweight="bold",
        )
    ax.set_yscale("log")
    ax.set_xlim(yrs[0], yrs[-1] + 1)
    tidy(ax, ylabel="real wealth from one unit (log)")
    caption(fig)
    return fig


def ridgeline() -> Figure:
    from scipy.stats import gaussian_kde

    c = R.common_sample(_p())
    m = R.summary(c).set_index("asset")
    fig = new_figure(14.5, 7.0)
    title_block(
        fig,
        f"Housing matched equities' return with under half the risk: {m.loc['housing', 'arithmetic']:.1%} against {m.loc['equity', 'arithmetic']:.1%} a year, volatility {m.loc['housing', 'vol']:.0%} against {m.loc['equity', 'vol']:.0%}",
        f"Distribution of annual real returns, the same {len(c):,} country-years for every asset (years in which all four have data). Lines: mean; labels: mean, volatility and share of losing years.",
        KICKER,
    )
    ax = fig.add_axes((0.1, 0.1, 0.86, 0.7))
    grid = np.linspace(-0.6, 0.8, 600)
    for i, a in enumerate(ORDER[::-1]):
        v = c[a].clip(-0.6, 0.8).to_numpy()
        k = gaussian_kde(v, bw_method=0.18)(grid)
        k = k / k.max() * 1.6
        ax.fill_between(grid, i, i + k, color=ASSET_COLOURS[a], alpha=0.75, lw=0, zorder=10 - i)
        ax.plot(grid, i + k, color="white", lw=1.2, zorder=10 - i)
        ax.vlines(m.loc[a, "arithmetic"], i, i + 1.65, color=PALETTE["ink"], lw=1, zorder=11)
        ax.text(
            -0.585,
            i + 0.12,
            f"{R.NAMES[a]}: mean {m.loc[a, 'arithmetic']:.1%}, vol {m.loc[a, 'vol']:.1%}, losing years {m.loc[a, 'share_negative']:.0%}",
            fontsize=9.5,
            color=ASSET_COLOURS[a],
            fontweight="bold",
        )
    ax.axvline(0, color=PALETTE["muted"], lw=0.8, ls=":")
    ax.set_yticks([])
    ax.set_xlim(-0.6, 0.8)
    pct(ax, "x")
    tidy(ax, xlabel="annual real return (clipped to -60%..+80% for display)")
    ax.grid(axis="y", visible=False)
    caption(fig)
    return fig


def tiles_assets() -> Figure:
    fig = new_figure(14.5, 9.2)
    geo = {a: _geo_by_country(a) for a in ORDER}
    best = {a: (geo[a].idxmax(), geo[a].max()) for a in ("equity", "housing")}
    title_block(
        fig,
        f"An atlas of returns: {best['equity'][0]} had the best equities ({best['equity'][1]:.1%} a year), {best['housing'][0]} the best housing ({best['housing'][1]:.1%})",
        "Geometric mean real return per year from 1870 (or the first year with data) to 2020. One tile per country, placed roughly as on a map. Canada and Ireland have no return series in JST Release 6.",
        KICKER,
    )
    norm = returns_norm(-0.08, 0.08)
    for i, a in enumerate(ORDER):
        ax = fig.add_axes((0.02 + 0.49 * (i % 2), 0.47 - 0.4 * (i // 2), 0.46, 0.37))
        tile_map(ax, geo[a], R.TILES, norm=norm, title=R.NAMES[a])
    colorbar(fig, norm, (0.35, 0.075, 0.3, 0.015), "geometric mean real return a year")
    caption(fig)
    return fig


def _stripes(asset: str, title: str, sub: str) -> Figure:
    w = R.wide(_p(), asset).dropna(axis=1, how="all")
    w = w[w.notna().sum().sort_values(ascending=False).index]
    fig = new_figure(14.5, 7.6)
    title_block(fig, title, sub, KICKER)
    norm = returns_norm(-0.4, 0.4)
    ax = fig.add_axes((0.1, 0.14, 0.87, 0.64))
    stripes(ax, w, norm=norm)
    colorbar(fig, norm, (0.35, 0.075, 0.3, 0.015), "real return that year")
    caption(fig)
    return fig


def stripes_equity() -> Figure:
    w = R.wide(_p(), "equity")
    yr = w.mean(axis=1)
    worst_year, best_year = int(yr.idxmin()), int(yr.idxmax())
    share = (w < 0).mean(axis=1)
    return _stripes(
        "equity",
        f"Equity stripes: the worst year across countries was {worst_year} (average {yr.min():.0%}), the best {best_year} ({yr.max():+.0%})",
        f"One cell per country-year, coloured by that year's real equity return (capped at ±40% for colour). In {int((share > 0.75).sum())} years more than three quarters of the countries lost money in real terms. Grey: no data.",
    )


def stripes_housing() -> Figure:
    w = R.wide(_p(), "housing")
    yr = w.mean(axis=1)
    return _stripes(
        "housing",
        f"Housing stripes: calmer colours, but the same war years; worst average year {int(yr.idxmin())} ({yr.min():.0%})",
        "One cell per country-year, coloured by that year's real total housing return (rent plus price change). Housing returns begin later and have more gaps than equities. Grey: no data.",
    )


def decades() -> Figure:
    t = R.decade_table(_p(), "equity")
    t = t.loc[t.mean(axis=1).sort_values(ascending=False).index]
    avg = t.mean()
    fig = new_figure(14.5, 8.0)
    title_block(
        fig,
        f"Equities by decade: the {int(avg.idxmax())}s were best ({avg.max():.1%} a year, cross-country average), the {int(avg.idxmin())}s worst ({avg.min():.1%})",
        "Geometric mean real equity return in each decade with at least five years of data. Countries sorted by their average decade.",
        KICKER,
    )
    ax = fig.add_axes((0.1, 0.1, 0.86, 0.68))
    norm = returns_norm(-0.15, 0.15)
    m = np.ma.masked_invalid(t.to_numpy(dtype=np.float64))
    cm = RETURNS_CMAP
    ax.imshow(m, cmap=cm.with_extremes(bad=PALETTE["band"]), norm=norm, aspect="auto")
    for (i, j), v in np.ndenumerate(t.to_numpy()):
        if np.isfinite(v):
            ax.text(
                j, i, f"{100 * v:.0f}", ha="center", va="center", fontsize=7.5, color="white" if abs(v) > 0.09 else PALETTE["ink"]
            )
    ax.set_xticks(range(t.shape[1]), [f"{int(c)}s" for c in t.columns], rotation=0, fontsize=8)
    ax.set_yticks(range(t.shape[0]), t.index)
    ax.grid(False)
    caption(fig, "Cells: % a year. " + data_source())
    return fig


def data_source() -> str:
    from ..style import SOURCE

    return SOURCE


def small_multiples() -> Figure:
    p = _p()
    countries = sorted(p.dropna(subset=["equity"])["country"].unique())
    fig = new_figure(14.5, 11.5)
    eq = _geo_by_country("equity")
    title_block(
        fig,
        f"{len(countries)} histories: equities beat bonds in {int((eq > _geo_by_country('bonds').reindex(eq.index)).sum())} of {len(eq)} countries over the long run",
        "Growth of one real unit in each asset class from the first year with data, log scale (common y-axis from 0.01 to 10,000). Each line runs only over years with data.",
        KICKER,
    )
    for k, c in enumerate(countries):
        ax = fig.add_axes((0.05 + 0.16 * (k % 6), 0.63 - 0.26 * (k // 6), 0.14, 0.19))
        g = p[p["country"] == c].set_index("year")
        for a in ORDER:
            s = g[a].dropna()
            if len(s):
                ax.plot(s.index, (1 + s).cumprod(), color=ASSET_COLOURS[a], lw=1.2)
        ax.set_yscale("log")
        ax.set_ylim(0.01, 1e4)
        ax.set_xlim(1870, 2020)
        ax.set_title(c, fontsize=9.5)
        ax.tick_params(labelsize=7)
        if k % 6:
            ax.set_yticklabels([])
    from matplotlib.lines import Line2D

    fig.legend(
        [Line2D([], [], color=ASSET_COLOURS[a], lw=2) for a in ORDER],
        [R.NAMES[a] for a in ORDER],
        loc="lower center",
        ncol=4,
        bbox_to_anchor=(0.5, 0.035),
    )
    caption(fig)
    return fig


def risk_return() -> Figure:
    p = _p()
    rows = []
    for a in ORDER:
        for c, g in p.dropna(subset=[a]).groupby("country"):
            m = R.moments(g[a])
            rows.append({"asset": a, "country": c, "vol": m.vol, "geo": m.geometric, "arith": m.arithmetic})
    t = pd.DataFrame(rows)
    t["ratio"] = t["geo"] / t["vol"]
    fig = new_figure(14.5, 7.6)
    hb = t[t.asset == "housing"]["ratio"].median()
    eb = t[t.asset == "equity"]["ratio"].median()
    title_block(
        fig,
        f"Risk and return, {len(t)} country-asset pairs: housing earns {hb:.2f} of real return per unit of volatility, equities {eb:.2f}",
        "Each dot is one country's asset class over its full history: annual volatility of real returns against the geometric mean real return. Large dots: median of each asset class.",
        KICKER,
    )
    ax = fig.add_axes((0.07, 0.1, 0.88, 0.68))
    for a in ORDER:
        s = t[t.asset == a]
        ax.scatter(s["vol"], s["geo"], s=38, color=ASSET_COLOURS[a], alpha=0.75, label=R.NAMES[a], edgecolor="white", lw=0.6)
        ax.scatter(
            s["vol"].median(), s["geo"].median(), s=260, color=ASSET_COLOURS[a], edgecolor=PALETTE["ink"], lw=1.2, zorder=5
        )
    for _, r in t[(t.vol > 0.3) | (t.geo < -0.02)].iterrows():
        ax.annotate(
            f"{r.country} {r.asset}",
            (r.vol, r.geo),
            xytext=(5, 3),
            textcoords="offset points",
            fontsize=7.5,
            color=PALETTE["muted"],
        )
    ax.axhline(0, color=PALETTE["ink"], lw=0.6)
    pct(ax, "x")
    pct(ax, "y")
    tidy(ax, xlabel="volatility of annual real returns", ylabel="geometric mean real return a year")
    ax.legend(loc="lower right")
    caption(fig)
    return fig


def bump() -> Figure:
    p = _p().assign(decade=lambda x: (x["year"] // 10) * 10)
    g = p.groupby("decade")[list(ORDER)].mean()
    g = g[(g.index >= 1880) & (g.index <= 2010)]  # 2020 is a single year
    rank = g.rank(axis=1, ascending=False)
    wins = (rank == 1).sum()
    fig = new_figure(14.5, 6.8)
    title_block(
        fig,
        f"Which asset won each decade? Housing {int(wins['housing'])} times, equities {int(wins['equity'])}, bonds {int(wins['bonds'])}, bills {int(wins['bills'])}",
        "Rank of the four asset classes by mean real return across countries in each decade (1 = best). Labels: that decade's mean real return.",
        KICKER,
    )
    ax = fig.add_axes((0.08, 0.1, 0.84, 0.66))
    x = np.arange(len(rank))
    for a in ORDER:
        ax.plot(x, rank[a], color=ASSET_COLOURS[a], lw=3, marker="o", ms=16, mfc=ASSET_COLOURS[a], mec="white")
        for i, v in enumerate(g[a]):
            ax.text(i, rank[a].iloc[i], f"{100 * v:.0f}", ha="center", va="center", fontsize=7, color="white", fontweight="bold")
        ax.text(x[-1] + 0.4, rank[a].iloc[-1], R.NAMES[a], va="center", color=ASSET_COLOURS[a], fontweight="bold")
    ax.set_yticks([1, 2, 3, 4], ["1st", "2nd", "3rd", "4th"])
    ax.invert_yaxis()
    ax.set_xticks(x, [f"{d}s" for d in rank.index], fontsize=8)
    ax.set_xlim(-0.5, x[-1] + 2)
    ax.grid(False)
    caption(fig, "Labels: mean real return in % a year. " + data_source())
    return fig


def volatility_drag() -> Figure:
    p = _p()
    rows = []
    for a in ORDER:
        for c, g in p.dropna(subset=[a]).groupby("country"):
            m = R.moments(g[a])
            rows.append({"asset": a, "country": c, **m.__dict__})
    t = pd.DataFrame(rows)
    gone = t[t["worst"] <= -0.9]
    dropped = ", ".join(f"{r.country} {r.asset}" for r in gone.itertuples())
    t = t[t["worst"] > -0.9]  # a year that wipes out 90% or more (hyperinflation) leaves the approximation's range
    err = (t["drag_model"] - t["geometric"]).abs()
    fig = new_figure(14.5, 7.0)
    title_block(
        fig,
        f"CFA model 1: volatility drag. Geometric = arithmetic - sigma^2/2 is within {err.median():.2%} of the truth for the median country-asset",
        "Left: arithmetic and geometric mean real returns for every country and asset class, joined by a line; the gap is the drag. Right: the drag approximation against the actual geometric mean.",
        KICKER,
    )
    ax = fig.add_axes((0.06, 0.1, 0.55, 0.66))
    t = t.sort_values(["asset", "arithmetic"])
    y = np.arange(len(t))
    ax.hlines(y, t["geometric"], t["arithmetic"], color=[ASSET_COLOURS[a] for a in t["asset"]], lw=1.5)
    ax.scatter(t["arithmetic"], y, s=12, color=[ASSET_COLOURS[a] for a in t["asset"]])
    ax.scatter(t["geometric"], y, s=12, facecolor="white", edgecolor=[ASSET_COLOURS[a] for a in t["asset"]])
    ax.set_yticks([])
    pct(ax, "x")
    tidy(ax, xlabel="filled: arithmetic mean; open: geometric mean")
    a2 = fig.add_axes((0.68, 0.1, 0.29, 0.66))
    for a in ORDER:
        s = t[t.asset == a]
        a2.scatter(s["geometric"], s["drag_model"], s=22, color=ASSET_COLOURS[a], label=R.NAMES[a])
    lim = (t[["geometric", "drag_model"]].min().min(), t[["geometric", "drag_model"]].max().max())
    a2.plot(lim, lim, color=PALETTE["muted"], lw=0.8, ls="--")
    pct(a2, "x")
    pct(a2, "y")
    tidy(a2, xlabel="actual geometric mean", ylabel="arithmetic - sigma^2/2")
    a2.legend(loc="upper left", fontsize=8)
    caption(fig, f"{len(t)} country-asset pairs; series with a year at or below -90% are excluded ({dropped}). " + data_source())
    return fig


def building_blocks() -> Figure:
    b = R.building_blocks(_d()).sort_values("total")
    fig = new_figure(14.5, 7.4)
    title_block(
        fig,
        f"CFA model 2: Grinold-Kroner building blocks. Dividends supplied {b['income'].median():.1%} a year of a median {b['total'].median():.1%} real equity return",
        "Mean annual log real equity return by country, split exactly into income (dividends), real dividend growth and the change in valuation (log price-dividend ratio). Dots: the total.",
        KICKER,
    )
    ax = fig.add_axes((0.1, 0.1, 0.86, 0.68))
    y = np.arange(len(b))
    parts = (
        ("income", "Dividend income", PALETTE["navy"]),
        ("growth", "Real dividend growth", PALETTE["teal"]),
        ("valuation", "Change in valuation", PALETTE["gold"]),
    )
    pos, neg = np.zeros(len(b)), np.zeros(len(b))
    for col, lab, colr in parts:
        v = b[col].to_numpy()
        left = np.where(v >= 0, pos, neg)
        ax.barh(y, v, left=left, color=colr, height=0.62, label=lab)
        pos = pos + np.where(v >= 0, v, 0)
        neg = neg + np.where(v < 0, v, 0)
    ax.scatter(b["total"], y, color=PALETTE["ink"], s=28, zorder=5, label="Total real return")
    ax.set_yticks(y, [f"{c} ({n})" for c, n in zip(b.index, b["years"], strict=True)])
    ax.axvline(0, color=PALETTE["ink"], lw=0.7)
    pct(ax, "x", 1)
    tidy(ax, xlabel="mean log return a year; label: years of data")
    ax.legend(loc="lower right", ncol=2)
    caption(
        fig,
        "Each country's longest unbroken run of years with all three parts (label: years), so valuation changes add up; gaps such as Portugal's 1974-77 exchange closure would otherwise drop part of a change. Germany's run ends in 1945 and Portugal's in 1974 with dividend yields of 0.35% and 0.05%: dividends stopped, which the identity books as a rise in valuation. "
        + data_source(),
    )
    return fig


def housing_blocks() -> Figure:
    b = R.housing_blocks(_d()).sort_values("total")
    fig = new_figure(14.5, 7.4)
    title_block(
        fig,
        f"Housing is an income asset: net rent supplied {b['rent'].median():.1%} a year of a median {b['total'].median():.1%} real return, real price growth only {b['price'].median():.1%}",
        "Mean annual log real housing return by country, split into net rental income and real house-price growth.",
        KICKER,
    )
    ax = fig.add_axes((0.1, 0.1, 0.86, 0.68))
    y = np.arange(len(b))
    ax.barh(y, b["rent"], color=PALETTE["brick"], height=0.62, label="Net rental income")
    ax.barh(
        y,
        b["price"],
        left=np.where(b["price"] >= 0, b["rent"], 0),
        color=PALETTE["gold"],
        height=0.62,
        label="Real house-price growth",
    )
    ax.scatter(b["total"], y, color=PALETTE["ink"], s=28, zorder=5, label="Total real return")
    ax.set_yticks(y, [f"{c} ({n})" for c, n in zip(b.index, b["years"], strict=True)])
    ax.axvline(0, color=PALETTE["ink"], lw=0.7)
    pct(ax, "x", 1)
    tidy(ax, xlabel="mean log return a year; label: years of data")
    ax.legend(loc="lower right")
    caption(fig)
    return fig


def shortfall() -> Figure:
    s = {a: R.shortfall(_p(), a) for a in ORDER}
    fig = new_figure(14.5, 7.0)
    title_block(
        fig,
        f"CFA model 3: time diversification. Equity loss odds fall from {s['equity'].loc[1, 'loss']:.0%} (1 year) to {s['equity'].loc[30, 'loss']:.0%} (30 years); bonds' rise to {s['bonds'].loc[30, 'loss']:.0%}",
        f"Left: share of all overlapping country windows of each length with a negative real return; for housing {s['housing'].loc[30, 'loss']:.0%} of 30-year windows lost. Right: 5th to 95th percentile of the annualised real equity return by horizon. "
        "Bonds and bills lose over long horizons because inflation shocks persist for decades.",
        KICKER,
    )
    ax = fig.add_axes((0.06, 0.13, 0.42, 0.62))
    for a in ORDER:
        ax.plot(s[a].index, s[a]["loss"], color=ASSET_COLOURS[a], lw=2.2, marker="o", label=R.NAMES[a])
    pct(ax)
    tidy(ax, xlabel="holding period, years", ylabel="share of windows with a real loss")
    ax.legend(loc="upper right")
    a2 = fig.add_axes((0.56, 0.13, 0.41, 0.62))
    e = s["equity"]
    a2.fill_between(e.index, e["p05"], e["p95"], color=ASSET_COLOURS["equity"], alpha=0.18, label="5th-95th percentile")
    a2.plot(e.index, e["median"], color=ASSET_COLOURS["equity"], lw=2.2, label="median")
    a2.axhline(0, color=PALETTE["ink"], lw=0.7)
    pct(a2)
    tidy(a2, xlabel="holding period, years", ylabel="annualised real equity return")
    a2.legend(loc="upper right")
    caption(
        fig,
        "Overlapping windows share years, so they are far from independent; the 30-year figures rest on only about five non-overlapping periods per country. "
        + data_source(),
    )
    return fig


def rolling30() -> Figure:
    fig = new_figure(14.5, 7.0)
    r = {a: R.rolling_real(_p(), a, 30) for a in ("equity", "housing")}
    lo = {a: (r[a].min().min(), r[a].stack().idxmin()) for a in r}
    title_block(
        fig,
        f"Even thirty years can disappoint: the worst 30-year real equity return was {lo['equity'][0]:.1%} a year ({lo['equity'][1][1]}, to {lo['equity'][1][0]})",
        "Annualised real return over the trailing 30 years for each country (thin lines) and the cross-country median (thick).",
        KICKER,
    )
    for i, a in enumerate(r):
        ax = fig.add_axes((0.06 + 0.48 * i, 0.1, 0.42, 0.64))
        for c in r[a]:
            ax.plot(r[a].index, r[a][c], color=ASSET_COLOURS[a], lw=0.7, alpha=0.35)
        ax.plot(r[a].index, r[a].median(axis=1), color=ASSET_COLOURS[a], lw=2.6)
        ax.axhline(0, color=PALETTE["ink"], lw=0.7)
        pct(ax)
        tidy(ax, title=R.NAMES[a], ylabel="30-year annualised real return" if i == 0 else None)
    caption(fig)
    return fig


def premia() -> Figure:
    p = _p()
    e = R.premium(p, "equity")
    h = R.premium(p, "housing")
    t = pd.DataFrame({"equity": e, "housing": h}).dropna(how="all").sort_values("equity")
    fig = new_figure(14.5, 7.6)
    title_block(
        fig,
        f"Risk premia over bills: equities {e.median():.1%} and housing {h.median():.1%} a year in the median country; housing beats equities in {int((h > e).sum())} of {int(t.dropna().shape[0])}",
        "Arithmetic mean of the annual real return minus the real bill return, by country, over all years with both.",
        KICKER,
    )
    ax = fig.add_axes((0.1, 0.1, 0.86, 0.68))
    y = np.arange(len(t))
    ax.hlines(y, t.min(axis=1), t.max(axis=1), color=PALETTE["faint"], lw=3)
    ax.scatter(t["equity"], y, s=70, color=ASSET_COLOURS["equity"], label="Equity premium", zorder=3)
    ax.scatter(t["housing"], y, s=70, color=ASSET_COLOURS["housing"], label="Housing premium", zorder=3)
    ax.set_yticks(y, t.index)
    ax.axvline(0, color=PALETTE["ink"], lw=0.7)
    pct(ax, "x")
    tidy(ax, xlabel="mean excess real return over bills, a year")
    ax.legend(loc="lower right")
    caption(fig)
    return fig


def r_minus_g() -> Figure:
    t = R.r_minus_g(_p()).sort_values("gap")
    fig = new_figure(14.5, 7.6)
    title_block(
        fig,
        f"r > g everywhere: the real return on wealth beat real GDP growth in all {len(t)} countries, by {t['gap'].median():.1%} a year in the median",
        "Mean real return on total wealth (JST's capital-weighted mix of equities, housing, bonds and bills) against mean real GDP growth, by country, over years with both.",
        KICKER,
    )
    ax = fig.add_axes((0.1, 0.1, 0.86, 0.68))
    y = np.arange(len(t))
    ax.hlines(y, t["g"], t["r"], color=PALETTE["faint"], lw=3)
    ax.scatter(t["g"], y, s=70, color=PALETTE["grey"], label="g: real GDP growth", zorder=3)
    ax.scatter(t["r"], y, s=70, color=ASSET_COLOURS["wealth"], label="r: real return on wealth", zorder=3)
    for i, (_, row) in enumerate(t.iterrows()):
        ax.text(row["r"] + 0.002, i, f"+{100 * row['gap']:.1f} pp", va="center", fontsize=8, color=PALETTE["muted"])
    ax.set_yticks(y, t.index)
    pct(ax, "x")
    tidy(ax, xlabel="% a year")
    ax.legend(loc="lower right")
    caption(
        fig, "Piketty's r > g: JST's total-wealth return weights each asset by its share of national wealth. " + data_source()
    )
    return fig


def correlation() -> Figure:
    pooled, within = R.correlations(_p())
    fig = new_figure(14.5, 6.6)
    title_block(
        fig,
        f"Housing and equities move together only loosely: correlation {within.loc['equity', 'housing']:.2f} within a country, bonds and bills {within.loc['bonds', 'bills']:.2f}",
        "Correlation of annual real returns on the common sample. Left: all country-years pooled. Right: the average of the correlations computed within each country (countries with 30+ years).",
        KICKER,
    )
    from matplotlib.colors import TwoSlopeNorm

    norm = TwoSlopeNorm(0, -1, 1)
    for i, (m, lab) in enumerate(((pooled, "Pooled"), (within, "Average within country"))):
        ax = fig.add_axes((0.08 + 0.47 * i, 0.1, 0.38, 0.64))
        ax.imshow(m.to_numpy(), cmap=RETURNS_CMAP, norm=norm)
        for (a, b), v in np.ndenumerate(m.to_numpy()):
            ax.text(b, a, f"{v:.2f}", ha="center", va="center", fontsize=11, color="white" if abs(v) > 0.6 else PALETTE["ink"])
        names = [R.NAMES[a] for a in m.index]
        ax.set_xticks(range(4), names, fontsize=8.5)
        ax.set_yticks(range(4), names, fontsize=8.5)
        ax.grid(False)
        tidy(ax, title=lab)
    caption(fig)
    return fig


def coverage() -> Figure:
    p = _p()
    fig = new_figure(14.5, 8.0)
    counts = {a: int(p[a].notna().sum()) for a in ORDER}
    title_block(
        fig,
        f"What the atlas stands on: {counts['equity']:,} equity, {counts['housing']:,} housing, {counts['bonds']:,} bond and {counts['bills']:,} bill country-years",
        f"Years with a real return for each asset (coloured) and without (blank), for the {p.dropna(subset=list(ORDER), how='all')['country'].nunique()} countries with return data (JST R6 has none for Canada and Ireland). Gaps cluster in the world wars, the Spanish Civil War and early housing data.",
        KICKER,
    )
    countries = sorted(p.dropna(subset=["equity"])["country"].unique())
    ax = fig.add_axes((0.1, 0.1, 0.86, 0.68))
    for k, a in enumerate(ORDER):
        w = R.wide(p, a).reindex(columns=countries)
        for i, c in enumerate(countries):
            yrs = w.index[w[c].notna()]
            ax.scatter(yrs, np.full(len(yrs), i * 5 + k), s=2.2, marker="s", color=ASSET_COLOURS[a])
    ax.set_yticks([i * 5 + 1.5 for i in range(len(countries))], countries)
    ax.invert_yaxis()
    ax.grid(False)
    from matplotlib.lines import Line2D

    ax.legend(
        [Line2D([], [], color=ASSET_COLOURS[a], lw=5) for a in ORDER],
        [R.NAMES[a] for a in ORDER],
        loc="lower left",
        ncol=4,
        bbox_to_anchor=(0, 1.0),
    )
    caption(fig)
    return fig


def extremes() -> Figure:
    w = R.extremes(_p(), "equity", 12, worst=True)
    b = R.extremes(_p(), "bonds", 12, worst=True)
    fig = new_figure(14.5, 7.0)
    title_block(
        fig,
        f"The worst years on record: {w.loc[0, 'country']} {w.loc[0, 'year']} equities {w.loc[0, 'equity']:.0%}, {b.loc[0, 'country']} {b.loc[0, 'year']} bonds {b.loc[0, 'bonds']:.0%}",
        "The twelve worst real returns for equities (left) and government bonds (right) in any country-year. Label: that year's inflation. Bondholders lose everything in hyperinflations.",
        KICKER,
    )
    for i, (t, a) in enumerate(((w, "equity"), (b, "bonds"))):
        ax = fig.add_axes((0.1 + 0.47 * i, 0.1, 0.38, 0.66))
        y = np.arange(len(t))[::-1]
        ax.hlines(y, 0, t[a], color=ASSET_COLOURS[a], lw=2)
        ax.scatter(t[a], y, s=60, color=ASSET_COLOURS[a], zorder=3)
        for yy, (_, r) in zip(y, t.iterrows(), strict=True):
            infl = r["inflation"]
            lab = f"inflation {infl:,.0%}" if infl < 1000 else f"inflation {infl:.1e} (x100%)"
            ax.text(r[a] - 0.02, yy + 0.32, lab, fontsize=7, color=PALETTE["muted"], ha="left")
        ax.set_yticks(y, [f"{r.country} {r.year}" for r in t.itertuples()])
        ax.set_xlim(-1.05, 0.05)
        pct(ax, "x")
        tidy(ax, title=R.NAMES[a], xlabel="real return that year")
    caption(fig)
    return fig


def _frame_map(year: int, window: int = 10) -> Figure:
    roll = R.rolling_real(_p(), "equity", window)
    fig = new_figure(8.0, 5.4)
    v = roll.loc[year] if year in roll.index else pd.Series(dtype=float)
    fig.text(0.03, 0.93, f"{year - window + 1}-{year}", fontsize=22, fontweight="bold", color=PALETTE["ink"])
    fig.text(0.03, 0.87, "Real equity return a year over the last ten years", fontsize=10, color=PALETTE["muted"])
    ax = fig.add_axes((0.02, 0.1, 0.96, 0.72))
    tile_map(ax, v, R.TILES, norm=returns_norm(-0.1, 0.1), fmt="{:+.0%}")
    fig.text(0.03, 0.03, "Atlas of Returns · JST Macrohistory Database R6", fontsize=7.5, color=PALETTE["muted"])
    return fig


def animate_map(path: str | Path, first: int = 1880, last: int = 2020, step: int = 2) -> Path:
    """A GIF of the tile map through time: trailing 10-year real equity returns."""
    import io

    from PIL import Image

    frames = []
    for y in range(first, last + 1, step):
        fig = _frame_map(y)
        buf = io.BytesIO()
        fig.savefig(buf, dpi=72)
        import matplotlib.pyplot as plt

        plt.close(fig)
        buf.seek(0)
        frames.append(Image.open(buf).convert("P", palette=Image.Palette.ADAPTIVE))
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=180, loop=0, optimize=True)
    return out


def map_still() -> Figure:
    roll = R.rolling_real(_p(), "equity", 10)
    y = int(roll.median(axis=1).idxmin())
    fig = _frame_map(y)
    return fig


def tables() -> dict[str, pd.DataFrame]:
    p = _p()
    geo = pd.DataFrame({R.NAMES[a]: _geo_by_country(a) for a in ORDER})
    pooled, within = R.correlations(p)
    drag = pd.DataFrame(
        [
            {"country": c, "asset": a, **R.moments(g[a]).__dict__}
            for a in ORDER
            for c, g in p.groupby("country")
            if g[a].notna().sum() >= 20
        ]
    ).assign(model_error=lambda x: x["drag_model"] - x["geometric"])
    return {
        "summary_all": R.summary(p).set_index("asset"),
        "summary_common": R.summary(R.common_sample(p)).set_index("asset"),
        "wealth": R.summary(p, ("risky", "safe", "wealth")).set_index("asset"),
        "by_country": geo,
        "building_blocks": R.building_blocks(_d()),
        "housing_blocks": R.housing_blocks(_d()),
        "shortfall_equity": R.shortfall(p, "equity"),
        "shortfall_housing": R.shortfall(p, "housing"),
        "r_minus_g": R.r_minus_g(p),
        "premia": pd.DataFrame({"equity": R.premium(p, "equity"), "housing": R.premium(p, "housing")}).dropna(how="all"),
        "worst_equity": R.extremes(p, "equity"),
        "best_equity": R.extremes(p, "equity", worst=False),
        "worst_bonds": R.extremes(p, "bonds"),
        "decades_equity": R.decade_table(p, "equity"),
        "decades_housing": R.decade_table(p, "housing"),
        "correlation_pooled": pooled,
        "correlation_within": within,
        "shortfall_bonds": R.shortfall(p, "bonds"),
        "drag_by_country": drag,
        "coverage": pd.DataFrame(
            {
                R.NAMES[a]: p.dropna(subset=[a])
                .groupby("country")["year"]
                .agg(["count", "min", "max"])
                .apply(lambda r: f"{r['count']} ({r['min']}-{r['max']})", axis=1)
                for a in ORDER
            }
        ),
    }

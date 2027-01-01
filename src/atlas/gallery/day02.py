"""Chapter 2: equities around the world, 1900-2020.

Sixteen stock markets in local currency and in dollars, the Gordon growth model and the implied
equity risk premium, whether dividend yields forecast returns, whether economic growth pays
shareholders, and how deep and long the worst falls were. Every number in a title or subtitle is
computed when the chart is drawn.
"""

from __future__ import annotations

import io
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.figure import Figure

from .. import data
from .. import equities as E
from .. import returns as R
from ..style import (
    PALETTE,
    RETURNS_CMAP,
    caption,
    colorbar,
    new_figure,
    pct,
    returns_norm,
    tidy,
    tile_map,
    title_block,
)

KICKER = "Chapter 2 · Equities around the world"
START = 1900
HORIZONS = (1, 2, 3, 5, 7, 10, 15)
YIELD_CMAP = LinearSegmentedColormap.from_list("atlas_yield", ["#f7f5f0", "#a9c2e3", "#4f7cc0", "#1f4e9c", "#0e2a5c"])


@lru_cache(maxsize=1)
def _d() -> pd.DataFrame:
    return data.jst().sort_values(["country", "year"]).reset_index(drop=True)


@lru_cache(maxsize=1)
def _p() -> pd.DataFrame:
    return R.real_panel(_d())


def _countries() -> list[str]:
    return sorted(_p().dropna(subset=["equity"])["country"].unique())


@lru_cache(maxsize=1)
def _wealth() -> pd.DataFrame:
    return E.wealth_index(_p(), "equity", START)[_countries()]


@lru_cache(maxsize=2)
def _erp(growth: str) -> pd.DataFrame:
    e = E.implied_erp(_d(), growth=growth)
    return e[e["country"].isin(_countries())]


def _price_index() -> pd.DataFrame:
    d = _d()
    real_price = (1 + d["eq_capgain"]) / (1 + R.inflation(d)) - 1
    w = d.assign(price=real_price).pivot(index="year", columns="country", values="price").loc[START:, _countries()]
    have = w.notna().cumsum() > 0
    return (1 + w.fillna(0)).cumprod().where(have)


def _spread(y: np.ndarray, gap: float) -> np.ndarray:
    """Nudge label positions apart so that neighbours are at least ``gap`` apart (same units as y)."""
    order = np.argsort(y)
    out = y.astype(float).copy()
    for k in range(1, len(order)):
        i, j = order[k], order[k - 1]
        out[i] = max(out[i], out[j] + gap)
    return out


def _annual(x: float, years: int) -> float:
    return float(x ** (1 / years) - 1)


# ------------------------------------------------------------------ charts


def hero() -> Figure:
    w = _wealth()
    end = w.iloc[-1].sort_values()
    yrs = int(w.index[-1] - START + 1)
    fig = new_figure(14.5, 7.6)
    title_block(
        fig,
        f"One real unit in {START}: {end.index[-1]} {end.iloc[-1]:,.0f}, {end.index[0]} {end.iloc[0]:,.2f}. Same century, a {end.iloc[-1] / end.iloc[0]:,.0f}-fold gap",
        f"Real total return on equities (dividends reinvested), local currency deflated by local CPI, {START}-{w.index[-1]}, log scale. "
        f"Highlighted: the two best and two worst markets; grey: the other {len(end) - 4}.",
        KICKER,
    )
    ax = fig.add_axes((0.06, 0.1, 0.72, 0.68))
    top, bottom = list(end.index[-2:]), list(end.index[:2])
    ypos = _spread(np.log10(end[top + bottom].to_numpy()), 0.12)
    for c in w.columns:
        if c in top or c in bottom:
            continue
        ax.plot(w.index, w[c], color=PALETTE["faint"], lw=1)
    for c, col, yp in zip(top + bottom, [PALETTE["teal"], PALETTE["navy"], PALETTE["brick"], PALETTE["gold"]], ypos, strict=True):
        ax.plot(w.index, w[c], color=col, lw=2.4)
        ax.text(
            w.index[-1] + 1.5,
            10**yp,
            f"{c}  {end[c]:,.1f}  ({_annual(end[c], yrs):.1%} a year)",
            color=col,
            va="center",
            fontsize=9,
            fontweight="bold",
        )
    ax.set_yscale("log")
    ax.axhline(1, color=PALETTE["ink"], lw=0.8)
    ax.set_xlim(START, w.index[-1])
    tidy(ax, ylabel=f"real wealth from 1 unit in {START}")
    caption(fig)
    return fig


def league() -> Figure:
    t = E.currency_effect(_d(), START).sort_values("usd")
    fig = new_figure(14.5, 7.6)
    title_block(
        fig,
        f"In dollars the ranking shifts: {t['difference'].idxmax()} gains {100 * t['difference'].max():.1f} pp a year from its currency, the median market {100 * t['difference'].median():+.1f} pp",
        f"Geometric mean real equity return {START}-2020: in local currency deflated by local CPI (hollow) and in US dollars deflated by US CPI (solid), over the same years. "
        "Hyperinflation and currency-reform years are left out of both (ADR 0004). The gaps are long-run real exchange-rate trends.",
        KICKER,
    )
    ax = fig.add_axes((0.11, 0.1, 0.85, 0.67))
    y = np.arange(len(t))
    ax.hlines(y, t["local"], t["usd"], color=PALETTE["faint"], lw=3)
    ax.scatter(t["local"], y, s=70, facecolor="white", edgecolor=PALETTE["navy"], lw=1.8, label="local currency", zorder=3)
    ax.scatter(t["usd"], y, s=70, color=PALETTE["navy"], label="US dollars", zorder=3)
    ax.axvline(0, color=PALETTE["ink"], lw=0.8)
    ax.set_yticks(y, t.index)
    pct(ax, "x", 0)
    ax.legend(loc="lower right", frameon=False)
    tidy(ax, xlabel="geometric mean real return a year")
    caption(fig)
    return fig


def world() -> Figure:
    w = E.world_index(_d(), START)
    yrs = int(w.index[-1] - START + 1)
    a = {k: _annual(float(w[k].iloc[-1]), yrs) for k in ("equal", "gdp", "USA")}
    fig = new_figure(14.5, 7.4)
    title_block(
        fig,
        f"A world portfolio in dollars: {a['gdp']:.1%} a year GDP-weighted, {a['equal']:.1%} equal-weighted, against {a['USA']:.1%} for the USA alone",
        f"Growth of one real US dollar in {START}, rebalanced every year across the {int(w['n'].min())}-{int(w['n'].max())} markets with data. "
        "GDP weights use last year's real GDP at purchasing-power parity (Maddison). Log scale. Hyperinflation and currency-reform years are left out (ADR 0004).",
        KICKER,
    )
    ax = fig.add_axes((0.07, 0.1, 0.78, 0.67))
    keys = ("gdp", "equal", "USA")
    ypos = _spread(np.log10([float(w[k].iloc[-1]) for k in keys]), 0.16)
    for k, col, lab, yp in zip(
        keys,
        (PALETTE["navy"], PALETTE["teal"], PALETTE["brick"]),
        ("World, GDP-weighted", "World, equal-weighted", "USA"),
        ypos,
        strict=True,
    ):
        ax.plot(w.index, w[k], color=col, lw=2.2)
        ax.text(w.index[-1] + 1.5, 10**yp, f"{lab}  {w[k].iloc[-1]:,.0f}", color=col, va="center", fontsize=9, fontweight="bold")
    ax.set_yscale("log")
    ax.set_xlim(START, w.index[-1])
    tidy(ax, ylabel="real wealth, US dollars")
    caption(
        fig,
        "Source: JST Macrohistory Database R6 (CC BY-NC-SA 4.0); dollar returns convert at each year's exchange rate and deflate by US CPI.",
    )
    return fig


def dividend_yields() -> Figure:
    d = _d()
    dp = d.pivot(index="year", columns="country", values="eq_dp").loc[START:, _countries()].where(lambda x: x > E.MIN_YIELD)
    med = dp.median(axis=1)
    early, late = float(med.loc[START:1950].mean()), float(med.loc[2000:].mean())
    order = dp.mean().sort_values(ascending=False).index
    fig = new_figure(14.5, 7.8)
    title_block(
        fig,
        f"Shares got dearer: the median market's dividend yield fell from {early:.1%} in {START}-1950 to {late:.1%} since 2000, {1 - late / early:.0%} lower",
        "Dividend-price ratio of each market each year. Darker: higher yield, cheaper shares relative to their dividends. Blank: no data.",
        KICKER,
    )
    ax = fig.add_axes((0.1, 0.22, 0.87, 0.54))
    norm = Normalize(0, 0.1)
    cm = YIELD_CMAP.with_extremes(bad=PALETTE["band"], over="#0e2a5c")
    m = np.ma.masked_invalid(dp[order].T.to_numpy(dtype=float))
    yrs = dp.index.to_numpy()
    ax.pcolormesh(np.append(yrs, yrs[-1] + 1) - 0.5, np.arange(len(order) + 1), m, cmap=cm, norm=norm)
    ax.set_yticks(np.arange(len(order)) + 0.5, order)
    ax.invert_yaxis()
    ax.grid(False)
    colorbar(fig, norm, (0.35, 0.115, 0.3, 0.02), "dividend yield (10% and above: darkest)", cmap=YIELD_CMAP)
    caption(fig)
    return fig


def gordon_grid() -> Figure:
    e = _erp("gdp")
    now = e[e["year"] == 2020].dropna(subset=["implied_real"]).set_index("country")
    dps = np.linspace(0.0, 0.07, 141)
    gs = np.linspace(-0.02, 0.05, 140)
    DP, G = np.meshgrid(dps, gs)
    Rr = E.gordon_return(DP, G)
    usa = now.loc["USA"]
    fig = new_figure(14.5, 8.0)
    title_block(
        fig,
        f"CFA model, Gordon growth: r = D/P x (1 + g) + g. A {usa['dividend_yield']:.1%} yield and {usa['growth']:.1%} growth price US shares at {usa['implied_real']:.1%} real",
        "Implied real return for every combination of trailing dividend yield and expected real dividend growth (colour and contours). Dots: each market at the end of 2020, "
        "with growth set to its trailing 30-year real GDP growth, the CFA assumption that dividends grow with the economy.",
        KICKER,
    )
    ax = fig.add_axes((0.08, 0.1, 0.72, 0.66))
    norm = returns_norm(-0.06, 0.12)
    ax.pcolormesh(DP, G, Rr, cmap=RETURNS_CMAP, norm=norm, shading="auto")
    cs = ax.contour(DP, G, Rr, levels=[0, 0.02, 0.04, 0.06, 0.08, 0.1], colors=PALETTE["ink"], linewidths=0.7, alpha=0.6)
    ax.clabel(cs, fmt=lambda v: f"{100 * v:.0f}%", fontsize=8)
    ax.scatter(now["dividend_yield"], now["growth"], s=55, color="white", edgecolor=PALETTE["ink"], zorder=3)
    for c, r in now.iterrows():
        ax.annotate(
            c, (r["dividend_yield"], r["growth"]), xytext=(5, 4), textcoords="offset points", fontsize=8, color=PALETTE["ink"]
        )
    ax.grid(False)
    pct(ax, "x", 0)
    pct(ax, "y", 0)
    tidy(ax, xlabel="trailing dividend yield D0/P0", ylabel="expected real dividend growth g")
    colorbar(fig, norm, (0.83, 0.4, 0.14, 0.025), "implied real return")
    caption(fig)
    return fig


def gordon_check() -> Figure:
    t = E.gordon_check(_d(), START)
    fig = new_figure(14.5, 7.8)
    title_block(
        fig,
        f"The Gordon model explains history: yield plus dividend growth lands within 1.5 pp of the realised return in {int((t['gap'].abs() < 0.015).sum())} of {len(t)} markets",
        f"Each market since {START}: mean dividend yield D/P and geometric real dividend growth g combined as D/P x (1 + g) + g, against the realised geometric real return. "
        "The gap is what re-rating (a rising price-dividend ratio) added.",
        KICKER,
    )
    ax = fig.add_axes((0.08, 0.1, 0.6, 0.66))
    lo, hi = -0.08, 0.08
    ax.plot([lo, hi], [lo, hi], color=PALETTE["faint"], lw=1.5, zorder=1)
    ax.fill_between([lo, hi], [lo - 0.015, hi - 0.015], [lo + 0.015, hi + 0.015], color=PALETTE["band"], zorder=0)
    ax.scatter(t["gordon"], t["realised"], s=70, color=PALETTE["navy"], zorder=3)
    for c, r in t.iterrows():
        ax.annotate(c, (r["gordon"], r["realised"]), xytext=(5, -3), textcoords="offset points", fontsize=8.5)
    ax.set_xlim(lo, hi)
    ax.set_ylim(-0.02, hi)
    pct(ax, "x", 0)
    pct(ax, "y", 0)
    tidy(ax, xlabel="Gordon return from yield and growth", ylabel="realised geometric real return")
    ax2 = fig.add_axes((0.75, 0.1, 0.22, 0.66))
    s = t.sort_values("dividend_yield")
    ax2.barh(s.index, s["dividend_yield"], color=PALETTE["navy"], label="yield")
    ax2.barh(
        s.index,
        s["real_div_growth"],
        left=np.where(s["real_div_growth"] > 0, s["dividend_yield"], 0),
        color=PALETTE["gold"],
        label="real dividend growth",
    )
    pct(ax2, "x", 0)
    ax2.tick_params(labelsize=8)
    ax2.legend(loc="lower center", bbox_to_anchor=(0.4, 1.0), ncol=2, frameon=False, fontsize=8)
    caption(
        fig,
        "Portugal's dividends collapsed after 1974, so its real dividend growth is far below its price history. "
        + "Source: JST Macrohistory Database R6 (CC BY-NC-SA 4.0).",
    )
    return fig


def erp_history() -> Figure:
    div, gdp = _erp("dividends"), _erp("gdp")
    md = div.groupby("year")[["implied_real", "real_yield", "erp"]].median().loc[START:]
    mg = gdp.groupby("year")[["implied_real", "erp"]].median().loc[START:]
    q = gdp.groupby("year")["erp"].quantile([0.25, 0.75]).unstack().loc[START:]
    last = int(mg.index[-1])
    fig = new_figure(14.5, 8.0)
    title_block(
        fig,
        f"The implied equity premium: {mg['erp'].loc[last]:.1%} over real bonds in {last} (GDP growth), after a low of {mg['erp'].loc[1990:].min():.1%} in {int(mg['erp'].loc[1990:].idxmin())}",
        "Median across markets each year. Implied real return = Gordon model with trailing 30-year growth (of real GDP, or of real dividends); real bond yield = long yield less trailing "
        "five-year inflation. Band: middle half of markets (GDP version).",
        KICKER,
    )
    ax = fig.add_axes((0.07, 0.47, 0.9, 0.3))
    ax.plot(mg.index, mg["implied_real"], color=PALETTE["navy"], lw=2, label="implied real equity return (GDP growth)")
    ax.plot(
        md.index, md["implied_real"], color=PALETTE["navy"], lw=1.2, ls="--", label="implied real equity return (dividend growth)"
    )
    ax.plot(md.index, md["real_yield"], color=PALETTE["teal"], lw=2, label="real bond yield")
    ax.axhline(0, color=PALETTE["ink"], lw=0.7)
    pct(ax)
    ax.legend(loc="upper left", frameon=False, fontsize=8.5, ncol=3)
    ax.set_ylim(-0.15, 0.2)
    ax2 = fig.add_axes((0.07, 0.1, 0.9, 0.3))
    ax2.fill_between(q.index, q[0.25], q[0.75], color=PALETTE["band"], label="middle half of markets")
    ax2.plot(mg.index, mg["erp"], color=PALETTE["brick"], lw=2.2, label="implied premium (GDP growth)")
    ax2.plot(md.index, md["erp"], color=PALETTE["brick"], lw=1.2, ls="--", label="implied premium (dividend growth)")
    ax2.axhline(0, color=PALETTE["ink"], lw=0.7)
    ax2.set_ylim(-0.15, 0.2)
    pct(ax2)
    ax2.legend(loc="lower left", frameon=False, fontsize=8.5, ncol=3)
    caption(
        fig,
        "Years of high inflation make the real bond yield deeply negative and the premium large; the measure is ex ante only in its inputs. Source: JST R6.",
    )
    return fig


def erp_tiles() -> Figure:
    g = _erp("gdp")
    dv = _erp("dividends")
    a = g[g["year"] == 2020].set_index("country")["erp"]
    b = dv[dv["year"] == 2020].set_index("country")["erp"]
    fig = new_figure(14.5, 7.4)
    title_block(
        fig,
        f"The equity premium at the end of 2020: median {a.median():.1%} with GDP growth, {b.median():.1%} with each market's own dividend growth",
        "Implied real equity return (Gordon model) less the real ten-year government yield, end of 2020. The two maps differ only in the growth assumption: "
        "past dividend growth is noisy (Norway, Denmark, Switzerland), GDP growth is steadier.",
        KICKER,
    )
    norm = returns_norm(-0.12, 0.12)
    tiles = {c: v for c, v in R.TILES.items() if c not in ("Canada", "Ireland")}
    for k, (v, lab) in enumerate(((a, "g = trailing 30-year real GDP growth"), (b, "g = trailing 30-year real dividend growth"))):
        ax = fig.add_axes((0.03 + 0.49 * k, 0.2, 0.45, 0.55))
        tile_map(ax, v, tiles, norm=norm, title=lab)
    colorbar(fig, norm, (0.35, 0.11, 0.3, 0.02), "implied equity risk premium over real bonds")
    caption(
        fig,
        "Portugal's 2020 dividend yield in JST R6 is 0.04%, below the 0.1% floor used as a valuation signal, so its premium is not shown. Source: JST R6 (CC BY-NC-SA 4.0).",
    )
    return fig


def predict_scatter() -> Figure:
    d = _d()
    h = 10
    fwd = E.forward_return(_p(), h).stack().rename("y")
    z = pd.concat([fwd, E.log_yield(d)], axis=1).dropna().reset_index()
    z[["y", "x"]] = z[["y", "x"]] - z.groupby("country")[["y", "x"]].transform("mean")
    reg = E.predictive_regression(d, h)
    fig = new_figure(14.5, 7.8)
    title_block(
        fig,
        f"Cheap markets did better over the next decade: slope {reg.slope:.3f} (t = {reg.t_stat:.1f}), yet the dividend yield explains only {reg.r2:.0%} of the variation",
        f"Each dot: one market-year. Log dividend yield against the annualised real log return over the next {h} years, both relative to the market's own average. "
        f"{reg.n:,} overlapping observations in {reg.countries} markets; t-statistic robust to the overlap (Newey-West within market).",
        KICKER,
    )
    ax = fig.add_axes((0.08, 0.1, 0.88, 0.66))
    sc = ax.scatter(z["x"], z["y"], c=z["year"], cmap="viridis", s=9, alpha=0.6)
    xs = np.linspace(z["x"].min(), z["x"].max(), 50)
    ax.plot(xs, reg.slope * xs, color=PALETTE["brick"], lw=2.5)
    ax.axhline(0, color=PALETTE["ink"], lw=0.7)
    ax.axvline(0, color=PALETTE["ink"], lw=0.7)
    pct(ax)
    tidy(
        ax,
        xlabel="log dividend yield, relative to the market's average (right = cheaper)",
        ylabel=f"next {h}-year real return, relative",
    )
    cb = fig.colorbar(sc, ax=ax, fraction=0.025, pad=0.01)
    cb.set_label("year", fontsize=8)
    caption(fig)
    return fig


def predict_horizons() -> Figure:
    regs = [E.predictive_regression(_d(), h) for h in HORIZONS]
    t = pd.DataFrame([r.__dict__ for r in regs]).set_index("horizon")
    fig = new_figure(14.5, 7.2)
    title_block(
        fig,
        f"Predictability by horizon: the dividend yield is significant at every horizon (t from {t['t_stat'].min():.1f} to {t['t_stat'].max():.1f}), the R-squared never above {t['r2'].max():.0%}",
        "Slope of the annualised real return on the log dividend yield, its overlap-robust t-statistic, and the within-market R-squared, pooled over the 16 markets with market fixed effects.",
        KICKER,
    )
    labels = [f"{h}y" for h in t.index]
    for k, (col, lab, fmt) in enumerate(
        (("slope", "slope", "{:.3f}"), ("t_stat", "t-statistic", "{:.1f}"), ("r2", "R-squared", "{:.1%}"))
    ):
        ax = fig.add_axes((0.06 + 0.32 * k, 0.12, 0.27, 0.6))
        ax.bar(labels, t[col], color=[PALETTE["navy"], PALETTE["teal"], PALETTE["gold"]][k])
        for i, v in enumerate(t[col]):
            ax.text(i, v, fmt.format(v), ha="center", va="bottom", fontsize=8)
        if col == "t_stat":
            ax.axhline(1.96, color=PALETTE["brick"], lw=1, ls="--")
            ax.text(-0.45, 1.96, "5% level", ha="left", va="bottom", fontsize=8, color=PALETTE["brick"])
        if col == "r2":
            pct(ax, "y", 0)
        tidy(ax, title=lab, xlabel="horizon")
    caption(
        fig,
        "Stambaugh (1999) bias: the yield is persistent, so small-sample slopes are biased upward; the t-statistics are therefore generous. Source: JST R6.",
    )
    return fig


def ritter() -> Figure:
    t = E.growth_and_returns(_d(), START)
    c1 = t["gdp_growth"].corr(t["equity"])
    c2 = t["gdp_pc_growth"].corr(t["equity"])
    c3 = t["gdp_pc_growth"].corr(t["div_growth"])
    fig = new_figure(14.5, 7.2)
    title_block(
        fig,
        f"Growth does not pay shareholders: across markets, per-capita GDP growth and real equity returns correlate at {c2:+.2f}",
        f"Each dot is a market, {START}-2020, geometric means. Economic growth reaches shareholders only if it raises dividends per existing share; new firms and share issues capture much of it (Ritter 2005).",
        KICKER,
    )
    specs = (
        ("gdp_growth", "equity", f"Total real GDP growth vs equity return (r = {c1:+.2f})"),
        ("gdp_pc_growth", "equity", f"Per-capita growth vs equity return (r = {c2:+.2f})"),
        ("gdp_pc_growth", "div_growth", f"Per-capita growth vs real dividend growth (r = {c3:+.2f})"),
    )
    for k, (x, y, lab) in enumerate(specs):
        ax = fig.add_axes((0.06 + 0.325 * k, 0.12, 0.27, 0.58))
        ax.scatter(t[x], t[y], s=50, color=PALETTE["navy"])
        for c, r in t.iterrows():
            ax.annotate(c, (r[x], r[y]), xytext=(3, 3), textcoords="offset points", fontsize=7)
        b = np.polyfit(t[x], t[y], 1)
        xs = np.linspace(t[x].min(), t[x].max(), 20)
        ax.plot(xs, np.polyval(b, xs), color=PALETTE["brick"], lw=1.5)
        pct(ax, "x", 1)
        pct(ax, "y", 0)
        ax.set_title(lab, fontsize=9.5, loc="left")
    caption(fig, "GDP: Maddison real GDP per capita times population (JST rgdpmad, pop). Source: JST R6.")
    return fig


def drawdown_chart() -> Figure:
    t = E.drawdowns(_p(), "equity", 1870).sort_values("max_drawdown", ascending=False)
    worst = t["max_drawdown"].idxmin()
    fig = new_figure(14.5, 7.8)
    title_block(
        fig,
        f"The deepest falls: {worst} lost {abs(t.loc[worst, 'max_drawdown']):.0%} in real terms; {int(t['still_under'].sum())} markets had still not regained their peak by 2020",
        "Largest peak-to-trough fall of each market's real total-return index since 1870 (bar), with the peak year, the trough year and the year the old peak was regained.",
        KICKER,
    )
    ax = fig.add_axes((0.1, 0.1, 0.5, 0.66))
    y = np.arange(len(t))
    ax.barh(y, t["max_drawdown"], color=np.where(t["still_under"], PALETTE["brick"], PALETTE["navy"]))
    ax.set_yticks(y, t.index)
    pct(ax, "x", 0)
    tidy(ax, xlabel="maximum real drawdown")
    ax2 = fig.add_axes((0.64, 0.1, 0.33, 0.66), sharey=ax)
    for i, (_, r) in enumerate(t.iterrows()):
        end = r["recovered"] if r["recovered"] == r["recovered"] and r["recovered"] is not None else 2020
        ax2.plot(
            [r["peak"], end],
            [i, i],
            color=PALETTE["brick"] if r["still_under"] else PALETTE["navy"],
            lw=4,
            solid_capstyle="round",
        )
        ax2.plot(r["trough"], i, "o", color="white", mec=PALETTE["ink"], ms=5)
        ax2.text(end + 1, i, f"{int(r['years_underwater'])}y{'+' if r['still_under'] else ''}", va="center", fontsize=8)
    ax2.tick_params(labelleft=False)
    ax2.set_xlim(1900, 2032)
    tidy(ax2, title="From peak to recovery (dot: trough)")
    caption(fig, "Red: not yet recovered by 2020. Missing years are held flat. Source: JST R6 (CC BY-NC-SA 4.0).")
    return fig


def underwater_grid() -> Figure:
    u = E.underwater(_p(), "equity", START)[_countries()]
    share = float((u < -0.5).mean().median())
    fig = new_figure(14.5, 11.0)
    title_block(
        fig,
        f"Life under water: the median market spent {share:.0%} of the years since {START} more than half below its previous real peak",
        "Each panel: how far the real total-return index stood below its running peak, year by year, from 1900. The deeper and wider the shape, the longer investors waited.",
        KICKER,
    )
    for k, c in enumerate(u.columns):
        ax = fig.add_axes((0.05 + 0.24 * (k % 4), 0.64 - 0.18 * (k // 4), 0.21, 0.13))
        s = u[c]
        ax.fill_between(s.index, s, 0, color=PALETTE["brick"], alpha=0.75, lw=0)
        ax.set_ylim(-1, 0.02)
        ax.set_xlim(START, 2020)
        ax.set_title(f"{c}  (worst {s.min():.0%})", fontsize=9, loc="left")
        ax.tick_params(labelsize=7)
        pct(ax)
        if k % 4:
            ax.set_yticklabels([])
    caption(fig)
    return fig


def bear_calendar() -> Figure:
    b = E.bear_years(_p(), -0.2).loc[START:, _countries()]
    count = b.sum(axis=1)
    worst = int(count.idxmax())
    total = int(b.sum().sum())
    fig = new_figure(14.5, 8.0)
    title_block(
        fig,
        f"The bear-market calendar: {total} market-years lost more than 20% in real terms; {worst} hit {int(count.max())} of {int(b.loc[worst].notna().sum())} markets at once",
        "A dot for every year in which a market's real total return was -20% or worse. Top: how many markets fell that far in the same year.",
        KICKER,
    )
    ax0 = fig.add_axes((0.1, 0.62, 0.87, 0.14))
    ax0.bar(count.index, count, color=PALETTE["brick"], width=0.8)
    ax0.set_xlim(START - 0.5, 2020.5)
    ax0.tick_params(labelbottom=False)
    tidy(ax0, ylabel="markets")
    ax = fig.add_axes((0.1, 0.1, 0.87, 0.5), sharex=ax0)
    for i, c in enumerate(b.columns):
        yrs = b.index[b[c].fillna(False).astype(bool)]
        ax.scatter(yrs, np.full(len(yrs), i), s=28, color=PALETTE["brick"])
        missing = b.index[b[c].isna()]
        ax.scatter(missing, np.full(len(missing), i), s=4, color=PALETTE["faint"], marker="s")
    ax.set_yticks(np.arange(len(b.columns)), b.columns)
    ax.invert_yaxis()
    caption(fig, "Small grey squares: no data. Source: JST R6 (CC BY-NC-SA 4.0).")
    return fig


def globalisation() -> Figure:
    disp = E.dispersion(_p()).loc[START:]
    rc = E.rolling_correlation(_d(), 25).loc[START:]
    first, last = float(rc.iloc[0]), float(rc.iloc[-1])
    fig = new_figure(14.5, 7.8)
    title_block(
        fig,
        f"Markets move together more than ever: the average correlation of dollar returns rose from {first:.2f} in {int(rc.index[0])} to {last:.2f} in {int(rc.index[-1])}",
        "Top: average pairwise correlation of real US-dollar equity returns over trailing 25-year windows. Bottom: the cross-country spread (standard deviation) of each year's real local returns. "
        "Higher correlation means less protection from spreading money across countries.",
        KICKER,
    )
    ax = fig.add_axes((0.07, 0.47, 0.9, 0.29))
    ax.plot(rc.index, rc, color=PALETTE["navy"], lw=2.4)
    ax.set_xlim(START, 2020)
    ax.set_ylim(0, 1)
    tidy(ax, ylabel="average correlation")
    ax2 = fig.add_axes((0.07, 0.1, 0.9, 0.29), sharex=ax)
    ax2.bar(disp.index, disp, color=PALETTE["teal"], width=0.8)
    ax2.axhline(disp.median(), color=PALETTE["ink"], lw=0.8, ls="--")
    ax2.text(2020, disp.median(), f"median {disp.median():.0%}", ha="right", va="bottom", fontsize=8)
    pct(ax2)
    tidy(ax2, ylabel="cross-country spread")
    caption(fig)
    return fig


def sharpe_chart() -> Figure:
    t = E.sharpe(_p()).sort_values("sharpe")
    fig = new_figure(14.5, 7.4)
    title_block(
        fig,
        f"Reward per unit of risk: Sharpe ratios from {t['sharpe'].min():.2f} ({t['sharpe'].idxmin()}) to {t['sharpe'].max():.2f} ({t['sharpe'].idxmax()}), median {t['sharpe'].median():.2f}",
        "Annual Sharpe ratio of equities: mean real return in excess of bills divided by the volatility of that excess return, each market's full history. Label: mean excess return and volatility.",
        KICKER,
    )
    ax = fig.add_axes((0.1, 0.1, 0.86, 0.66))
    y = np.arange(len(t))
    ax.hlines(y, 0, t["sharpe"], color=PALETTE["faint"], lw=3)
    ax.scatter(t["sharpe"], y, s=80, color=PALETTE["navy"], zorder=3)
    for i, (_, r) in enumerate(t.iterrows()):
        ax.text(r["sharpe"] + 0.008, i, f"{r['mean']:.1%} / {r['vol']:.1%}", va="center", fontsize=8, color=PALETTE["muted"])
    ax.set_yticks(y, t.index)
    ax.set_xlim(0, t["sharpe"].max() * 1.25)
    tidy(ax, xlabel="Sharpe ratio (annual)")
    caption(fig)
    return fig


def windows30() -> Figure:
    roll = R.rolling_real(_p(), "equity", 30)[_countries()]
    order = roll.median().sort_values().index
    allv = roll.stack()
    fig = new_figure(14.5, 7.8)
    title_block(
        fig,
        f"Thirty years is not always enough: 30-year real returns ranged from {allv.min():.1%} to {allv.max():.1%} a year; {float((allv < 0).mean()):.0%} of windows lost money",
        "Every overlapping 30-year window in each market: annualised real return. Box: middle half; line: median; dots: every window.",
        KICKER,
    )
    ax = fig.add_axes((0.1, 0.1, 0.86, 0.66))
    vals = [roll[c].dropna().to_numpy() for c in order]
    ax.boxplot(
        vals,
        vert=False,
        tick_labels=list(order),
        widths=0.6,
        showfliers=False,
        medianprops={"color": PALETTE["brick"], "lw": 2},
        boxprops={"color": PALETTE["navy"]},
    )
    rng = np.random.default_rng(0)
    for i, v in enumerate(vals):
        ax.scatter(v, i + 1 + rng.uniform(-0.18, 0.18, len(v)), s=4, color=PALETTE["navy"], alpha=0.35)
    ax.axvline(0, color=PALETTE["ink"], lw=0.8)
    pct(ax, "x")
    tidy(ax, xlabel="annualised real return over 30 years")
    caption(fig)
    return fig


def price_vs_total() -> Figure:
    tot, pr = _wealth(), _price_index()
    ratio = (tot.iloc[-1] / pr.iloc[-1]).dropna()
    fig = new_figure(14.5, 11.0)
    title_block(
        fig,
        f"Dividends are most of the story: reinvested, they left a median market {ratio.median():,.0f} times richer than price gains alone",
        f"Each panel: one real unit in {START} with dividends reinvested (navy) and from price changes alone (gold), log scale. Label: the ratio of the two by 2020.",
        KICKER,
    )
    for k, c in enumerate(tot.columns):
        ax = fig.add_axes((0.05 + 0.24 * (k % 4), 0.64 - 0.18 * (k // 4), 0.21, 0.13))
        ax.plot(tot.index, tot[c], color=PALETTE["navy"], lw=1.5)
        ax.plot(pr.index, pr[c], color=PALETTE["gold"], lw=1.5)
        ax.set_yscale("log")
        ax.set_ylim(0.001, 5000)
        ax.set_xlim(START, 2020)
        ax.set_title(f"{c}  (x{ratio.get(c, np.nan):,.0f})", fontsize=9, loc="left")
        ax.tick_params(labelsize=7)
        if k % 4:
            ax.set_yticklabels([])
    caption(fig)
    return fig


def erp_decades() -> Figure:
    g = _erp("gdp")
    g = g[g["year"] >= START].assign(decade=lambda x: x["year"] // 10 * 10)
    grp = g.dropna(subset=["erp"]).groupby(["country", "decade"])["erp"]
    t = grp.median().where(grp.count() >= 5).unstack()
    t = t.dropna(axis=1, how="all")
    med = t.median()
    fig = new_figure(14.5, 7.8)
    title_block(
        fig,
        f"The premium by decade: highest in the {int(med.idxmax())}s ({med.max():.1%}), lowest in the {int(med.idxmin())}s ({med.min():.1%}) across markets",
        "Median implied equity risk premium over real bonds (Gordon model, trailing real GDP growth) within each market and decade with at least five years. Negative: bonds promised more than shares. "
        "Blank: no data, or expected inflation above 25% a year (hyperinflations), when a real bond yield has no meaning.",
        KICKER,
    )
    ax = fig.add_axes((0.1, 0.22, 0.87, 0.52))
    norm = returns_norm(-0.1, 0.1)
    m = np.ma.masked_invalid(t.to_numpy(dtype=float))
    ax.imshow(m, cmap=RETURNS_CMAP.with_extremes(bad=PALETTE["band"]), norm=norm, aspect="auto")
    for (i, j), v in np.ndenumerate(t.to_numpy(dtype=float)):
        if np.isfinite(v):
            ax.text(
                j,
                i,
                f"{100 * v:.0f}",
                ha="center",
                va="center",
                fontsize=7.5,
                color="white" if abs(norm(v) - 0.5) > 0.3 else PALETTE["ink"],
            )
    ax.set_xticks(range(t.shape[1]), [f"{c}s" for c in t.columns], fontsize=8)
    ax.set_yticks(range(t.shape[0]), t.index)
    ax.grid(False)
    colorbar(fig, norm, (0.35, 0.115, 0.3, 0.02), "implied premium (cells: % a year)")
    caption(fig)
    return fig


def local_vs_usd_scatter() -> Figure:
    d = _d()
    u = E.usd_real(d)
    pi = R.inflation(d)
    us = d[d["country"] == "USA"].set_index("year")["cpi"].pct_change()
    x = u.assign(infl_gap=np.log1p(pi) - np.log1p(d["year"].map(us)))
    x = x[(x["year"] >= START) & x["country"].isin(_countries()) & (x["country"] != "USA") & ~x["excluded"]]
    g = x.groupby("country").agg(fx=("fx", lambda s: float(np.expm1(np.log1p(s).mean()))), infl=("infl_gap", "mean"))
    g["infl"] = np.expm1(g["infl"])
    c = g["fx"].corr(g["infl"])
    fig = new_figure(14.5, 7.6)
    title_block(
        fig,
        f"Purchasing-power parity in the long run: high-inflation countries' currencies fell against the dollar (correlation {c:.2f})",
        f"Each market {START}-2020: mean annual inflation relative to the USA against the mean annual change of its currency against the dollar. On the dashed line the currency exactly "
        "offsets the inflation gap, so real returns are the same in both currencies. Hyperinflation and currency-reform years left out (ADR 0004).",
        KICKER,
    )
    ax = fig.add_axes((0.08, 0.1, 0.88, 0.66))
    ax.scatter(g["infl"], g["fx"], s=70, color=PALETTE["navy"], zorder=3)
    for cc, r in g.iterrows():
        ax.annotate(cc, (r["infl"], r["fx"]), xytext=(5, 3), textcoords="offset points", fontsize=8.5)
    xs = np.linspace(min(g["infl"].min(), 0), g["infl"].max(), 20)
    ax.plot(xs, 1 / (1 + xs) - 1, color=PALETTE["muted"], ls="--", lw=1.2)
    ax.axhline(0, color=PALETTE["ink"], lw=0.7)
    ax.axvline(0, color=PALETTE["ink"], lw=0.7)
    pct(ax, "x", 0)
    pct(ax, "y", 0)
    tidy(ax, xlabel="inflation minus US inflation, a year", ylabel="currency change against the dollar, a year")
    caption(fig)
    return fig


# ------------------------------------------------------------------ animation


def _race_frame(year: int, w: pd.DataFrame, lo: float, hi: float) -> Figure:
    s = w.loc[year].dropna().sort_values()
    fig = new_figure(10, 6.2)
    title_block(
        fig,
        f"The race since {START}: real dollar wealth from one dollar, {year}",
        "Real total return in US dollars, log scale; bars re-rank every year.",
        KICKER,
    )
    ax = fig.add_axes((0.14, 0.08, 0.8, 0.72))
    cols = [PALETTE["navy"] if c != "USA" else PALETTE["brick"] for c in s.index]
    ax.barh(range(len(s)), np.log10(s.to_numpy()) - lo, left=lo, color=cols)
    ax.set_yticks(range(len(s)), s.index, fontsize=8.5)
    ax.set_xlim(lo, hi)
    ticks = [t for t in (-2, -1, 0, 1, 2, 3, 4) if lo <= t <= hi]
    ax.set_xticks(ticks, [f"{10.0**t:,.2f}".rstrip("0").rstrip(".") for t in ticks])
    ax.axvline(0, color=PALETTE["ink"], lw=0.8)
    for i, v in enumerate(s):
        ax.text(np.log10(v) + 0.03, i, f"{v:,.2f}", va="center", fontsize=7.5)
    return fig


def animate_race(path: str | Path, step: int = 2) -> Path:
    import matplotlib.pyplot as plt
    from PIL import Image

    u = E.usd_real(_d())
    r = u.pivot(index="year", columns="country", values="equity_usd").loc[START:, _countries()]
    have = r.notna().cumsum() > 0
    w = (1 + r.fillna(0)).cumprod().where(have)
    lo, hi = float(np.floor(np.log10(w.min().min()))), float(np.ceil(np.log10(w.max().max())) + 0.3)
    frames = []
    years = list(range(int(w.index[0]), int(w.index[-1]) + 1, step))
    if years[-1] != int(w.index[-1]):
        years.append(int(w.index[-1]))
    for y in years:
        fig = _race_frame(y, w, lo, hi)
        buf = io.BytesIO()
        fig.savefig(buf, dpi=72)
        plt.close(fig)
        buf.seek(0)
        frames.append(Image.open(buf).convert("P", palette=Image.Palette.ADAPTIVE))
    frames += [frames[-1]] * 8
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=160, loop=0, optimize=True)
    return out


def race_still() -> Figure:
    u = E.usd_real(_d())
    r = u.pivot(index="year", columns="country", values="equity_usd").loc[START:, _countries()]
    have = r.notna().cumsum() > 0
    w = (1 + r.fillna(0)).cumprod().where(have)
    lo, hi = float(np.floor(np.log10(w.min().min()))), float(np.ceil(np.log10(w.max().max())) + 0.3)
    return _race_frame(int(w.index[-1]), w, lo, hi)


# ------------------------------------------------------------------ tables


def tables() -> dict[str, pd.DataFrame]:
    p, d = _p(), _d()
    regs = pd.DataFrame([E.predictive_regression(d, h).__dict__ for h in HORIZONS]).set_index("horizon")
    by_country = pd.DataFrame(
        {
            c: {
                "h": c,
                "slope_10y": E.predictive_regression(d, 10, [c]).slope,
                "t_10y": E.predictive_regression(d, 10, [c]).t_stat,
                "r2_10y": E.predictive_regression(d, 10, [c]).r2,
            }
            for c in _countries()
        }
    ).T.drop(columns="h")
    e_g, e_d = _erp("gdp"), _erp("dividends")
    now = pd.DataFrame(
        {
            "dividend_yield": e_g[e_g["year"] == 2020].set_index("country")["dividend_yield"],
            "g_gdp": e_g[e_g["year"] == 2020].set_index("country")["growth"],
            "g_dividends": e_d[e_d["year"] == 2020].set_index("country")["growth"],
            "real_yield": e_g[e_g["year"] == 2020].set_index("country")["real_yield"],
            "erp_gdp": e_g[e_g["year"] == 2020].set_index("country")["erp"],
            "erp_dividends": e_d[e_d["year"] == 2020].set_index("country")["erp"],
        }
    )
    wi = E.world_index(d, START)
    yrs = int(wi.index[-1] - START + 1)
    summary = pd.DataFrame(
        {
            "local_all_years": p[p["year"] >= START].groupby("country")["equity"].apply(R.geometric).reindex(_countries()),
            "local": E.currency_effect(d, START)["local"],
            "usd": E.currency_effect(d, START)["usd"],
            "sharpe": E.sharpe(p)["sharpe"],
            "max_drawdown": E.drawdowns(p)["max_drawdown"],
            "wealth_2020": _wealth().iloc[-1],
        }
    )
    erp_dec = (
        e_g[e_g["year"] >= START]
        .assign(decade=lambda x: x["year"] // 10 * 10)
        .groupby(["country", "decade"])["erp"]
        .median()
        .unstack()
    )
    bear = E.bear_years(p, -0.2).loc[START:, _countries()]
    bear_dec = bear.groupby(bear.index // 10 * 10).sum().T
    return {
        "summary": summary,
        "world": pd.DataFrame(
            {
                k: {"wealth_2020": float(wi[k].iloc[-1]), "annual": _annual(float(wi[k].iloc[-1]), yrs)}
                for k in ("gdp", "equal", "USA")
            }
        ).T,
        "gordon_check": E.gordon_check(d, START),
        "erp_2020": now.dropna(how="all"),
        "erp_by_decade": erp_dec,
        "erp_median_by_year": pd.DataFrame(
            {"gdp": e_g.groupby("year")["erp"].median(), "dividends": e_d.groupby("year")["erp"].median()}
        ).loc[START:],
        "predictability": regs,
        "predictability_by_country": by_country,
        "growth_and_returns": E.growth_and_returns(d, START),
        "sharpe": E.sharpe(p),
        "drawdowns": E.drawdowns(p),
        "currency": E.currency_effect(d, START),
        "bear_years_by_decade": bear_dec,
        "correlation_rolling": E.rolling_correlation(d, 25).to_frame(),
        "dispersion": E.dispersion(p).loc[START:].to_frame("dispersion"),
        "rolling30_range": R.rolling_real(p, "equity", 30)[_countries()].agg(["min", "median", "max"]).T,
    }

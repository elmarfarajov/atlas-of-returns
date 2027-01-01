"""Real returns on four asset classes, and the CFA-style models that explain them.

Nominal total returns in the JST database are annual, in local currency, as fractions. A real
return deflates by that country's consumer-price inflation over the same year:

    r_real = (1 + r_nominal) / (1 + pi) - 1,    pi_t = CPI_t / CPI_{t-1} - 1

The models are the ones a CFA candidate meets in the capital-market-expectations readings:
* arithmetic versus geometric means and the volatility drag, g ~ a - sigma^2 / 2;
* the building-block (Grinold-Kroner) decomposition of equity returns into dividend yield,
  real dividend growth and the change in valuation;
* the same split for housing into rental yield and real house-price growth;
* the probability of a real loss over holding periods of 1 to 30 years ("time diversification").
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

ASSETS = {"equity": "eq_tr", "housing": "housing_tr", "bonds": "bond_tr", "bills": "bill_rate"}
NAMES = {"equity": "Equities", "housing": "Housing", "bonds": "Government bonds", "bills": "Bills"}
WEALTH = {"risky": "risky_tr", "safe": "safe_tr", "wealth": "capital_tr"}

# tile-cartogram positions (column, row): a rough map of the 18 JST countries
TILES: dict[str, tuple[int, int]] = {
    "Canada": (0, 0),
    "USA": (0, 1),
    "Norway": (4, 0),
    "Sweden": (5, 0),
    "Finland": (6, 0),
    "Ireland": (2, 1),
    "UK": (3, 1),
    "Denmark": (5, 1),
    "Belgium": (3, 2),
    "Netherlands": (4, 2),
    "Germany": (5, 2),
    "France": (3, 3),
    "Switzerland": (4, 3),
    "Italy": (5, 3),
    "Portugal": (2, 4),
    "Spain": (3, 4),
    "Japan": (8, 1),
    "Australia": (8, 4),
}


def inflation(d: pd.DataFrame) -> pd.Series:
    """Year-on-year CPI inflation within each country (first year of each country is missing)."""
    return d.groupby("country")["cpi"].pct_change()


def real_panel(d: pd.DataFrame) -> pd.DataFrame:
    """Long panel: country, year, inflation and the real return of each asset and wealth aggregate."""
    out = d[["country", "iso", "year"]].copy()
    out["inflation"] = inflation(d)
    for name, col in {**ASSETS, **WEALTH}.items():
        out[name] = (1 + d[col]) / (1 + out["inflation"]) - 1
        out[f"{name}_nominal"] = d[col]
    # rgdpmad is Maddison real GDP *per capita*; total real GDP = per capita x population
    out["gdp_pc_growth"] = d.groupby("country")["rgdpmad"].pct_change()
    out["gdp_growth"] = (d["rgdpmad"] * d["pop"]).groupby(d["country"]).pct_change()
    out["crisis"] = d["crisisJST"]
    return out.reset_index(drop=True)


def wide(panel: pd.DataFrame, column: str) -> pd.DataFrame:
    """Years x countries for one column."""
    return panel.pivot(index="year", columns="country", values=column)


# ------------------------------------------------------------------ summaries


def geometric(x: pd.Series | np.ndarray) -> float:
    v = np.asarray(x, dtype=np.float64)
    v = v[~np.isnan(v)]
    return float(np.exp(np.log1p(v).mean()) - 1) if v.size else float("nan")


@dataclass(frozen=True)
class Moments:
    years: int
    arithmetic: float
    geometric: float
    vol: float
    drag_model: float  # arithmetic - vol^2 / 2, the CFA approximation to the geometric mean
    worst: float
    best: float
    share_negative: float


def moments(x: pd.Series | np.ndarray) -> Moments:
    v = np.asarray(x, dtype=np.float64)
    v = v[~np.isnan(v)]
    a, s = float(v.mean()), float(v.std(ddof=1))
    return Moments(int(v.size), a, geometric(v), s, a - s**2 / 2, float(np.min(v)), float(np.max(v)), float((v < 0).mean()))


def summary(panel: pd.DataFrame, assets: tuple[str, ...] = tuple(ASSETS), by: str | None = None) -> pd.DataFrame:
    """Pooled moments of real returns, for every asset (and optionally by ``by``)."""
    rows = []
    groups = [(None, panel)] if by is None else list(panel.groupby(by))
    for key, g in groups:
        for a in assets:
            m = moments(g[a])
            row = {"asset": a, **m.__dict__}
            if by is not None:
                row[by] = key
            rows.append(row)
    return pd.DataFrame(rows)


def common_sample(panel: pd.DataFrame, assets: tuple[str, ...] = tuple(ASSETS)) -> pd.DataFrame:
    """Country-years in which every one of ``assets`` has a return (like-for-like comparisons)."""
    return panel.dropna(subset=list(assets))


def decade_table(panel: pd.DataFrame, asset: str, min_years: int = 5) -> pd.DataFrame:
    """Countries x decades: geometric mean real return, where a decade has at least ``min_years``."""
    p = panel.dropna(subset=[asset]).assign(decade=lambda x: (x["year"] // 10) * 10)
    g = p.groupby(["country", "decade"])[asset].agg(["count", geometric])
    g = g[g["count"] >= min_years]["geometric"]
    return g.unstack("decade")


def cumulative_wealth(panel: pd.DataFrame, asset: str, start: int) -> pd.DataFrame:
    """Years x countries: growth of one real unit invested at the start of ``start``."""
    w = wide(panel, asset).loc[start:]
    return (1 + w).cumprod()


# ------------------------------------------------------------------ CFA models


def longest_run(parts: pd.DataFrame, years: pd.Series) -> pd.DataFrame:
    """Rows of ``parts`` in the longest run of consecutive years with every column present.

    Log changes in a valuation ratio telescope only over unbroken years: averaging across a gap
    silently drops the change that happened inside it.
    """
    ok = parts.notna().all(axis=1).to_numpy()
    yrs = years.to_numpy()
    best, start = (0, 0), None
    for i in range(len(ok) + 1):
        inside = i < len(ok) and ok[i] and (start is None or yrs[i] == yrs[i - 1] + 1)
        if i < len(ok) and ok[i] and start is not None and yrs[i] != yrs[i - 1] + 1:
            best = max(best, (i - start, start))
            start = i
            continue
        if inside and start is None:
            start = i
        elif not inside and start is not None:
            best = max(best, (i - start, start))
            start = i if i < len(ok) and ok[i] else None
    n, s = best
    return parts.iloc[s : s + n]


def building_blocks(d: pd.DataFrame) -> pd.DataFrame:
    """Grinold-Kroner split of each country's real equity return, in logs so the parts add up.

    log(1 + r_real) = log(1 + r_nominal) - log(1 + pi), and the real price change splits into
    real dividend growth plus the change in the log price-dividend ratio:

        log(P_t/P_{t-1}) - log(1 + pi_t) = [log(D_t/D_{t-1}) - log(1 + pi_t)] + [log(PD_t) - log(PD_{t-1})]

    The income part is log(1 + r_nominal) - log(1 + capital gain). Averages are per year over the
    years in which every part exists; the four columns then sum exactly to the total.
    """
    rows = []
    for c, g in d.groupby("country"):
        g = g.sort_values("year")
        pi = np.log(g["cpi"] / g["cpi"].shift())
        total = np.log1p(g["eq_tr"]) - pi
        price = np.log1p(g["eq_capgain"])
        income = np.log1p(g["eq_tr"]) - price
        pd_ratio = np.log(1 / g["eq_dp"].where(g["eq_dp"] > 0))  # a zero yield (no dividends paid) has no valuation ratio
        valuation = pd_ratio - pd_ratio.shift()
        growth = price - valuation - pi  # real log dividend growth
        parts = longest_run(pd.DataFrame({"total": total, "income": income, "growth": growth, "valuation": valuation}), g["year"])
        if len(parts) < 20:
            continue
        m = parts.mean()
        rows.append(
            {
                "country": c,
                "years": len(parts),
                "first": int(g["year"].loc[parts.index[0]]),
                "last": int(g["year"].loc[parts.index[-1]]),
                "total": m["total"],
                "income": m["income"],
                "growth": m["growth"],
                "valuation": m["valuation"],
            }
        )
    return pd.DataFrame(rows).set_index("country")


def housing_blocks(d: pd.DataFrame) -> pd.DataFrame:
    """Real housing return split into net rental income and real house-price growth (logs)."""
    rows = []
    for c, g in d.groupby("country"):
        g = g.sort_values("year")
        pi = np.log(g["cpi"] / g["cpi"].shift())
        total = np.log1p(g["housing_tr"]) - pi
        price = np.log1p(g["housing_capgain"]) - pi
        rent = total - price
        parts = pd.DataFrame({"total": total, "rent": rent, "price": price}).dropna()
        if len(parts) < 20:
            continue
        m = parts.mean()
        rows.append({"country": c, "years": len(parts), "total": m["total"], "rent": m["rent"], "price": m["price"]})
    return pd.DataFrame(rows).set_index("country")


def shortfall(panel: pd.DataFrame, asset: str, horizons: tuple[int, ...] = (1, 2, 3, 5, 10, 15, 20, 30)) -> pd.DataFrame:
    """Share of all overlapping country windows of h years with a real loss, and the 5th percentile.

    Windows run over consecutive years with no missing return, within each country.
    """
    rows = []
    w = wide(panel, asset)
    logs = w.apply(np.log1p)
    for h in horizons:
        s = logs.rolling(h, min_periods=h).sum().stack().dropna()
        ann = np.expm1(s / h)
        rows.append(
            {
                "horizon": h,
                "windows": int(s.size),
                "loss": float((s < 0).mean()),
                "p05": float(ann.quantile(0.05)),
                "median": float(ann.median()),
                "p95": float(ann.quantile(0.95)),
            }
        )
    return pd.DataFrame(rows).set_index("horizon")


def rolling_real(panel: pd.DataFrame, asset: str, window: int = 30) -> pd.DataFrame:
    """Years x countries: annualised real return over the trailing ``window`` years."""
    logs = wide(panel, asset).apply(np.log1p)
    return np.expm1(logs.rolling(window, min_periods=window).mean())


def premium(panel: pd.DataFrame, asset: str, over: str = "bills") -> pd.Series:
    """Excess real return of ``asset`` over ``over``, pooled arithmetic mean by country."""
    x = panel[asset] - panel[over]
    return x.groupby(panel["country"]).mean()


def r_minus_g(panel: pd.DataFrame) -> pd.DataFrame:
    """By country: real return on wealth (JST capital_tr), real GDP growth, and the gap."""
    p = panel.dropna(subset=["wealth", "gdp_growth"])
    g = p.groupby("country")
    return pd.DataFrame({"r": g["wealth"].mean(), "g": g["gdp_growth"].mean(), "years": g.size()}).assign(
        gap=lambda x: x["r"] - x["g"]
    )


def pooled_index(panel: pd.DataFrame, asset: str, start: int = 1870, min_countries: int = 5) -> pd.Series:
    """Growth of one real unit in an equal-weighted portfolio of every country with data that year.

    Years with fewer than ``min_countries`` returns earn nothing (the index is held flat), so the
    early years are not driven by one or two markets.
    """
    w = wide(panel, asset).loc[start:]
    mean = w.mean(axis=1).where(w.notna().sum(axis=1) >= min_countries, 0.0)
    return (1 + mean).cumprod()


def extremes(panel: pd.DataFrame, asset: str, n: int = 12, worst: bool = True) -> pd.DataFrame:
    """The ``n`` worst (or best) country-years for ``asset``, with that year's inflation."""
    p = panel.dropna(subset=[asset])
    p = p.nsmallest(n, asset) if worst else p.nlargest(n, asset)
    return p[["country", "year", asset, "inflation"]].reset_index(drop=True)


def correlations(panel: pd.DataFrame, assets: tuple[str, ...] = tuple(ASSETS)) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Pooled correlation of real returns, and the average of within-country correlations."""
    c = common_sample(panel, assets)
    pooled = c[list(assets)].corr()
    frames = [g[list(assets)].corr() for _, g in c.groupby("country") if len(g) >= 30]
    within = pd.concat(frames).groupby(level=0).mean().loc[list(assets), list(assets)]
    return pooled, within

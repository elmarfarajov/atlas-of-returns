"""Chapter 2 models: equities around the world.

* **Common currency.** A real US-dollar return converts the local return at the year's change in
  the exchange rate and deflates by US inflation:
  ``(1 + r_local) * (X_{t-1} / X_t) / (1 + pi_US) - 1``, with X local currency per dollar.
* **Gordon growth (constant-growth dividend discount model).** With D1 = D0 (1 + g),
  P0 = D1 / (r - g), so the implied return is ``r = (D0 / P0)(1 + g) + g``.
* **Implied equity risk premium.** The Gordon real return, with g the trailing 30-year real
  dividend growth, minus a real bond yield (long yield less trailing five-year inflation).
* **Return predictability.** Future h-year real returns regressed on today's log dividend yield,
  with standard errors robust to the overlap of the windows (Newey-West within each country).
* **Growth and returns (Ritter 2005).** Do fast-growing economies give higher stock returns?
* **Drawdowns.** The deepest fall of the real total-return index, and the years to recover.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .returns import geometric, inflation, real_panel, wide

# Dividend yields below 0.1% are hyperinflation artefacts (Germany 1923: 7e-12) or data gaps (Portugal
# 2016-2020: 0.03%); as a *level* they are not a valuation signal. Changes still telescope, so
# dividend growth keeps them.
MIN_YIELD = 0.001
# Dollar returns in hyperinflations and currency reforms mix year-end exchange rates with prices
# from different dates (Germany 1923: +814% real in dollars, 1949: +710%). Such years are left out
# of dollar returns: local inflation above 100% or the currency moving more than threefold.
MAX_INFLATION = 1.0
MAX_FX_MOVE = 3.0
# A real bond yield is meaningless when expected inflation runs above 25% a year.
MAX_EXPECTED_INFLATION = 0.25


def usd_real(d: pd.DataFrame) -> pd.DataFrame:
    """Long panel: country, year, real USD equity return, the currency return against the dollar."""
    d = d.sort_values(["country", "year"])
    us_pi = d[d["country"] == "USA"].set_index("year")["cpi"].pct_change()
    fx = d.groupby("country")["xrusd"].shift() / d["xrusd"] - 1  # gain from the local currency against the dollar
    pi_us = d["year"].map(us_pi)
    out = d[["country", "year"]].copy()
    out["fx"] = fx
    usd = (1 + d["eq_tr"]) * (1 + fx) / (1 + pi_us) - 1
    pi = d.groupby("country")["cpi"].pct_change()
    bad = (pi > MAX_INFLATION) | (np.abs(np.log1p(fx)) > np.log(MAX_FX_MOVE))
    out["excluded"] = bad
    out["equity_usd"] = usd.where(~bad)
    # JST's nominal gdp is in different units per country; Maddison PPP real GDP is comparable
    out["size"] = d["rgdpmad"] * d["pop"]
    return out.reset_index(drop=True)


def dividend_growth(d: pd.DataFrame) -> pd.Series:
    """Real log dividend growth: log(1 + capital gain) + change in log D/P - log(1 + inflation)."""
    d = d.sort_values(["country", "year"])
    dp = d["eq_dp"].where(d["eq_dp"] > 0)
    g = d.groupby("country")
    ldp = np.log(dp)
    out = np.log1p(d["eq_capgain"]) + (ldp - ldp.groupby(d["country"]).shift()) - np.log(d["cpi"] / g["cpi"].shift())
    return out.rename("div_growth")


# ------------------------------------------------------------------ Gordon growth


def gordon_return(dp: float | np.ndarray, g: float | np.ndarray) -> float | np.ndarray:
    """Implied return of the constant-growth model from the trailing yield D0/P0 and growth g."""
    return dp * (1 + g) + g


def gordon_multiple(r: float | np.ndarray, g: float | np.ndarray) -> float | np.ndarray:
    """Price over trailing dividend, P0/D0 = (1 + g) / (r - g); infinite when r <= g."""
    r, g = np.asarray(r, dtype=float), np.asarray(g, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(r > g, (1 + g) / (r - g), np.inf)


def gordon_check(d: pd.DataFrame, start: int = 1900) -> pd.DataFrame:
    """By country since ``start``: mean yield, real dividend growth, Gordon return and the realised return."""
    d = d.sort_values(["country", "year"]).reset_index(drop=True)
    x = d.assign(div_growth=dividend_growth(d), real=real_panel(d)["equity"].to_numpy())
    x = x[x["year"] >= start]
    x = x.dropna(subset=["eq_dp", "div_growth", "real"])
    x = x[x["eq_dp"] > 0]
    rows = []
    for c, g in x.groupby("country"):
        if len(g) < 40:
            continue
        growth = float(np.expm1(g["div_growth"].mean()))
        dp = float(g["eq_dp"].mean())
        rows.append(
            {
                "country": c,
                "years": len(g),
                "dividend_yield": dp,
                "real_div_growth": growth,
                "gordon": float(gordon_return(dp, growth)),
                "realised": geometric(g["real"]),
            }
        )
    return pd.DataFrame(rows).set_index("country").assign(gap=lambda t: t["realised"] - t["gordon"])


def implied_erp(d: pd.DataFrame, growth_window: int = 30, inflation_window: int = 5, growth: str = "dividends") -> pd.DataFrame:
    """Country-years: Gordon real expected return, real bond yield and the implied premium.

    Growth is the trailing ``growth_window``-year real dividend growth (at least two thirds of the
    years present): only information available at the time. With ``growth="gdp"`` the trailing
    real GDP growth is used instead, the CFA "earnings grow with the economy" assumption. Expected inflation is the trailing
    ``inflation_window``-year mean, so the real yield is ``ltrate/100 - expected inflation``.
    """
    d = d.sort_values(["country", "year"]).reset_index(drop=True)
    if growth == "gdp":
        gl = np.log((d["rgdpmad"] * d["pop"]) / (d["rgdpmad"] * d["pop"]).groupby(d["country"]).shift())
    else:
        gl = dividend_growth(d)
    g = gl.groupby(d["country"]).transform(lambda s: s.rolling(growth_window, min_periods=2 * growth_window // 3).mean())
    g_rate = np.expm1(g)
    pi = inflation(d)
    exp_pi = pi.groupby(d["country"]).transform(lambda s: s.rolling(inflation_window, min_periods=inflation_window).mean())
    dp = d["eq_dp"].where(d["eq_dp"] > MIN_YIELD)
    out = d[["country", "year"]].copy()
    out["dividend_yield"] = dp
    out["growth"] = g_rate
    out["implied_real"] = gordon_return(dp, g_rate)
    out["real_yield"] = (d["ltrate"] / 100 - exp_pi).where(exp_pi <= MAX_EXPECTED_INFLATION)
    out["erp"] = out["implied_real"] - out["real_yield"]
    return out


# ------------------------------------------------------------------ predictability


def forward_return(panel: pd.DataFrame, h: int, asset: str = "equity") -> pd.DataFrame:
    """Years x countries: annualised real log return over the next ``h`` years (t+1..t+h)."""
    logs = wide(panel, asset).apply(np.log1p)
    fwd = logs.rolling(h, min_periods=h).sum().shift(-h) / h
    return fwd


def _newey_west_panel(X: np.ndarray, e: np.ndarray, groups: np.ndarray, lags: int) -> np.ndarray:
    """OLS covariance robust to heteroskedasticity and autocorrelation up to ``lags`` within each group."""
    xtx_inv = np.linalg.inv(X.T @ X)
    S = np.zeros((X.shape[1], X.shape[1]))
    for gr in np.unique(groups):
        m = groups == gr
        u = X[m] * e[m, None]
        S += u.T @ u
        for lag in range(1, lags + 1):
            w = 1 - lag / (lags + 1)
            if lag >= len(u):
                break
            gamma = u[lag:].T @ u[:-lag]
            S += w * (gamma + gamma.T)
    cov: np.ndarray = xtx_inv @ S @ xtx_inv
    return cov


@dataclass(frozen=True)
class Regression:
    horizon: int
    n: int
    countries: int
    slope: float
    t_stat: float
    r2: float


def log_yield(d: pd.DataFrame) -> pd.Series:
    """Stacked (year, country) log dividend yield, yields at or below MIN_YIELD dropped."""
    dp = d.pivot(index="year", columns="country", values="eq_dp")
    return np.log(dp.where(dp > MIN_YIELD)).stack().rename("x")


def predictive_regression(d: pd.DataFrame, h: int, countries: list[str] | None = None) -> Regression:
    """Pooled OLS of the next-h-year annualised real log return on log(D/P), country fixed effects.

    Both sides are demeaned within country, so the slope uses only time variation in each market.
    """
    panel = real_panel(d)
    fwd = forward_return(panel, h).stack().rename("y")
    z = pd.concat([fwd, log_yield(d)], axis=1).dropna().reset_index()
    if countries is not None:
        z = z[z["country"].isin(countries)]
    z = z.sort_values(["country", "year"])
    z[["y", "x"]] = z[["y", "x"]] - z.groupby("country")[["y", "x"]].transform("mean")
    X = np.column_stack([z["x"].to_numpy()])
    y = z["y"].to_numpy()
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ beta
    cov = _newey_west_panel(X, e, z["country"].to_numpy(), max(h - 1, 0) + 1)
    r2 = 1 - float(e @ e) / float(y @ y)
    return Regression(h, len(z), int(z["country"].nunique()), float(beta[0]), float(beta[0] / np.sqrt(cov[0, 0])), r2)


# ------------------------------------------------------------------ growth, risk, drawdowns


def growth_and_returns(d: pd.DataFrame, start: int = 1900) -> pd.DataFrame:
    """By country since ``start``: real GDP growth, per-capita growth, real equity return and dividend growth."""
    d = d.sort_values(["country", "year"]).reset_index(drop=True)
    p = real_panel(d).assign(div_growth=dividend_growth(d).to_numpy())
    p = p[p["year"] >= start]
    g = p.groupby("country")
    out = pd.DataFrame(
        {
            "gdp_growth": g["gdp_growth"].apply(geometric),
            "gdp_pc_growth": g["gdp_pc_growth"].apply(geometric),
            "equity": g["equity"].apply(geometric),
            "div_growth": g["div_growth"].apply(lambda s: float(np.expm1(s.mean()))),
        }
    )
    return out.dropna(subset=["equity"])


def sharpe(panel: pd.DataFrame, asset: str = "equity", over: str = "bills") -> pd.DataFrame:
    x = (panel[asset] - panel[over]).groupby(panel["country"])
    t = pd.DataFrame({"mean": x.mean(), "vol": x.std(), "years": x.count()}).dropna()
    return t.assign(sharpe=t["mean"] / t["vol"])


def wealth_index(panel: pd.DataFrame, asset: str = "equity", start: int = 1900) -> pd.DataFrame:
    """Years x countries: real total-return index from ``start``; a missing year is held flat."""
    w = wide(panel, asset).loc[start:]
    have = w.notna().cumsum() > 0
    return (1 + w.fillna(0)).cumprod().where(have)


def drawdowns(panel: pd.DataFrame, asset: str = "equity", start: int = 1870) -> pd.DataFrame:
    """By country: the deepest peak-to-trough fall of the real index and the years to regain the peak."""
    idx = wealth_index(panel, asset, start)
    rows = []
    for c in idx.columns:
        s = idx[c].dropna()
        if s.empty:
            continue
        s = pd.concat([pd.Series([1.0], index=[s.index[0] - 1]), s])
        peak = s.cummax()
        dd = s / peak - 1
        trough = int(dd.idxmin())
        peak_year = int(s.loc[:trough].idxmax())
        after = s.loc[trough:]
        back = after[after >= s.loc[peak_year]]
        rec = int(back.index[0]) if len(back) else None
        rows.append(
            {
                "country": c,
                "max_drawdown": float(dd.min()),
                "peak": peak_year,
                "trough": trough,
                "recovered": rec,
                "years_underwater": (rec - peak_year) if rec else int(s.index[-1]) - peak_year,
                "still_under": rec is None,
            }
        )
    return pd.DataFrame(rows).set_index("country").sort_values("max_drawdown")


def underwater(panel: pd.DataFrame, asset: str = "equity", start: int = 1870) -> pd.DataFrame:
    idx = wealth_index(panel, asset, start)
    return idx / idx.cummax() - 1


def world_index(d: pd.DataFrame, start: int = 1900, min_countries: int = 8) -> pd.DataFrame:
    """Real USD world equity index, equal-weighted and weighted by last year's real GDP (PPP)."""
    u = usd_real(d)
    r = u.pivot(index="year", columns="country", values="equity_usd").loc[start:]
    w = u.pivot(index="year", columns="country", values="size").shift().loc[start:]
    w = w.where(r.notna())
    ok = r.notna().sum(axis=1) >= min_countries
    ew = r.mean(axis=1).where(ok, 0.0)
    gw = ((r * w).sum(axis=1) / w.sum(axis=1)).where(ok, 0.0)
    usa = r["USA"].fillna(0)
    return pd.DataFrame(
        {"equal": (1 + ew).cumprod(), "gdp": (1 + gw).cumprod(), "USA": (1 + usa).cumprod(), "n": r.notna().sum(axis=1)}
    )


def dispersion(panel: pd.DataFrame, asset: str = "equity", min_countries: int = 8) -> pd.Series:
    """Cross-country standard deviation of the year's real returns."""
    w = wide(panel, asset)
    return w.std(axis=1).where(w.notna().sum(axis=1) >= min_countries)


def rolling_correlation(d: pd.DataFrame, window: int = 25) -> pd.Series:
    """Average pairwise correlation of real USD equity returns over trailing windows."""
    r = usd_real(d).pivot(index="year", columns="country", values="equity_usd").dropna(axis=1, how="all")
    out = {}
    for end in r.index[window - 1 :]:
        x = r.loc[end - window + 1 : end].dropna(axis=1, thresh=int(0.8 * window))
        if x.shape[1] < 5:
            continue
        c = x.corr().to_numpy()
        out[end] = float(c[np.triu_indices_from(c, 1)].mean())
    return pd.Series(out, name="correlation")


def bear_years(panel: pd.DataFrame, threshold: float = -0.2, asset: str = "equity") -> pd.DataFrame:
    """Years x countries: True where the real return was at or below ``threshold``."""
    w = wide(panel, asset)
    return (w <= threshold).where(w.notna())


def currency_effect(d: pd.DataFrame, start: int = 1900) -> pd.DataFrame:
    """By country since ``start``: geometric real return in local currency and in dollars."""
    p = real_panel(d)
    u = usd_real(d)
    x = p[["country", "year", "equity"]].merge(u[["country", "year", "equity_usd", "fx"]], on=["country", "year"])
    x = x[x["year"] >= start].dropna(subset=["equity", "equity_usd"])
    g = x.groupby("country")
    t = pd.DataFrame({"local": g["equity"].apply(geometric), "usd": g["equity_usd"].apply(geometric), "years": g.size()})
    return t.assign(difference=t["usd"] - t["local"])

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from atlas import equities as E
from atlas import returns as R


def test_gordon_return_and_multiple_are_inverse() -> None:
    r = E.gordon_return(0.04, 0.02)
    assert r == pytest.approx(0.04 * 1.02 + 0.02)
    # price over trailing dividend at that return gives back the yield
    assert 1 / E.gordon_multiple(r, 0.02) == pytest.approx(0.04)
    assert np.isinf(E.gordon_multiple(0.02, 0.03))


def test_dividend_growth_matches_dividend_levels(jst_frame: pd.DataFrame) -> None:
    d = jst_frame.sort_values(["country", "year"]).reset_index(drop=True)
    g = E.dividend_growth(d)
    a = d[d["country"] == "Alpha"].reset_index(drop=True)
    price = (1 + a["eq_capgain"]).cumprod()
    div = a["eq_dp"] * price
    want = np.log(div[5] / div[4]) - np.log(a.loc[5, "cpi"] / a.loc[4, "cpi"])
    assert g[d["country"] == "Alpha"].reset_index(drop=True)[5] == pytest.approx(want)


def test_usd_real_equals_local_for_usa(jst_frame: pd.DataFrame) -> None:
    d = jst_frame.copy()
    d.loc[d["country"] == "Alpha", "country"] = "USA"
    m = E.usd_real(d).merge(R.real_panel(d), on=["country", "year"]).query("country == 'USA'").dropna(subset=["equity"])
    assert np.allclose(m["equity_usd"], m["equity"])


def test_usd_real_drops_currency_reforms(jst_frame: pd.DataFrame) -> None:
    d = jst_frame.copy()
    d.loc[d["country"] == "Alpha", "country"] = "USA"
    d.loc[(d["country"] == "Beta") & (d["year"] >= 1950), "xrusd"] = 10.0  # tenfold devaluation in 1950
    u = E.usd_real(d)
    row = u[(u["country"] == "Beta") & (u["year"] == 1950)]
    assert bool(row["excluded"].iloc[0]) and row["equity_usd"].isna().all()


def test_gordon_check_gap_is_realised_minus_gordon(jst_frame: pd.DataFrame) -> None:
    t = E.gordon_check(jst_frame, 1900)
    assert len(t) == 3
    assert np.allclose(t["gap"], t["realised"] - t["gordon"])


def test_implied_erp(jst_frame: pd.DataFrame) -> None:
    for growth in ("dividends", "gdp"):
        e = E.implied_erp(jst_frame, growth=growth)
        ok = e.dropna()
        assert len(ok) > 100
        assert np.allclose(ok["erp"], ok["implied_real"] - ok["real_yield"])


def test_newey_west_reduces_to_white_without_lags() -> None:
    rng = np.random.default_rng(0)
    X = rng.normal(size=(200, 1))
    e = rng.normal(size=200)
    cov = E._newey_west_panel(X, e, np.zeros(200), 0)
    white = np.linalg.inv(X.T @ X) @ (X * e[:, None]).T @ (X * e[:, None]) @ np.linalg.inv(X.T @ X)
    assert np.allclose(cov, white)


def test_predictive_regression_recovers_a_planted_slope(jst_frame: pd.DataFrame) -> None:
    d = jst_frame.sort_values(["country", "year"]).reset_index(drop=True).copy()
    rng = np.random.default_rng(3)
    # plant: next year's equity return rises 0.5 with this year's log yield
    d["eq_dp"] = np.exp(rng.normal(np.log(0.04), 0.3, len(d)))
    nxt = 0.5 * (np.log(d["eq_dp"]) - np.log(0.04))
    shifted = nxt.groupby(d["country"]).shift()
    infl = d.groupby("country")["cpi"].pct_change()
    d["eq_tr"] = (1 + infl.fillna(0)) * np.exp(shifted.fillna(0) + rng.normal(0, 0.01, len(d))) - 1
    reg = E.predictive_regression(d, 1)
    assert reg.slope == pytest.approx(0.5, abs=0.05)
    assert reg.t_stat > 10


def test_growth_sharpe_drawdowns_world(jst_frame: pd.DataFrame) -> None:
    p = R.real_panel(jst_frame)
    assert set(E.growth_and_returns(jst_frame, 1900).columns) == {"gdp_growth", "gdp_pc_growth", "equity", "div_growth"}
    s = E.sharpe(p)
    assert np.allclose(s["sharpe"], s["mean"] / s["vol"])
    dd = E.drawdowns(p, "equity", 1900)
    assert (dd["max_drawdown"] <= 0).all() and (dd["max_drawdown"] > -1).all()
    u = E.underwater(p, "equity", 1900)
    assert (u.fillna(0) <= 1e-12).all().all()
    w = E.world_index(jst_frame.assign(country=jst_frame["country"].replace({"Alpha": "USA"})), 1900, min_countries=2)
    assert {"equal", "gdp", "USA", "n"} <= set(w.columns)


def test_drawdown_of_a_known_path() -> None:
    panel = pd.DataFrame({"country": "X", "year": [2000, 2001, 2002, 2003], "equity": [0.0, -0.5, 0.5, 0.5]})
    dd = E.drawdowns(panel, "equity", 2000).loc["X"]
    assert dd["max_drawdown"] == pytest.approx(-0.5)
    # the index starts at 1 the year before the first return, so the peak is that starting point
    assert dd["peak"] == 1999 and dd["trough"] == 2001 and dd["recovered"] == 2003


def test_dispersion_correlation_bears_currency(jst_frame: pd.DataFrame) -> None:
    p = R.real_panel(jst_frame)
    assert E.dispersion(p, min_countries=3).dropna().gt(0).all()
    d = jst_frame.assign(country=jst_frame["country"].replace({"Alpha": "USA"}))
    assert E.rolling_correlation(d, 25).empty  # fewer than five markets
    b = E.bear_years(p, -0.2)
    assert b.stack().dropna().isin([True, False]).all()
    c = E.currency_effect(d, 1900)
    assert c.loc["USA", "difference"] == pytest.approx(0, abs=1e-12)

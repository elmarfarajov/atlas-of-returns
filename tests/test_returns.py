from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from atlas import returns as R


@pytest.fixture()
def panel(jst_frame: pd.DataFrame) -> pd.DataFrame:
    return R.real_panel(jst_frame)


def test_real_return_deflates_by_cpi(jst_frame: pd.DataFrame, panel: pd.DataFrame) -> None:
    g = jst_frame[jst_frame["country"] == "Alpha"].reset_index(drop=True)
    want = (1 + g.loc[5, "bond_tr"]) / (g.loc[5, "cpi"] / g.loc[4, "cpi"]) - 1
    got = panel[(panel["country"] == "Alpha")].reset_index(drop=True).loc[5, "bonds"]
    assert got == pytest.approx(want, abs=1e-14)


def test_first_year_of_each_country_has_no_real_return(panel: pd.DataFrame) -> None:
    first = panel.groupby("country").head(1)
    assert first["equity"].isna().all()


def test_geometric_mean_and_moments() -> None:
    x = np.array([0.1, -0.1, np.nan])
    assert R.geometric(x) == pytest.approx(np.sqrt(1.1 * 0.9) - 1)
    m = R.moments(x)
    assert m.years == 2 and m.share_negative == 0.5 and m.worst == -0.1
    assert m.drag_model == pytest.approx(0.0 - np.std([0.1, -0.1], ddof=1) ** 2 / 2)
    assert np.isnan(R.geometric(np.array([np.nan])))


def test_summary_by_country(panel: pd.DataFrame) -> None:
    s = R.summary(panel, ("equity",), by="country")
    assert set(s["country"]) == {"Alpha", "Beta", "Gamma"}


def test_building_blocks_sum_exactly(jst_frame: pd.DataFrame) -> None:
    b = R.building_blocks(jst_frame)
    assert np.allclose(b["income"] + b["growth"] + b["valuation"], b["total"], atol=1e-14)
    assert (b["years"] == 79).all()


def test_building_blocks_treat_zero_yield_as_missing(jst_frame: pd.DataFrame) -> None:
    d = jst_frame.copy()
    d.loc[(d["country"] == "Alpha") & (d["year"] == 1950), "eq_dp"] = 0.0
    b = R.building_blocks(d)
    assert np.isfinite(b.loc["Alpha", ["income", "growth", "valuation"]].to_numpy(dtype=float)).all()
    assert b.loc["Alpha", "years"] < 79


def test_longest_run_respects_year_gaps() -> None:
    parts = pd.DataFrame({"x": [1.0, 1, 1, 1, np.nan, 1]})
    years = pd.Series([1, 2, 3, 6, 7, 8])
    assert list(R.longest_run(parts, years).index) == [0, 1, 2]


def test_housing_blocks(jst_frame: pd.DataFrame) -> None:
    b = R.housing_blocks(jst_frame)
    assert np.allclose(b["rent"] + b["price"], b["total"])


def test_shortfall_is_monotone_in_windows(panel: pd.DataFrame) -> None:
    s = R.shortfall(panel, "equity", (1, 10))
    assert s.loc[1, "windows"] > s.loc[10, "windows"]
    assert s.loc[10, "p05"] < s.loc[10, "median"] < s.loc[10, "p95"]


def test_decades_wealth_premium_and_pooled(panel: pd.DataFrame) -> None:
    t = R.decade_table(panel, "equity")
    assert 1900 in t.columns and t.shape[0] == 3
    w = R.cumulative_wealth(panel, "bills", 1901)
    assert w.iloc[0].equals(1 + R.wide(panel, "bills").loc[1901])
    assert R.premium(panel, "equity").shape == (3,)
    idx = R.pooled_index(panel, "equity", min_countries=4)
    assert (idx == 1).all()  # only three countries: held flat


def test_r_minus_g_extremes_correlations(panel: pd.DataFrame) -> None:
    rg = R.r_minus_g(panel)
    assert np.allclose(rg["gap"], rg["r"] - rg["g"])
    worst = R.extremes(panel, "equity", n=3)
    assert worst["equity"].is_monotonic_increasing
    pooled, within = R.correlations(panel)
    assert np.allclose(np.diag(pooled), 1) and np.allclose(np.diag(within), 1)
    assert R.rolling_real(panel, "housing", 30).notna().any().all()

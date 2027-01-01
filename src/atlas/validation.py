"""Checks that the numbers behind the charts are what they claim to be.

Model checks run on synthetic data and always run. Data checks need the licensed JST file and
report SKIP without it.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import pandas as pd

from . import data
from . import equities as E
from . import returns as R

MIN_COUNTRIES = 16  # JST R6 has return series for 16 of its 18 countries


@dataclass(frozen=True)
class Check:
    name: str
    status: str  # PASS, FAIL or SKIP
    detail: str


def _synthetic(seed: int = 7, years: int = 60) -> pd.DataFrame:
    """A small JST-format panel whose returns obey the database identities exactly."""
    rng = np.random.default_rng(seed)
    rows = []
    for c in ("Alpha", "Beta", "Gamma"):
        cpi, dp = 1.0, 0.04
        for t, y in enumerate(range(1900, 1900 + years)):
            pi = rng.normal(0.02, 0.03)
            cpi = cpi * (1 + pi) if t else cpi
            cap = rng.normal(0.05, 0.18)
            new_dp = float(np.clip(dp * np.exp(rng.normal(0, 0.1)), 0.01, 0.1))
            div = new_dp * (1 + cap)
            hcap, hrent = rng.normal(0.03, 0.07), 0.045
            rows.append(
                {
                    "country": c,
                    "iso": c[:3].upper(),
                    "year": y,
                    "cpi": cpi,
                    "rgdpmad": 1000 * 1.02**t,
                    "pop": 10_000.0,
                    "gdp": 1000 * 1.02**t * cpi,
                    "stir": 3.0,
                    "ltrate": 4.0,
                    "hpnom": 100 * 1.03**t,
                    "debtgdp": 0.5,
                    "xrusd": 1.0,
                    "tloans": 500 * 1.03**t,
                    "crisisJST": 0,
                    "eq_tr": cap + div,
                    "eq_capgain": cap,
                    "eq_dp": new_dp,
                    "eq_div_rtn": div,
                    "housing_tr": hcap + hrent,
                    "housing_capgain": hcap,
                    "housing_rent_rtn": hrent,
                    "housing_rent_yd": hrent,
                    "bond_tr": rng.normal(0.04, 0.08),
                    "bill_rate": rng.normal(0.03, 0.02),
                    "capital_tr": rng.normal(0.06, 0.08),
                    "risky_tr": rng.normal(0.07, 0.1),
                    "safe_tr": rng.normal(0.035, 0.05),
                }
            )
            dp = new_dp
    return pd.DataFrame(rows)


def _deflation() -> Check:
    d = _synthetic()
    p = R.real_panel(d)
    brute = []
    for _, g in d.groupby("country"):
        cpi = g["cpi"].to_numpy()
        for i in range(len(g)):
            brute.append(np.nan if i == 0 else (1 + g["eq_tr"].iloc[i]) * cpi[i - 1] / cpi[i] - 1)
    err = float(np.nanmax(np.abs(p["equity"].to_numpy() - np.array(brute))))
    return Check("real returns match a brute-force CPI deflation", "PASS" if err < 1e-12 else "FAIL", f"max error {err:.1e}")


def _blocks_sum() -> Check:
    b = R.building_blocks(_synthetic())
    err = float((b["income"] + b["growth"] + b["valuation"] - b["total"]).abs().max())
    return Check(
        "equity building blocks sum to the total", "PASS" if err < 1e-12 else "FAIL", f"{len(b)} countries, max error {err:.1e}"
    )


def _housing_sum() -> Check:
    b = R.housing_blocks(_synthetic())
    err = float((b["rent"] + b["price"] - b["total"]).abs().max())
    return Check("housing rent + price sum to the total", "PASS" if err < 1e-12 else "FAIL", f"max error {err:.1e}")


def _longest_run() -> Check:
    parts = pd.DataFrame({"x": [1, 1, np.nan, 1, 1, 1, 1, 1]})
    years = pd.Series([1, 2, 3, 4, 5, 6, 8, 9])
    got = list(R.longest_run(parts, years).index)
    return Check("longest run breaks at gaps in data and in years", "PASS" if got == [3, 4, 5] else "FAIL", f"rows {got}")


def _drag() -> Check:
    rng = np.random.default_rng(1)
    x = np.expm1(rng.normal(0.05, 0.15, 200_000))
    m = R.moments(x)
    err = abs(m.drag_model - m.geometric)
    return Check(
        "volatility drag a - s^2/2 approximates the geometric mean",
        "PASS" if err < 0.005 else "FAIL",
        f"gap {err:.4f} at vol {m.vol:.2f}",
    )


def _shortfall() -> Check:
    p = R.real_panel(_synthetic())
    got = float(R.shortfall(p, "equity", (5,))["loss"].iloc[0])
    losses = total = 0
    for _, g in p.groupby("country"):
        r = g["equity"].to_numpy()
        for i in range(len(r) - 4):
            w = r[i : i + 5]
            if np.isnan(w).any():
                continue
            total += 1
            losses += int(np.prod(1 + w) < 1)
    want = losses / total
    return Check(
        "shortfall odds match a loop over windows", "PASS" if abs(got - want) < 1e-12 else "FAIL", f"{got:.4f} vs {want:.4f}"
    )


def _gordon_inverse() -> Check:
    r = E.gordon_return(0.035, 0.015)
    back = 1 / float(E.gordon_multiple(r, 0.015))
    return Check(
        "Gordon return and price multiple invert each other", "PASS" if abs(back - 0.035) < 1e-12 else "FAIL", f"D/P {back:.6f}"
    )


def _planted_slope() -> Check:
    d = _synthetic(seed=5, years=80).sort_values(["country", "year"]).reset_index(drop=True)
    rng = np.random.default_rng(9)
    d["eq_dp"] = np.exp(rng.normal(np.log(0.04), 0.3, len(d)))
    signal = (0.5 * (np.log(d["eq_dp"]) - np.log(0.04))).groupby(d["country"]).shift().fillna(0)
    infl = d.groupby("country")["cpi"].pct_change().fillna(0)
    d["eq_tr"] = (1 + infl) * np.exp(signal + rng.normal(0, 0.01, len(d))) - 1
    reg = E.predictive_regression(d, 1)
    ok = abs(reg.slope - 0.5) < 0.05
    return Check(
        "predictive regression recovers a planted slope of 0.5",
        "PASS" if ok else "FAIL",
        f"slope {reg.slope:.3f}, t {reg.t_stat:.0f}",
    )


def _drawdown_path() -> Check:
    panel = pd.DataFrame({"country": "X", "year": [2000, 2001, 2002, 2003], "equity": [0.0, -0.5, 0.5, 0.5]})
    dd = E.drawdowns(panel, "equity", 2000).loc["X"]
    ok = abs(dd["max_drawdown"] + 0.5) < 1e-12 and dd["recovered"] == 2003
    return Check(
        "drawdown and recovery of a known path",
        "PASS" if ok else "FAIL",
        f"{dd['max_drawdown']:.2f}, recovered {dd['recovered']}",
    )


def _jst_checks() -> list[Check]:
    if not data.available([data.JST_FILE]):
        return [
            Check(n, "SKIP", "needs the JST file (atlas data fetch)")
            for n in ("JST housing identity", "JST equity identity", "JST coverage", "JST dollar returns for the USA")
        ]
    d = data.jst()
    h = (d["housing_tr"] - d["housing_capgain"] - d["housing_rent_rtn"]).abs().dropna()
    e = (d["eq_tr"] - d["eq_capgain"] - d["eq_div_rtn"]).abs().dropna()
    p = R.real_panel(d)
    n = p.dropna(subset=list(R.ASSETS), how="all")["country"].nunique()
    return [
        Check(
            "JST housing identity tr = capgain + rent",
            "PASS" if h.max() < 1e-6 else "FAIL",
            f"max gap {h.max():.1e} over {len(h):,} rows",
        ),
        # the source series are spliced from several historical datasets; report, do not fail
        Check(
            "JST equity identity tr = capgain + dividend",
            "PASS" if (e > 0.01).mean() < 0.1 else "FAIL",
            f"{int((e > 0.01).sum())} of {len(e):,} rows differ by more than 1 pp (median {e.median():.1e})",
        ),
        Check("JST coverage", "PASS" if n >= MIN_COUNTRIES else "FAIL", f"{n} countries with at least one return series"),
        _usd_check(d),
    ]


def _usd_check(d: pd.DataFrame) -> Check:
    m = (
        E.usd_real(d)
        .merge(R.real_panel(d), on=["country", "year"])
        .query("country == 'USA'")
        .dropna(subset=["equity", "equity_usd"])
    )
    if m.empty:
        return Check("JST dollar returns for the USA equal local real returns", "SKIP", "no USA rows")
    err = float((m["equity_usd"] - m["equity"]).abs().max())
    excluded = int(E.usd_real(d)["excluded"].sum())
    return Check(
        "JST dollar returns for the USA equal local real returns",
        "PASS" if err < 1e-12 else "FAIL",
        f"max gap {err:.1e}; {excluded} hyperinflation/currency-reform country-years left out of dollar returns",
    )


MODEL_CHECKS: list[Callable[[], Check]] = [
    _deflation,
    _blocks_sum,
    _housing_sum,
    _longest_run,
    _drag,
    _shortfall,
    _gordon_inverse,
    _planted_slope,
    _drawdown_path,
]


def run(fast: bool = False) -> list[Check]:
    out = [f() for f in MODEL_CHECKS]
    return out + _jst_checks()

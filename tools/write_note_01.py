"""Write chapter 1's note with every table computed from the data (run after `atlas data fetch`)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from atlas import returns as R
from atlas.gallery import day01

t = day01.tables()
p = day01._p()
PCT = {"arithmetic", "geometric", "vol", "drag_model", "worst", "best", "share_negative"}


def fmt(df: pd.DataFrame, pct: set[str] | None = None, digits: int = 1, index: bool = True) -> str:
    d = df.copy()
    for c in d.columns:
        if pct is None or c in pct:
            if pd.api.types.is_float_dtype(d[c]):
                d[c] = d[c].map(lambda v: "" if pd.isna(v) else f"{100 * v:.{digits}f}%")
    d = d.rename(index=lambda x: R.NAMES.get(x, x) if isinstance(x, str) else x)
    return d.to_markdown(index=index)


def moments_table(df: pd.DataFrame) -> str:
    return fmt(df[["years", "arithmetic", "geometric", "vol", "drag_model", "worst", "best", "share_negative"]], PCT)


def extremes_table(df: pd.DataFrame, col: str) -> str:
    d = df.copy()
    d[col] = d[col].map(lambda v: f"{100 * v:.1f}%")
    d["inflation"] = d["inflation"].map(lambda v: f"{v:.2e}" if abs(v) >= 10 else f"{100 * v:.1f}%")
    return d.to_markdown(index=False)


bb, hb = t["building_blocks"], t["housing_blocks"]
s_eq, s_h, s_b = t["shortfall_equity"], t["shortfall_housing"], t["shortfall_bonds"]
rg = t["r_minus_g"]
drag = t["drag_by_country"]
clean = drag[drag["worst"] > -0.9]
dec = t["decades_equity"].mean()

text = f"""# Chapter 1: The rate of return on everything

*Atlas of Returns, v0.1.0. Data: Jordà-Schularick-Taylor Macrohistory Database, Release 6
(CC BY-NC-SA 4.0). Every number below is computed by `tools/write_note_01.py`; the charts are in
[GALLERY.md](../GALLERY.md).*

## 1. The question

What has a unit of purchasing power earned, in each of the four assets a household can own, over
150 years and across 16 countries? The chapter follows Jordà, Knoll, Kuvshinov, Schularick and
Taylor (2019), who first put housing next to equities, bonds and bills on a comparable footing,
and adds the models a CFA candidate uses to read such numbers: arithmetic and geometric means and
the volatility drag, the Grinold-Kroner building blocks, a rent-and-price split for housing, and
the odds of a real loss as the holding period lengthens.

## 2. Data and conventions

* **Returns.** Annual nominal total returns in local currency: `eq_tr` (equities), `housing_tr`
  (housing, net of costs), `bond_tr` (long government bonds) and `bill_rate` (short bills).
* **Real returns.** r_real = (1 + r_nominal) / (1 + π) − 1, with π the change in that country's CPI
  over the same year ([ADR 0002](../adr/0002-real-return-conventions.md)). The first year of each
  country is lost to the CPI change.
* **Coverage.** The database has 18 countries; Canada and Ireland have no return series in Release
  6, so the atlas has 16. Pooled statistics weight every country-year equally.
* **Common sample.** Comparisons across assets use the {len(R.common_sample(p)):,} country-years in
  which all four returns exist.

**Table 1. Coverage: years with a real return (first-last year)**

{t["coverage"].to_markdown()}

## 3. The headline: four assets, 150 years

**Table 2. Annual real returns, all country-years with data**

{moments_table(t["summary_all"])}

**Table 3. Annual real returns, common sample**

{moments_table(t["summary_common"])}

On the common sample housing returned {t["summary_common"].loc["housing", "arithmetic"]:.1%} a year
against {t["summary_common"].loc["equity", "arithmetic"]:.1%} for equities, with less than half the
volatility ({t["summary_common"].loc["housing", "vol"]:.1%} against
{t["summary_common"].loc["equity", "vol"]:.1%}). Safe assets barely kept up with inflation: bills
earned a geometric {t["summary_all"].loc["bills", "geometric"]:.1%} a year.

**Table 4. The JST aggregates: risky, safe and total wealth**

{moments_table(t["wealth"])}

**Table 5. Geometric mean real return by country**

{fmt(t["by_country"])}

German bonds and bills show the 1923 hyperinflation: a mark-denominated claim lost everything.

## 4. Decades

**Table 6. Equities: geometric mean real return by decade (decades with five or more years)**

{fmt(t["decades_equity"], digits=0)}

Averaged across countries, the best decade for equities was the {int(dec.idxmax())}s ({dec.max():.1%}
a year) and the worst the {int(dec.idxmin())}s ({dec.min():.1%}).

**Table 7. Housing by decade**

{fmt(t["decades_housing"], digits=0)}

## 5. CFA model 1: arithmetic, geometric and the volatility drag

The geometric mean is what compounds; the arithmetic mean is what a single year is expected to
earn. For a lognormal return the two are linked by g ≈ a − σ²/2. Table 8 tests the approximation
on each of the {len(drag)} country-asset series with at least 20 years. Across the
{len(clean)} series that never lost more than 90% in a year, the median absolute error is
{clean["model_error"].abs().median():.2%} a year and the largest {clean["model_error"].abs().max():.2%}.
The {len(drag) - len(clean)} series with a year of −90% or worse
({", ".join(f"{r.country} {r.asset}" for r in drag[drag["worst"] <= -0.9].itertuples())}) break it:
a near-total loss has a log return far below what a normal distribution allows.

**Table 8. The volatility drag by country and asset (first 24 rows; full table in `docs/results`)**

{fmt(drag.set_index(["country", "asset"])[["years", "arithmetic", "geometric", "vol", "drag_model", "model_error"]].head(24), PCT | set(["model_error"]), digits=2)}

## 6. CFA model 2: Grinold-Kroner building blocks

In logs, the real equity return splits exactly into

    log(1 + r) − log(1 + π) = income + real dividend growth + Δ log(P/D)

where income is log(1 + total return) − log(1 + capital gain). Valuation changes telescope only
over unbroken years, so each country uses its longest run of consecutive years with every part
present ([ADR 0002](../adr/0002-real-return-conventions.md)); a zero dividend yield has no
price-dividend ratio and is treated as missing.

**Table 9. Building blocks of the real equity return, mean log return a year**

{fmt(bb, {"total", "income", "growth", "valuation"}, digits=2)}

Income supplied a median {bb["income"].median():.1%} a year of a median {bb["total"].median():.1%}.
Real dividend growth was small, and negative in {int((bb["growth"] < 0).sum())} of {len(bb)} countries; the
change in valuation added a median {bb["valuation"].median():.2%}. Germany's run ends in {bb.loc["Germany", "last"]} and
Portugal's in {bb.loc["Portugal", "last"]}, the years before dividends collapsed, so their large valuation terms describe
those truncated runs only.

## 7. Housing: rent and price

**Table 10. Real housing return split into net rent and real price growth, mean log return a year**

{fmt(hb, {"total", "rent", "price"}, digits=2)}

Net rent supplied a median {hb["rent"].median():.1%} of a median {hb["total"].median():.1%}; real
house prices grew a median {hb["price"].median():.1%} a year. Housing, like equities, is mainly an
income asset.

## 8. CFA model 3: time diversification

The share of overlapping windows, within each country and over unbroken years, in which the
cumulative real return was negative:

**Table 11. Equities**

{fmt(s_eq, {"loss", "p05", "median", "p95"})}

**Table 12. Housing**

{fmt(s_h, {"loss", "p05", "median", "p95"})}

**Table 13. Government bonds**

{fmt(s_b, {"loss", "p05", "median", "p95"})}

The odds of an equity loss fall from {s_eq.loc[1, "loss"]:.0%} over one year to {s_eq.loc[30, "loss"]:.0%}
over thirty; housing reaches {s_h.loc[30, "loss"]:.0%}. Bonds do not improve with time
({s_b.loc[30, "loss"]:.0%} at thirty years), because their losses came in long inflationary
episodes, not in scattered bad years. Overlapping windows are not independent, so these are
descriptive shares, not probabilities with a sampling distribution.

## 9. Risk premia and r > g

**Table 14. Mean excess real return over bills, by country**

{fmt(t["premia"])}

**Table 15. Real return on wealth (r) against real GDP growth (g)**

{fmt(rg, {"r", "g", "gap"})}

r exceeded g in {int((rg["gap"] > 0).sum())} of {len(rg)} countries, by a median
{100 * rg["gap"].median():.1f} percentage points.

**Table 16. Correlation of annual real returns, pooled common sample**

{t["correlation_pooled"].rename(index=R.NAMES, columns=R.NAMES).round(2).to_markdown()}

**Table 17. Average within-country correlation (countries with 30+ common years)**

{t["correlation_within"].rename(index=R.NAMES, columns=R.NAMES).round(2).to_markdown()}

## 10. The extremes

**Table 18. The twelve worst equity years**

{extremes_table(t["worst_equity"], "equity")}

**Table 19. The twelve best equity years**

{extremes_table(t["best_equity"], "equity")}

**Table 20. The twelve worst bond years**

{extremes_table(t["worst_bonds"], "bonds")}

Real returns in hyperinflation years are unreliable: when prices rise a billion-fold within a year,
the real return depends on the exact dating of the price index and the dividend. Germany's
{100 * p.loc[(p["country"] == "Germany") & (p["year"] == 1923), "equity"].iloc[0]:.0f}% real equity
return in 1923 is such a number.

## 11. Limits

* **Data identities.** The housing total equals capital gain plus rent to within 3e-8. The equity
  total differs from capital gain plus dividend return by more than one percentage point in a
  minority of rows (see [VALIDATION.md](../VALIDATION.md)), because the series are spliced from
  several historical sources; the atlas uses `eq_tr` as published.
* **Survivorship.** The 16 countries are those with long records. Markets that closed (Russia 1917,
  China 1949) are absent, so pooled returns are biased upward; chapter 14 returns to this.
* **Housing returns** are estimates built from rent-price ratios and cost assumptions, not traded
  returns; they exclude transaction costs and the difficulty of diversifying a house.
* **Local currency.** Returns are real in each country's own currency, not in a common one.

## References

* Jordà, Ò., Knoll, K., Kuvshinov, D., Schularick, M. and Taylor, A. M. (2019). The rate of return
  on everything, 1870-2015. *Quarterly Journal of Economics*.
* Jordà, Ò., Schularick, M. and Taylor, A. M. (2017). Macrofinancial history and the new business
  cycle facts. *NBER Macroeconomics Annual 2016*.
"""

out = Path("docs/notes/chapter-01-rate-of-return-on-everything.md")
out.write_text(text, encoding="utf-8")
print(f"wrote {out} ({len(text.split())} words)")

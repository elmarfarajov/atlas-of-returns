"""Write chapter 2's note with every number and table computed from the data."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from atlas import equities as E
from atlas.gallery import day02

t = day02.tables()
d, p = day02._d(), day02._p()


def fmt(df: pd.DataFrame, pct: set[str], digits: int = 1) -> str:
    x = df.copy()
    for c in x.columns:
        if c in pct:
            x[c] = x[c].map(lambda v: "" if pd.isna(v) else f"{100 * v:.{digits}f}%")
    return x.to_markdown()


s = t["summary"]
w = t["world"]
gc = t["gordon_check"]
now = t["erp_2020"]
reg = t["predictability"]
gr = t["growth_and_returns"]
dd = t["drawdowns"]
cur = t["currency"]
roll = t["rolling30_range"]
erp_year = t["erp_median_by_year"]
rc = t["correlation_rolling"]["correlation"].loc[1900:]
disp = t["dispersion"]["dispersion"]
bear = t["bear_years_by_decade"]
wealth = s["wealth_2020"].sort_values()
c_pc = gr["gdp_pc_growth"].corr(gr["equity"])
c_tot = gr["gdp_growth"].corr(gr["equity"])
c_div = gr["gdp_pc_growth"].corr(gr["div_growth"])
within = int((gc["gap"].abs() < 0.015).sum())
excluded = E.usd_real(d).query("excluded")[["country", "year"]]
by_c = t["predictability_by_country"]
erp_dec = t["erp_by_decade"]
dec_med = erp_dec.median()

text = f"""# Chapter 2: Equities around the world

*Atlas of Returns, v0.2.0. Data: Jordà-Schularick-Taylor Macrohistory Database, Release 6
(CC BY-NC-SA 4.0). Every number below is computed by `tools/write_note_02.py`; the 21 charts and
the animated race are in [GALLERY.md](../GALLERY.md).*

## 1. The question

Chapter 1 put equities next to three other assets. This chapter looks at equities alone, market by
market, from 1900 to 2020: how far apart sixteen stock markets ended, whether the ranking survives
conversion to a common currency, what a simple valuation model says they *should* have returned,
whether cheap markets went on to do better, whether fast-growing economies paid their
shareholders, and how deep and long the worst falls were. It introduces three CFA/CFI tools: the
Gordon (constant-growth dividend discount) model, the implied equity risk premium, and the
predictive regression of returns on the dividend yield.

## 2. A century of sixteen markets

One real unit invested in {day02.START} grew to {wealth.iloc[-1]:,.0f} in the {wealth.index[-1]} and
{wealth.iloc[-2]:,.0f} in {wealth.index[-2]}, but to only {wealth.iloc[0]:.2f} in {wealth.index[0]} and
{wealth.iloc[1]:.2f} in {wealth.index[1]}: a {wealth.iloc[-1] / wealth.iloc[0]:,.0f}-fold gap between the best
and the worst market of the same century. The median market ended at {wealth.median():,.0f}.

**Table 1. Equities by market, {day02.START}-2020**

{fmt(s.sort_values("local_all_years", ascending=False), {"local_all_years", "local", "usd", "max_drawdown"})}

*local_all_years: geometric mean real return in local currency, every year; local and usd: the
same over the years with dollar data (ADR 0004), so the two are comparable; sharpe: mean excess
return over bills divided by its volatility, full history; wealth_2020: real value of one unit
invested in {day02.START}.*

## 3. In dollars: currencies and purchasing-power parity

A dollar investor earns the local return plus the change in the currency, deflated by US
inflation. Over a century, purchasing-power parity links the two: countries with higher inflation
saw their currencies fall against the dollar roughly one for one. After dropping the
{len(excluded)} hyperinflation and currency-reform country-years in which exchange rates and
prices are dated inconsistently (ADR 0004), the median market's dollar return was
{100 * cur["difference"].median():+.1f} pp a year above its local return; the largest gap was
{cur["difference"].idxmax()} at {100 * cur["difference"].max():+.1f} pp, a long real appreciation
against the dollar.

**Table 2. Local and dollar real returns over common years**

{fmt(cur.sort_values("difference", ascending=False), {"local", "usd", "difference"})}

**Table 3. A world portfolio in real dollars, {day02.START}-2020**

{fmt(w, {"annual"})}

GDP weights use last year's real GDP at purchasing-power parity. The world portfolio earned
{w.loc["gdp", "annual"]:.1%} a year GDP-weighted and {w.loc["equal", "annual"]:.1%} equal-weighted,
close to the USA's {w.loc["USA", "annual"]:.1%}: the best-known market was not an outlier in
dollars, but many individual markets were far worse.

## 4. CFA model: the Gordon growth model

If dividends grow at a constant rate g and the market discounts them at r, the price is
P0 = D1 / (r − g) with D1 = D0 (1 + g), so

    r = (D0 / P0)(1 + g) + g.

Applied to history, the model says each market's return should equal its average dividend yield
plus its real dividend growth. The gap is what changing valuations (the price-dividend ratio)
added over the century.

**Table 4. The Gordon model against realised returns, {day02.START}-2020**

{fmt(gc, {"dividend_yield", "real_div_growth", "gordon", "realised", "gap"}, 2)}

Yield plus growth lands within 1.5 pp of the realised return in {within} of {len(gc)} markets.
The median gap, {gc["gap"].median():.2%} a year, is the re-rating of the century; it is small next
to the dividend yield itself ({gc["dividend_yield"].median():.1%}). The exception is
{gc["gap"].abs().idxmax()}, whose dividends collapsed after the 1974 revolution: real dividend growth
of {gc.loc[gc["gap"].abs().idxmax(), "real_div_growth"]:.1%} a year is a data history, not a steady state.

## 5. The implied equity risk premium

Turned around, the Gordon model gives the return that today's price implies. With the yield at the
end of each year and g set to the trailing 30-year growth rate, the implied real return minus the
real bond yield is the market's implied premium. Two growth assumptions bracket the answer:
real GDP growth (the CFA assumption that dividends grow with the economy) and each market's own
trailing real dividend growth.

**Table 5. The implied premium at the end of 2020**

{fmt(now, set(now.columns))}

At the end of 2020 the median implied premium was {now["erp_gdp"].median():.1%} with GDP growth and
{now["erp_dividends"].median():.1%} with dividend growth. The two agree for the large markets but
diverge where past dividend growth was unusual: Norway ({now.loc["Norway", "g_dividends"]:.1%} a year over
30 years) and Denmark ({now.loc["Denmark", "g_dividends"]:.1%}) would imply double-digit premia. Real
bond yields were negative in {int((now["real_yield"] < 0).sum())} of {int(now["real_yield"].notna().sum())} markets
(median {now["real_yield"].median():.1%}), which adds that much to every premium; the implied real
equity return itself was a median {(now["erp_gdp"] + now["real_yield"]).median():.1%}.

**Table 6. Median implied premium across markets, selected years**

{fmt(erp_year.loc[[1900, 1910, 1920, 1929, 1938, 1950, 1960, 1970, 1980, 1990, 2000, 2008, 2010, 2020]], {"gdp", "dividends"})}

**Table 7. Implied premium by market and decade (GDP growth; median within the decade)**

{fmt(erp_dec, set(erp_dec.columns), 0)}

Across markets the premium was highest in the {int(dec_med.idxmax())}s ({dec_med.max():.1%}) and
lowest in the {int(dec_med.idxmin())}s ({dec_med.min():.1%}). Year by year, the median premium
was only {erp_year.loc[1990, "gdp"]:.1%} in 1990 and {erp_year.loc[2000, "gdp"]:.1%} in 2000, when
prices were high relative to dividends and real bond yields were positive.

## 6. Do dividend yields forecast returns?

Regressing the next h-year annualised real log return on today's log dividend yield, with each
market's own average removed (fixed effects), asks whether a market that is cheap relative to its
own history then does better. Windows overlap, so standard errors use Newey-West weights within
each market with h lags.

**Table 8. Pooled predictive regressions**

{reg.assign(slope=reg["slope"].round(3), t_stat=reg["t_stat"].round(2), r2=reg["r2"].map(lambda v: f"{100 * v:.1f}%")).to_markdown()}

The slope is positive and significant at every horizon (t-statistics {reg["t_stat"].min():.1f} to
{reg["t_stat"].max():.1f}), but the yield explains at most {reg["r2"].max():.0%} of the variation.
Cheapness tilts the odds; it does not time the market. Two caveats: the yield is persistent, so
slopes are biased upward in small samples (Stambaugh 1999), and the overlap-robust t-statistics
are generous.

**Table 9. Ten-year predictive regression market by market**

{by_c.assign(slope_10y=by_c["slope_10y"].round(3), t_10y=by_c["t_10y"].round(2), r2_10y=by_c["r2_10y"].map(lambda v: f"{100 * v:.1f}%")).to_markdown()}

The slope is positive in {int((by_c["slope_10y"] > 0).sum())} of {len(by_c)} markets.

## 7. Does economic growth pay shareholders?

**Table 10. Growth and returns, {day02.START}-2020 (geometric means)**

{fmt(gr, set(gr.columns))}

Across markets, total real GDP growth correlates at {c_tot:+.2f} with real equity returns, but
per-capita growth at {c_pc:+.2f}, and per-capita growth with real dividend growth at {c_div:+.2f}.
The positive link with total GDP therefore runs through population growth, which is
financed partly by new firms and new shares; growth in income per person did not show up in
existing shareholders' dividends. This is Ritter's (2005) finding,
here over 120 years: what matters is dividends per existing share, not the economy.

## 8. The worst falls

**Table 11. Maximum real drawdown since 1870**

{fmt(dd, {"max_drawdown"})}

{dd["max_drawdown"].idxmin()} lost {abs(dd["max_drawdown"].min()):.0%} in real terms;
{int(dd["still_under"].sum())} markets ({", ".join(dd.index[dd["still_under"]])}) had still not regained
their real peak by 2020. The US drawdown of the 1930s, {abs(dd.loc["USA", "max_drawdown"]):.0%} and
{int(dd.loc["USA", "years_underwater"])} years to recover, is the mildest but one.

**Table 12. Market-years with a real loss of 20% or more, by decade**

{bear.astype(int).to_markdown()}

**Table 13. Thirty-year real returns: worst, median and best window**

{fmt(roll, {"min", "median", "max"})}

## 9. Markets move together

**Table 14. Average pairwise correlation of real dollar returns, trailing 25 years**

{rc.loc[[y for y in (1900, 1920, 1940, 1960, 1980, 2000, 2010, 2020) if y in rc.index]].round(2).to_frame().to_markdown()}

**Table 15. Cross-country spread of annual real returns, median by decade**

{fmt(disp.groupby(disp.index // 10 * 10).median().to_frame("median spread"), {"median spread"})}

The average correlation rose from {rc.iloc[0]:.2f} in {int(rc.index[0])} to {rc.iloc[-1]:.2f} in
{int(rc.index[-1])}, and the cross-country spread of returns narrowed: international
diversification still pays, but less than in the first half of the century.

## 10. Limits

* **Survivorship.** All sixteen markets survived; Russia (1917) and China (1949), where equity
  investors lost everything, are not in the database. Cross-market averages are biased upward.
* **Dollar returns** drop {len(excluded)} country-years of hyperinflation and currency reform
  ({", ".join(f"{r.country} {r.year}" for r in excluded.itertuples())}).
* **Dividend data.** Yields below 0.1% are not used as valuation levels (ADR 0004); Portugal's
  JST yields after 2015 fall in that range.
* **Implied premia** use trailing growth and trailing inflation: they are what an investor could
  have computed at the time, not forecasts. They are only as good as the Gordon model's constant
  growth assumption.
* **Overlapping windows** inflate apparent precision; the regressions correct for it with
  Newey-West weights, but the 30-year window statistics are descriptive.

## References

* Gordon, M. J. (1962). *The Investment, Financing, and Valuation of the Corporation.* Irwin.
* Jordà, Ò., Knoll, K., Kuvshinov, D., Schularick, M. and Taylor, A. M. (2019). The rate of return
  on everything, 1870-2015. *Quarterly Journal of Economics*.
* Ritter, J. R. (2005). Economic growth and equity returns. *Pacific-Basin Finance Journal*.
* Stambaugh, R. F. (1999). Predictive regressions. *Journal of Financial Economics*.
"""

out = Path("docs/notes/chapter-02-equities-around-the-world.md")
out.write_text(text, encoding="utf-8")
print(f"wrote {out} ({len(text.split())} words, {text.count('**Table')} tables)")

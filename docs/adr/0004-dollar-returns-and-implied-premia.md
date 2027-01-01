# ADR 0004: Dollar returns, dividend yields and implied premia

**Status:** accepted, 2027-01-02

## Context

Chapter 2 compares markets in a common currency, uses the dividend yield as a valuation signal and
builds an implied equity risk premium. Three features of the JST data break naive versions of all
three.

1. **Hyperinflations and currency reforms.** JST exchange rates are year-end local currency per
   dollar, in legacy units (no jump at the euro). In 1923 Germany's rate moved by a factor of about
   3e8 and prices by 1e9 within the year; combining them gives +814% real in dollars for 1923 and
   +710% for 1949 (the 1948 currency reform). Such years would dominate any dollar portfolio.
2. **Near-zero dividend yields.** Germany 1923 has D/P = 7e-12 and Portugal 2016-2020 about 0.03%.
   As a *level* these are not valuation signals; one such point moved the predictive slope.
3. **Nominal GDP units differ by country** (JST `gdp` is in billions for some, millions for
   others), so it cannot weight a world portfolio.

## Decisions

* Dollar returns exclude country-years with local inflation above 100% or a currency move of more
  than threefold in a year (14 country-years: Finland 1918-19, France 1946, Germany 1919-20,
  1922-24 and 1949, Italy 1942 and 1944, Japan 1945-47). Local-versus-dollar comparisons use the
  same years for both.
* Dividend yields at or below 0.1% are dropped as valuation levels (predictive regressions, Gordon
  returns, implied premia) but kept in dividend growth, where changes must telescope.
* World weights are last year's real GDP at purchasing-power parity: Maddison real GDP per capita
  (`rgdpmad`) times population (`pop`). The same product is now the "real GDP growth" of chapter 1,
  which had used per-capita growth by mistake (r − g median gap corrected from 4.1 to 2.8 pp).
* The real bond yield is the long yield less trailing five-year inflation, and is left out when
  that expected inflation exceeds 25% a year.
* Implied premia are shown under two growth assumptions: trailing 30-year real GDP growth (the CFA
  "dividends grow with the economy" assumption) and trailing 30-year real dividend growth.

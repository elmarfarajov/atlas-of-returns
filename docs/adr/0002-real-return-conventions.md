# ADR 0002: Real-return conventions

**Status:** accepted, 2027-01-01

## Decisions

1. **Deflation.** r_real = (1 + r_nominal) / (1 + π) − 1, with π = CPI_t / CPI_{t−1} − 1 in the
   same country and year. No currency conversion: every return is real in local currency.
2. **Pooling.** Pooled moments weight every country-year equally. Cross-asset comparisons use the
   common sample (all four returns present) so that housing is not compared with equities over
   different years.
3. **Means.** Arithmetic means for expected one-year returns and premia; geometric means for
   compounding; the arithmetic mean of inflation is never reported (German 1923 alone is ~1e9).
4. **Logs for decompositions.** Building blocks are in log returns so the parts sum exactly.
   Valuation changes telescope only over consecutive years, so each country uses its longest run
   with every part present. A dividend yield of zero or less has no price-dividend ratio and is
   treated as missing.
5. **Windows.** Holding-period statistics use overlapping windows within a country over unbroken
   years; they are descriptive shares, not independent probabilities.
6. **Extremes.** Series with a year of −90% or worse are excluded from the volatility-drag
   comparison (the lognormal approximation does not apply) and named in the caption.

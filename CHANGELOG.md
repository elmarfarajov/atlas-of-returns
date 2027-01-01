# Changelog

## 0.1.0 - 2027-01-01

Chapter 1: the rate of return on everything.

* Data layer for the JST Macrohistory Database R6 with a download manifest (`atlas data`).
* Real-return panel for equities, housing, bonds, bills and the JST wealth aggregates.
* Models: moments and the volatility drag, Grinold-Kroner building blocks on each country's
  longest unbroken run, housing rent and price split, shortfall odds over 1-30 years, premia,
  r − g, pooled equal-weighted indices, correlations.
* Visual system (`atlas.style`): palette, title blocks, tile cartograms, return stripes.
* Gallery: 20 charts and one animated tile map (`atlas gallery`).
* Chapter note with 20 computed tables; 20 CSV tables in `docs/results`.
* Validation suite (`atlas validate`): 6 model checks and 3 data checks.
* 20 tests on synthetic JST-format data; ruff, strict mypy, CI on Python 3.10-3.12.

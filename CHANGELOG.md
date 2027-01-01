# Changelog

## 0.2.0 - 2027-01-02

Chapter 2: equities around the world.

* `atlas.equities`: real dollar returns, dividend growth, Gordon growth model and price multiple,
  Gordon-versus-history check, implied equity risk premium (GDP or dividend growth), predictive
  regressions with Newey-West errors within market, growth and returns, Sharpe ratios,
  drawdowns and underwater paths, GDP(PPP)-weighted world index, dispersion and rolling
  correlation, bear-market years, currency effects.
* Gallery: 21 charts and an animated race of real dollar wealth.
* Chapter note with 15 computed tables; 16 CSV tables in `docs/results`.
* Validation: 4 new checks (Gordon inversion, a planted predictive slope, a known drawdown path,
  USA dollar returns equal local returns); 13 in all.
* ADR 0004: dollar returns, dividend-yield floor and implied premia.

### Fixed

* Chapter 1 used real GDP *per capita* growth (JST `rgdpmad`) as real GDP growth. GDP growth is now
  per-capita growth times population growth; the r − g median gap is 2.8 pp, not 4.1 pp.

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

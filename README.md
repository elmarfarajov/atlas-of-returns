# Atlas of Returns

**150 years of markets, drawn and modelled.** Equities, housing, government bonds and bills in 16
countries from 1870 to 2020, told as a visual atlas in fifteen chapters. Every chapter pairs a
gallery of charts with one model from the CFA capital-market-expectations toolkit, and every
number in a chart title is computed from the data, never typed in.

![One real unit invested in 1870](docs/images/d01-hero.png)

![The race since 1900](docs/images/d02-race.gif)

## Chapter 1: the rate of return on everything

| | Equities | Housing | Government bonds | Bills |
|---|---:|---:|---:|---:|
| Arithmetic mean real return, a year | 6.9% | 6.9% | 2.3% | 1.0% |
| Geometric mean | 4.4% | 6.5% | 0.6% | 0.5% |
| Volatility | 22.4% | 10.1% | 11.9% | 8.1% |
| Share of losing years | 34% | 18% | 35% | 33% |
| Country-years | 2,258 | 1,909 | 2,286 | 2,338 |

*All country-years with data, 16 countries, 1871-2020, deflated by each country's CPI.*

* **Housing matched equities with half the risk.** On the 1,846 country-years where all four assets
  have data, housing returned 7.0% a year against 6.9% for equities, with volatility of 9.7%
  against 21.5%.
* **Both risky assets are income assets.** Dividends supplied 4.0 points of the median country's
  5.0% log real equity return; net rent supplied 4.8 of housing's 6.1%.
* **Time helps equities, not bonds.** The share of 30-year windows with a real loss is 14% for
  equities, 0% for housing and about a third for government bonds.
* **r > g everywhere.** The real return on wealth beat real GDP growth in all 16 countries, by a
  median 2.8 percentage points.

The full chapter, with 20 tables, is in
[docs/notes/chapter-01-rate-of-return-on-everything.md](docs/notes/chapter-01-rate-of-return-on-everything.md);
all images are in [docs/GALLERY.md](docs/GALLERY.md).

<table>
<tr>
<td><img src="docs/images/d01-tiles.png" width="420"></td>
<td><img src="docs/images/d01-stripes-equity.png" width="420"></td>
</tr>
<tr>
<td><img src="docs/images/d01-ridgeline.png" width="420"></td>
<td><img src="docs/images/d01-building-blocks.png" width="420"></td>
</tr>
<tr>
<td><img src="docs/images/d01-shortfall.png" width="420"></td>
<td><img src="docs/images/d01-decades.png" width="420"></td>
</tr>
</table>

## Chapter 2: equities around the world

![A century of stock markets](docs/images/d02-hero.png)

* **A 3,595-fold gap.** One real unit invested in 1900 became 2,441 in the USA and 0.68 in
  Portugal; the median market ended at 216.
* **The world in dollars matched America.** A GDP-weighted world portfolio earned 6.6% a year real
  in dollars, equal-weighted 6.2%, the USA 6.7%.
* **The Gordon model explains history.** Dividend yield plus real dividend growth lands within
  1.5 pp of the realised return in 15 of 16 markets.
* **Implied equity premium, end of 2020:** a median 5.1% over real bonds with GDP growth, 5.9%
  with each market's own dividend growth.
* **Cheap markets did better, a little.** The log dividend yield predicts returns at every horizon
  from 1 to 15 years (t 2.7 to 5.3), but explains at most 5% of their variation.
* **Growth does not pay shareholders.** Per-capita GDP growth and real equity returns correlate at
  −0.06 across markets.
* **Two markets were still under water in 2020:** France (peak 1942) and Portugal (peak 1973).

Full chapter with 15 tables:
[docs/notes/chapter-02-equities-around-the-world.md](docs/notes/chapter-02-equities-around-the-world.md).

<table>
<tr>
<td><img src="docs/images/d02-gordon-grid.png" width="420"></td>
<td><img src="docs/images/d02-erp-history.png" width="420"></td>
</tr>
<tr>
<td><img src="docs/images/d02-predict-scatter.png" width="420"></td>
<td><img src="docs/images/d02-ritter.png" width="420"></td>
</tr>
<tr>
<td><img src="docs/images/d02-drawdowns.png" width="420"></td>
<td><img src="docs/images/d02-bear-calendar.png" width="420"></td>
</tr>
</table>

## Models

| Chapter | Model | Where |
|---|---|---|
| 1 | Real returns by CPI deflation; arithmetic vs geometric means and the volatility drag *g ≈ a − σ²/2* | `atlas.returns.moments` |
| 1 | Grinold-Kroner building blocks: income + real dividend growth + change in valuation, in logs so they sum exactly | `atlas.returns.building_blocks` |
| 1 | Housing split into net rental income and real price growth | `atlas.returns.housing_blocks` |
| 1 | Time diversification: share of overlapping windows with a real loss, 1 to 30 years | `atlas.returns.shortfall` |
| 2 | Gordon growth model, r = D/P (1 + g) + g, and its price multiple | `atlas.equities.gordon_return`, `gordon_multiple` |
| 2 | Implied equity risk premium over real bonds, two growth assumptions | `atlas.equities.implied_erp` |
| 2 | Predictive regression of h-year returns on the log dividend yield, Newey-West within market | `atlas.equities.predictive_regression` |
| 2 | Growth and returns across markets (Ritter 2005); Sharpe ratios; drawdowns and recovery | `atlas.equities` |
| 2 | Real dollar returns and a GDP(PPP)-weighted world index | `atlas.equities.usd_real`, `world_index` |

## Use

```bash
pip install -e ".[dev]"
atlas data fetch        # downloads JSTdatasetR6.xlsx into data/raw (not committed)
atlas validate          # model checks and data identities
atlas gallery           # redraws docs/images
pytest                  # synthetic data in the JST format, no download needed
```

## Data and licence

Returns come from the [Jordà-Schularick-Taylor Macrohistory Database](https://www.macrohistory.net/database/),
Release 6, licensed CC BY-NC-SA 4.0. The file is downloaded locally and never committed
([ADR 0001](docs/adr/0001-jst-data-kept-local.md)). Please cite Jordà, Schularick and Taylor (2017),
"Macrofinancial History and the New Business Cycle Facts", and Jordà, Knoll, Kuvshinov, Schularick
and Taylor (2019), "The Rate of Return on Everything, 1870-2015". The code is MIT-licensed.

The database covers 18 countries, but Canada and Ireland have no return series in Release 6, so the
atlas has 16. See [ROADMAP.md](ROADMAP.md) for the fifteen chapters.

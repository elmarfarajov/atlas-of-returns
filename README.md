# Atlas of Returns

**150 years of markets, drawn and modelled.** Equities, housing, government bonds and bills in 16
countries from 1870 to 2020, told as a visual atlas in fifteen chapters. Every chapter pairs a
gallery of charts with one model from the CFA capital-market-expectations toolkit, and every
number in a chart title is computed from the data, never typed in.

![One real unit invested in 1870](docs/images/d01-hero.png)

![The map through time](docs/images/d01-map-through-time.gif)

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
  median 4.1 percentage points.

The full chapter, with 20 tables, is in
[docs/notes/chapter-01-rate-of-return-on-everything.md](docs/notes/chapter-01-rate-of-return-on-everything.md);
all 21 images are in [docs/GALLERY.md](docs/GALLERY.md).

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

## Models

| Chapter | Model | Where |
|---|---|---|
| 1 | Real returns by CPI deflation; arithmetic vs geometric means and the volatility drag *g ≈ a − σ²/2* | `atlas.returns.moments` |
| 1 | Grinold-Kroner building blocks: income + real dividend growth + change in valuation, in logs so they sum exactly | `atlas.returns.building_blocks` |
| 1 | Housing split into net rental income and real price growth | `atlas.returns.housing_blocks` |
| 1 | Time diversification: share of overlapping windows with a real loss, 1 to 30 years | `atlas.returns.shortfall` |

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

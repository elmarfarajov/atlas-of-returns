# Chapter 1: The rate of return on everything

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
* **Common sample.** Comparisons across assets use the 1,846 country-years in
  which all four returns exist.

**Table 1. Coverage: years with a real return (first-last year)**

| country     | Equities        | Housing         | Government bonds   | Bills           |
|:------------|:----------------|:----------------|:-------------------|:----------------|
| Australia   | 150 (1871-2020) | 120 (1901-2020) | 121 (1900-2020)    | 147 (1871-2020) |
| Belgium     | 150 (1871-2020) | 120 (1890-2020) | 144 (1871-2020)    | 146 (1871-2020) |
| Denmark     | 148 (1873-2020) | 145 (1876-2020) | 149 (1871-2020)    | 146 (1875-2020) |
| Finland     | 125 (1896-2020) | 99 (1920-2020)  | 150 (1871-2020)    | 150 (1871-2020) |
| France      | 150 (1871-2020) | 150 (1871-2020) | 150 (1871-2020)    | 143 (1871-2020) |
| Germany     | 150 (1871-2020) | 116 (1871-2020) | 145 (1871-2020)    | 144 (1871-2020) |
| Italy       | 150 (1871-2020) | 86 (1928-2020)  | 150 (1871-2020)    | 130 (1871-2020) |
| Japan       | 133 (1886-2020) | 75 (1931-2020)  | 140 (1881-2020)    | 145 (1876-2020) |
| Netherlands | 121 (1900-2020) | 150 (1871-2020) | 150 (1871-2020)    | 150 (1871-2020) |
| Norway      | 140 (1881-2020) | 150 (1871-2020) | 150 (1871-2020)    | 150 (1871-2020) |
| Portugal    | 150 (1871-2020) | 73 (1948-2020)  | 150 (1871-2020)    | 141 (1880-2020) |
| Spain       | 121 (1900-2020) | 120 (1901-2020) | 117 (1900-2020)    | 146 (1871-2020) |
| Sweden      | 150 (1871-2020) | 138 (1883-2020) | 150 (1871-2020)    | 150 (1871-2020) |
| Switzerland | 121 (1900-2020) | 119 (1902-2020) | 120 (1900-2020)    | 150 (1871-2020) |
| UK          | 150 (1871-2020) | 118 (1896-2020) | 150 (1871-2020)    | 150 (1871-2020) |
| USA         | 149 (1872-2020) | 130 (1891-2020) | 150 (1871-2020)    | 150 (1871-2020) |

## 3. The headline: four assets, 150 years

**Table 2. Annual real returns, all country-years with data**

| asset            |   years | arithmetic   | geometric   | vol   | drag_model   | worst   | best   | share_negative   |
|:-----------------|--------:|:-------------|:------------|:------|:-------------|:--------|:-------|:-----------------|
| Equities         |    2258 | 6.9%         | 4.4%        | 22.4% | 4.4%         | -90.3%  | 163.6% | 33.8%            |
| Housing          |    1909 | 6.9%         | 6.5%        | 10.1% | 6.4%         | -43.6%  | 116.4% | 17.9%            |
| Government bonds |    2286 | 2.3%         | 0.6%        | 11.9% | 1.6%         | -100.0% | 76.2%  | 35.3%            |
| Bills            |    2338 | 1.0%         | 0.5%        | 8.1%  | 0.6%         | -90.6%  | 64.9%  | 33.1%            |

**Table 3. Annual real returns, common sample**

| asset            |   years | arithmetic   | geometric   | vol   | drag_model   | worst   | best   | share_negative   |
|:-----------------|--------:|:-------------|:------------|:------|:-------------|:--------|:-------|:-----------------|
| Equities         |    1846 | 6.9%         | 4.7%        | 21.5% | 4.6%         | -57.9%  | 163.6% | 33.7%            |
| Housing          |    1846 | 7.0%         | 6.6%        | 9.7%  | 6.6%         | -35.4%  | 116.4% | 17.4%            |
| Government bonds |    1846 | 2.5%         | 2.0%        | 10.5% | 2.0%         | -47.2%  | 76.2%  | 36.1%            |
| Bills            |    1846 | 0.9%         | 0.8%        | 5.9%  | 0.8%         | -47.5%  | 32.4%  | 34.5%            |

On the common sample housing returned 7.0% a year
against 6.9% for equities, with less than half the
volatility (9.7% against
21.5%). Safe assets barely kept up with inflation: bills
earned a geometric 0.5% a year.

**Table 4. The JST aggregates: risky, safe and total wealth**

| asset   |   years | arithmetic   | geometric   | vol   | drag_model   | worst   | best   | share_negative   |
|:--------|--------:|:-------------|:------------|:------|:-------------|:--------|:-------|:-----------------|
| risky   |    1854 | 7.2%         | 6.7%        | 10.8% | 6.6%         | -43.7%  | 125.2% | 19.2%            |
| safe    |    2239 | 1.6%         | 1.0%        | 9.1%  | 1.2%         | -90.6%  | 41.5%  | 33.5%            |
| wealth  |    1830 | 6.2%         | 5.8%        | 9.0%  | 5.8%         | -36.4%  | 111.6% | 19.5%            |

**Table 5. Geometric mean real return by country**

| country     | Equities   | Housing   | Government bonds   | Bills   |
|:------------|:-----------|:----------|:-------------------|:--------|
| Australia   | 7.2%       | 5.8%      | 1.8%               | 1.9%    |
| Belgium     | 3.3%       | 6.7%      | 2.4%               | 1.1%    |
| Denmark     | 6.5%       | 7.9%      | 3.1%               | 2.7%    |
| Finland     | 5.0%       | 8.4%      | 1.5%               | -0.6%   |
| France      | 1.1%       | 5.9%      | 0.0%               | -0.8%   |
| Germany     | 4.2%       | 7.4%      | -14.1%             | -2.4%   |
| Italy       | 2.4%       | 4.3%      | 0.5%               | -0.4%   |
| Japan       | 4.8%       | 6.3%      | -0.3%              | -2.0%   |
| Netherlands | 5.1%       | 7.0%      | 2.3%               | 1.1%    |
| Norway      | 3.9%       | 7.8%      | 2.1%               | 0.8%    |
| Portugal    | 0.9%       | 6.3%      | 1.5%               | -0.5%   |
| Spain       | 3.6%       | 4.6%      | 1.0%               | 0.4%    |
| Sweden      | 6.3%       | 7.8%      | 2.7%               | 1.5%    |
| Switzerland | 4.9%       | 5.5%      | 2.0%               | 1.4%    |
| UK          | 5.3%       | 5.0%      | 1.8%               | 1.0%    |
| USA         | 6.8%       | 5.9%      | 2.5%               | 2.1%    |

German bonds and bills show the 1923 hyperinflation: a mark-denominated claim lost everything.

## 4. Decades

**Table 6. Equities: geometric mean real return by decade (decades with five or more years)**

| country     | 1870   | 1880   | 1890   | 1900   | 1910   | 1920   | 1930   | 1940   | 1950   | 1960   | 1970   | 1980   | 1990   | 2000   | 2010   |
|:------------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|
| Australia   | 11%    | 12%    | 7%     | 10%    | 2%     | 14%    | 9%     | 4%     | 6%     | 9%     | -3%    | 9%     | 8%     | 6%     | 6%     |
| Belgium     | 6%     | 6%     | 7%     | 3%     | -8%    | 7%     | -6%    | -1%    | 9%     | 1%     | -1%    | 16%    | 9%     | -0%    | 6%     |
| Denmark     | 10%    | 8%     | 5%     | 5%     | 5%     | 4%     | 5%     | 1%     | 8%     | 2%     | 2%     | 14%    | 10%    | 4%     | 13%    |
| Finland     |        |        |        | 4%     | -10%   | 5%     | 12%    | -7%    | 12%    | 3%     | 3%     | 16%    | 26%    | -6%    | 8%     |
| France      | 11%    | 5%     | 5%     | 3%     | -7%    | 5%     | -4%    | -20%   | 10%    | -7%    | -6%    | 11%    | 12%    | -2%    | 8%     |
| Germany     | 7%     | 9%     | 6%     | 5%     | -7%    | -3%    | 4%     | -13%   | 33%    | 4%     | -3%    | 12%    | 12%    | -2%    | 8%     |
| Italy       | 11%    | 6%     | 3%     | 5%     | -5%    | 1%     | 9%     | -12%   | 17%    | -1%    | -14%   | 14%    | 10%    | -3%    | 3%     |
| Japan       |        |        | 6%     | 7%     | 8%     | 3%     | 5%     | -24%   | 22%    | 7%     | 5%     | 17%    | -6%    | -3%    | 9%     |
| Netherlands |        |        |        | 5%     | 0%     | 1%     | 2%     | 2%     | 13%    | 3%     | -2%    | 17%    | 18%    | -5%    | 7%     |
| Norway      |        | 7%     | 3%     | 4%     | -4%    | 4%     | 9%     | 2%     | 2%     | -1%    | -3%    | 11%    | 10%    | 5%     | 8%     |
| Portugal    | 6%     | 9%     | 2%     | 7%     | -2%    | -8%    | 3%     | -0%    | 6%     | 6%     | -21%   | 9%     | 5%     | -2%    | -3%    |
| Spain       |        |        |        | 3%     | -3%    | 15%    | 0%     | -4%    | 7%     | 10%    | -13%   | 17%    | 12%    | 3%     | 1%     |
| Sweden      | 7%     | 8%     | 8%     | 5%     | -8%    | 8%     | -0%    | 6%     | 11%    | 4%     | -2%    | 23%    | 15%    | 1%     | 11%    |
| Switzerland |        |        |        | 5%     | -6%    | 13%    | 0%     | 4%     | 11%    | 8%     | -2%    | 7%     | 14%    | 0%     | 9%     |
| UK          | 9%     | 7%     | 6%     | 6%     | -4%    | 7%     | 5%     | 0%     | 12%    | 5%     | -1%    | 16%    | 11%    | -0%    | 6%     |
| USA         | 10%    | 7%     | 7%     | 9%     | -2%    | 15%    | 2%     | 3%     | 17%    | 5%     | -1%    | 11%    | 15%    | -3%    | 10%    |

Averaged across countries, the best decade for equities was the 1980s (13.7%
a year) and the worst the 1970s (-3.8%).

**Table 7. Housing by decade**

| country     | 1900   | 1910   | 1920   | 1930   | 1940   | 1950   | 1960   | 1970   | 1980   | 1990   | 2000   | 2010   | 1890   | 1880   | 1870   |
|:------------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|
| Australia   | 4%     | 3%     | 7%     | 3%     | 2%     | 11%    | 8%     | 6%     | 9%     | 5%     | 8%     | 4%     |        |        |        |
| Belgium     | 6%     | -6%    | 16%    | 4%     | 5%     | 7%     | 11%    |        | 5%     | 10%    | 9%     | 4%     | 10%    |        |        |
| Denmark     | 12%    | 7%     | 8%     | 6%     | 11%    | 9%     | 11%    | 7%     | 2%     | 8%     | 6%     | 4%     | 9%     | 9%     |        |
| Finland     |        |        | 26%    | -5%    | -7%    | 16%    | 16%    | 6%     | 16%    | 5%     | 9%     | 6%     |        |        |        |
| France      | 5%     | -4%    | 3%     | 5%     | -3%    | 18%    | 17%    | 7%     | 5%     | 5%     | 9%     | 3%     | 6%     | 7%     | 7%     |
| Germany     | 5%     | 1%     | 18%    | 7%     |        |        | 12%    | 5%     | 2%     | 4%     | 3%     | 9%     | 9%     | 12%    | 15%    |
| Italy       |        |        |        | -3%    |        | 4%     | 7%     | 8%     | 5%     | 5%     | 6%     | 1%     |        |        |        |
| Japan       |        |        |        | 6%     | 4%     |        | 17%    | 7%     | 7%     | 2%     | 1%     | 6%     |        |        |        |
| Netherlands | 3%     | 5%     | 5%     | 6%     | 7%     | 10%    | 9%     | 12%    | 3%     | 13%    | 7%     | 4%     | 7%     | 3%     | 10%    |
| Norway      | 3%     | 2%     | 12%    | 8%     | 3%     | 5%     | 11%    | 8%     | 8%     | 10%    | 11%    | 7%     | 11%    | 7%     | 13%    |
| Portugal    |        |        |        |        |        | 9%     | 4%     | 1%     | 9%     | 8%     | 7%     | 4%     |        |        |        |
| Spain       | 3%     | 2%     | 7%     | 10%    | -3%    | 7%     | 8%     | 4%     | 7%     | 3%     | 8%     | 0%     |        |        |        |
| Sweden      | 6%     | -0%    | 16%    | 9%     | 7%     | 6%     | 11%    | 8%     | 7%     | 7%     | 12%    | 7%     | 6%     | 9%     |        |
| Switzerland | 8%     | -2%    | 9%     | 7%     | 4%     | 7%     | 2%     | 5%     | 8%     | 1%     | 8%     | 7%     |        |        |        |
| UK          | 3%     | -0%    | 5%     | 3%     |        | 3%     | 8%     | 7%     | 10%    | 2%     | 9%     | 4%     |        |        |        |
| USA         | 8%     | 2%     | 7%     | 4%     | 7%     | 5%     | 5%     | 7%     | 6%     | 6%     | 6%     | 6%     | 8%     |        |        |

## 5. CFA model 1: arithmetic, geometric and the volatility drag

The geometric mean is what compounds; the arithmetic mean is what a single year is expected to
earn. For a lognormal return the two are linked by g ≈ a − σ²/2. Table 8 tests the approximation
on each of the 64 country-asset series with at least 20 years. Across the
59 series that never lost more than 90% in a year, the median absolute error is
0.03% a year and the largest 0.57%.
The 5 series with a year of −90% or worse
(Japan equity, Germany bonds, Japan bonds, Germany bills, Japan bills) break it:
a near-total loss has a log return far below what a normal distribution allows.

**Table 8. The volatility drag by country and asset (first 24 rows; full table in `docs/results`)**

|                             |   years | arithmetic   | geometric   | vol    | drag_model   | model_error   |
|:----------------------------|--------:|:-------------|:------------|:-------|:-------------|:--------------|
| ('Australia', 'Equities')   |     150 | 8.38%        | 7.18%       | 15.59% | 7.16%        | -0.02%        |
| ('Belgium', 'Equities')     |     150 | 5.61%        | 3.33%       | 21.83% | 3.23%        | -0.10%        |
| ('Denmark', 'Equities')     |     148 | 7.73%        | 6.47%       | 16.41% | 6.38%        | -0.09%        |
| ('Finland', 'Equities')     |     125 | 8.91%        | 4.98%       | 30.00% | 4.41%        | -0.57%        |
| ('France', 'Equities')      |     150 | 3.40%        | 1.13%       | 21.91% | 1.00%        | -0.13%        |
| ('Germany', 'Equities')     |     150 | 9.31%        | 4.17%       | 31.60% | 4.32%        | 0.16%         |
| ('Italy', 'Equities')       |     150 | 5.70%        | 2.44%       | 25.89% | 2.35%        | -0.09%        |
| ('Japan', 'Equities')       |     133 | 8.77%        | 4.80%       | 27.29% | 5.04%        | 0.24%         |
| ('Netherlands', 'Equities') |     121 | 7.15%        | 5.10%       | 21.18% | 4.90%        | -0.20%        |
| ('Norway', 'Equities')      |     140 | 5.77%        | 3.95%       | 19.51% | 3.87%        | -0.08%        |
| ('Portugal', 'Equities')    |     150 | 3.89%        | 0.86%       | 24.78% | 0.82%        | -0.04%        |
| ('Spain', 'Equities')       |     121 | 5.57%        | 3.63%       | 20.75% | 3.41%        | -0.21%        |
| ('Sweden', 'Equities')      |     150 | 8.12%        | 6.33%       | 19.35% | 6.25%        | -0.07%        |
| ('Switzerland', 'Equities') |     121 | 6.59%        | 4.92%       | 18.92% | 4.80%        | -0.11%        |
| ('UK', 'Equities')          |     150 | 6.76%        | 5.32%       | 17.62% | 5.21%        | -0.11%        |
| ('USA', 'Equities')         |     149 | 8.44%        | 6.82%       | 18.23% | 6.78%        | -0.04%        |
| ('Australia', 'Housing')    |     120 | 6.22%        | 5.77%       | 11.73% | 5.54%        | -0.23%        |
| ('Belgium', 'Housing')      |     120 | 7.77%        | 6.72%       | 15.19% | 6.61%        | -0.10%        |
| ('Denmark', 'Housing')      |     145 | 8.20%        | 7.94%       | 7.48%  | 7.92%        | -0.02%        |
| ('Finland', 'Housing')      |      99 | 9.42%        | 8.41%       | 15.24% | 8.26%        | -0.15%        |
| ('France', 'Housing')       |     150 | 6.35%        | 5.88%       | 9.87%  | 5.87%        | -0.01%        |
| ('Germany', 'Housing')      |     116 | 7.88%        | 7.44%       | 9.94%  | 7.39%        | -0.05%        |
| ('Italy', 'Housing')        |      86 | 4.70%        | 4.34%       | 9.34%  | 4.26%        | -0.08%        |
| ('Japan', 'Housing')        |      75 | 6.57%        | 6.27%       | 8.13%  | 6.24%        | -0.03%        |

## 6. CFA model 2: Grinold-Kroner building blocks

In logs, the real equity return splits exactly into

    log(1 + r) − log(1 + π) = income + real dividend growth + Δ log(P/D)

where income is log(1 + total return) − log(1 + capital gain). Valuation changes telescope only
over unbroken years, so each country uses its longest run of consecutive years with every part
present ([ADR 0002](../adr/0002-real-return-conventions.md)); a zero dividend yield has no
price-dividend ratio and is treated as missing.

**Table 9. Building blocks of the real equity return, mean log return a year**

| country     |   years |   first |   last | total   | income   | growth   | valuation   |
|:------------|--------:|--------:|-------:|:--------|:---------|:---------|:------------|
| Australia   |     150 |    1871 |   2020 | 6.94%   | 4.77%    | 1.61%    | 0.56%       |
| Belgium     |     150 |    1871 |   2020 | 3.27%   | 3.66%    | -0.95%   | 0.56%       |
| Denmark     |     148 |    1873 |   2020 | 6.26%   | 4.55%    | 0.82%    | 0.89%       |
| Finland     |     108 |    1913 |   2020 | 5.40%   | 4.55%    | 0.51%    | 0.34%       |
| France      |     150 |    1871 |   2020 | 1.12%   | 3.52%    | -3.23%   | 0.83%       |
| Germany     |      75 |    1871 |   1945 | 2.77%   | 5.33%    | -6.57%   | 4.01%       |
| Italy       |     150 |    1871 |   2020 | 2.41%   | 3.70%    | -2.07%   | 0.78%       |
| Japan       |      72 |    1949 |   2020 | 7.14%   | 2.80%    | 5.67%    | -1.33%      |
| Netherlands |      70 |    1951 |   2020 | 7.13%   | 4.28%    | 1.13%    | 1.72%       |
| Norway      |     140 |    1881 |   2020 | 3.87%   | 3.97%    | -0.29%   | 0.19%       |
| Portugal    |     104 |    1871 |   1974 | 3.04%   | 3.81%    | -5.48%   | 4.71%       |
| Spain       |      80 |    1941 |   2020 | 3.64%   | 4.01%    | 1.18%    | -1.55%      |
| Sweden      |     149 |    1872 |   2020 | 5.92%   | 3.83%    | 1.09%    | 1.00%       |
| Switzerland |      60 |    1961 |   2020 | 5.00%   | 2.40%    | 4.02%    | -1.41%      |
| UK          |     149 |    1872 |   2020 | 5.07%   | 4.07%    | 0.65%    | 0.35%       |
| USA         |     149 |    1872 |   2020 | 6.60%   | 4.22%    | 1.65%    | 0.73%       |

Income supplied a median 4.0% a year of a median 5.0%.
Real dividend growth was small, and negative in 6 of 16 countries; the
change in valuation added a median 0.65%. Germany's run ends in 1945 and
Portugal's in 1974, the years before dividends collapsed, so their large valuation terms describe
those truncated runs only.

## 7. Housing: rent and price

**Table 10. Real housing return split into net rent and real price growth, mean log return a year**

| country     |   years | total   | rent   | price   |
|:------------|--------:|:--------|:-------|:--------|
| Australia   |     120 | 5.61%   | 3.62%  | 1.99%   |
| Belgium     |     120 | 6.50%   | 5.60%  | 0.90%   |
| Denmark     |     145 | 7.64%   | 6.52%  | 1.12%   |
| Finland     |      99 | 8.08%   | 6.31%  | 1.77%   |
| France      |     150 | 5.71%   | 4.57%  | 1.14%   |
| Germany     |     116 | 7.18%   | 5.58%  | 1.60%   |
| Italy       |      86 | 4.25%   | 3.25%  | 1.00%   |
| Japan       |      75 | 6.08%   | 4.38%  | 1.70%   |
| Netherlands |     150 | 6.73%   | 5.66%  | 1.07%   |
| Norway      |     150 | 7.53%   | 6.23%  | 1.30%   |
| Portugal    |      73 | 6.11%   | 3.87%  | 2.24%   |
| Spain       |     120 | 4.53%   | 3.75%  | 0.78%   |
| Sweden      |     138 | 7.49%   | 6.48%  | 1.01%   |
| Switzerland |     119 | 5.32%   | 4.38%  | 0.94%   |
| UK          |     118 | 4.89%   | 3.63%  | 1.27%   |
| USA         |     130 | 5.77%   | 5.01%  | 0.76%   |

Net rent supplied a median 4.8% of a median 6.1%; real
house prices grew a median 1.1% a year. Housing, like equities, is mainly an
income asset.

## 8. CFA model 3: time diversification

The share of overlapping windows, within each country and over unbroken years, in which the
cumulative real return was negative:

**Table 11. Equities**

|   horizon |   windows | loss   | p05    | median   | p95   |
|----------:|----------:|:-------|:-------|:---------|:------|
|         1 |      2258 | 33.8%  | -26.4% | 6.2%     | 42.7% |
|         2 |      2241 | 32.2%  | -19.2% | 5.7%     | 32.6% |
|         3 |      2224 | 30.4%  | -15.3% | 5.3%     | 26.6% |
|         5 |      2190 | 27.5%  | -11.5% | 5.2%     | 21.0% |
|        10 |      2105 | 19.8%  | -7.4%  | 5.1%     | 14.0% |
|        15 |      2020 | 18.6%  | -5.4%  | 4.9%     | 12.5% |
|        20 |      1935 | 16.0%  | -4.2%  | 4.7%     | 11.2% |
|        30 |      1765 | 13.9%  | -2.5%  | 4.6%     | 9.5%  |

**Table 12. Housing**

|   horizon |   windows | loss   | p05   | median   | p95   |
|----------:|----------:|:-------|:------|:---------|:------|
|         1 |      1909 | 17.9%  | -7.6% | 6.5%     | 21.3% |
|         2 |      1885 | 15.2%  | -4.7% | 6.6%     | 18.7% |
|         3 |      1861 | 12.7%  | -3.6% | 6.5%     | 17.6% |
|         5 |      1813 | 10.0%  | -2.0% | 6.6%     | 15.1% |
|        10 |      1695 | 3.8%   | 0.6%  | 6.4%     | 13.1% |
|        15 |      1583 | 2.1%   | 1.8%  | 6.4%     | 11.6% |
|        20 |      1485 | 0.9%   | 2.5%  | 6.3%     | 11.1% |
|        30 |      1295 | 0.0%   | 3.1%  | 6.3%     | 10.1% |

**Table 13. Government bonds**

|   horizon |   windows | loss   | p05    | median   | p95   |
|----------:|----------:|:-------|:-------|:---------|:------|
|         1 |      2286 | 35.3%  | -14.5% | 2.6%     | 19.0% |
|         2 |      2265 | 31.9%  | -12.6% | 2.9%     | 15.5% |
|         3 |      2244 | 29.7%  | -12.1% | 2.8%     | 13.5% |
|         5 |      2202 | 28.5%  | -10.2% | 2.8%     | 11.4% |
|        10 |      2097 | 29.9%  | -10.2% | 2.9%     | 9.7%  |
|        15 |      1992 | 32.5%  | -9.2%  | 2.6%     | 8.3%  |
|        20 |      1891 | 34.5%  | -8.4%  | 2.2%     | 7.2%  |
|        30 |      1691 | 35.5%  | -8.3%  | 1.5%     | 6.2%  |

The odds of an equity loss fall from 34% over one year to 14%
over thirty; housing reaches 0%. Bonds do not improve with time
(35% at thirty years), because their losses came in long inflationary
episodes, not in scattered bad years. Overlapping windows are not independent, so these are
descriptive shares, not probabilities with a sampling distribution.

## 9. Risk premia and r > g

**Table 14. Mean excess real return over bills, by country**

| country     | equity   | housing   |
|:------------|:---------|:----------|
| Australia   | 6.4%     | 5.2%      |
| Belgium     | 5.1%     | 7.8%      |
| Denmark     | 4.9%     | 5.4%      |
| Finland     | 9.7%     | 9.4%      |
| France      | 4.6%     | 7.6%      |
| Germany     | 8.9%     | 5.4%      |
| Italy       | 6.0%     | 3.4%      |
| Japan       | 8.8%     | 6.2%      |
| Netherlands | 6.5%     | 6.0%      |
| Norway      | 5.0%     | 7.2%      |
| Portugal    | 3.7%     | 7.2%      |
| Spain       | 6.2%     | 5.1%      |
| Sweden      | 6.5%     | 6.7%      |
| Switzerland | 5.9%     | 5.0%      |
| UK          | 5.7%     | 4.3%      |
| USA         | 6.4%     | 4.8%      |

**Table 15. Real return on wealth (r) against real GDP growth (g)**

| country     | r    | g    |   years | gap   |
|:------------|:-----|:-----|--------:|:------|
| Australia   | 5.9% | 1.8% |     117 | 4.1%  |
| Belgium     | 6.2% | 1.6% |     114 | 4.6%  |
| Denmark     | 7.4% | 1.9% |     140 | 5.5%  |
| Finland     | 9.6% | 2.9% |      98 | 6.7%  |
| France      | 4.9% | 1.9% |     143 | 3.0%  |
| Germany     | 7.1% | 1.7% |     116 | 5.3%  |
| Italy       | 5.0% | 3.0% |      86 | 2.0%  |
| Japan       | 5.5% | 3.1% |      75 | 2.4%  |
| Netherlands | 5.5% | 1.9% |     121 | 3.6%  |
| Norway      | 6.8% | 2.2% |     139 | 4.6%  |
| Portugal    | 5.9% | 2.9% |      72 | 3.0%  |
| Spain       | 4.6% | 2.4% |     112 | 2.2%  |
| Sweden      | 7.4% | 2.2% |     137 | 5.2%  |
| Switzerland | 5.6% | 1.4% |     113 | 4.2%  |
| UK          | 4.7% | 1.6% |     117 | 3.2%  |
| USA         | 6.1% | 1.9% |     130 | 4.1%  |

r exceeded g in 16 of 16 countries, by a median
4.1 percentage points.

**Table 16. Correlation of annual real returns, pooled common sample**

|                  |   Equities |   Housing |   Government bonds |   Bills |
|:-----------------|-----------:|----------:|-------------------:|--------:|
| Equities         |       1    |      0.15 |               0.3  |    0.22 |
| Housing          |       0.15 |      1    |               0.17 |    0.32 |
| Government bonds |       0.3  |      0.17 |               1    |    0.62 |
| Bills            |       0.22 |      0.32 |               0.62 |    1    |

**Table 17. Average within-country correlation (countries with 30+ common years)**

|                  |   Equities |   Housing |   Government bonds |   Bills |
|:-----------------|-----------:|----------:|-------------------:|--------:|
| Equities         |       1    |      0.15 |               0.29 |    0.21 |
| Housing          |       0.15 |      1    |               0.15 |    0.3  |
| Government bonds |       0.29 |      0.15 |               1    |    0.63 |
| Bills            |       0.21 |      0.3  |               0.63 |    1    |

## 10. The extremes

**Table 18. The twelve worst equity years**

| country   |   year | equity   | inflation   |
|:----------|-------:|:---------|:------------|
| Japan     |   1945 | -90.3%   | 975.6%      |
| Germany   |   1948 | -90.0%   | 15.4%       |
| Germany   |   1924 | -87.4%   | 729.2%      |
| Italy     |   1945 | -72.9%   | 97.0%       |
| Finland   |   1918 | -60.8%   | 241.4%      |
| Portugal  |   1977 | -57.9%   | 33.0%       |
| Belgium   |   2008 | -57.9%   | 4.5%        |
| UK        |   1974 | -57.0%   | 15.7%       |
| Norway    |   2008 | -55.7%   | 3.8%        |
| Italy     |   1947 | -54.5%   | 62.1%       |
| Portugal  |   1976 | -53.8%   | 20.6%       |
| Finland   |   2008 | -53.1%   | 3.9%        |

**Table 19. The twelve best equity years**

| country     |   year | equity   | inflation   |
|:------------|-------:|:---------|:------------|
| Finland     |   1999 | 163.6%   | 1.3%        |
| Germany     |   1923 | 149.7%   | 1.06e+09    |
| Germany     |   1926 | 136.1%   | 0.7%        |
| Germany     |   1949 | 121.3%   | 7.0%        |
| Japan       |   1886 | 120.6%   | -11.8%      |
| Italy       |   1946 | 120.5%   | 18.0%       |
| France      |   1954 | 115.9%   | 0.0%        |
| UK          |   1975 | 103.4%   | 22.7%       |
| Germany     |   1951 | 102.3%   | 7.7%        |
| Belgium     |   1919 | 101.0%   | -37.7%      |
| Netherlands |   1940 | 100.4%   | 14.8%       |
| Portugal    |   1985 | 98.1%    | 19.6%       |

**Table 20. The twelve worst bond years**

| country   |   year | bonds   | inflation   |
|:----------|-------:|:--------|:------------|
| Germany   |   1923 | -100.0% | 1.06e+09    |
| Germany   |   1922 | -90.7%  | 1.02e+01    |
| Japan     |   1945 | -90.4%  | 975.6%      |
| Germany   |   1924 | -87.1%  | 729.2%      |
| Italy     |   1944 | -70.1%  | 344.4%      |
| Finland   |   1918 | -60.7%  | 241.4%      |
| Finland   |   1917 | -59.2%  | 94.8%       |
| Italy     |   1943 | -55.5%  | 67.7%       |
| Germany   |   1920 | -54.4%  | 145.4%      |
| Japan     |   1947 | -54.0%  | 125.3%      |
| France    |   1947 | -47.2%  | 49.2%       |
| Japan     |   1946 | -45.6%  | 90.7%       |

Real returns in hyperinflation years are unreliable: when prices rise a billion-fold within a year,
the real return depends on the exact dating of the price index and the dividend. Germany's
150% real equity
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

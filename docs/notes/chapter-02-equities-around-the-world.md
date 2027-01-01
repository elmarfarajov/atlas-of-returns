# Chapter 2: Equities around the world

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

One real unit invested in 1900 grew to 2,441 in the USA and
1,949 in Australia, but to only 0.68 in Portugal and
0.83 in France: a 3,595-fold gap between the best
and the worst market of the same century. The median market ended at 216.

**Table 1. Equities by market, 1900-2020**

| country     | local_all_years   | local   | usd   |   sharpe | max_drawdown   |   wealth_2020 |
|:------------|:------------------|:--------|:------|---------:|:---------------|--------------:|
| USA         | 6.7%              | 6.7%    | 6.7%  | 0.356337 | -51.9%         |   2440.8      |
| Australia   | 6.5%              | 6.5%    | 6.4%  | 0.424766 | -58.8%         |   1948.95     |
| Denmark     | 6.2%              | 6.2%    | 6.6%  | 0.285553 | -49.8%         |   1533.64     |
| Sweden      | 6.0%              | 6.0%    | 5.9%  | 0.337928 | -77.1%         |   1103.58     |
| Finland     | 5.1%              | 5.9%    | 6.6%  | 0.342646 | -84.5%         |    424.706    |
| Netherlands | 5.1%              | 5.1%    | 5.5%  | 0.29875  | -56.1%         |    410.568    |
| Switzerland | 4.9%              | 4.9%    | 5.8%  | 0.322581 | -62.6%         |    332.708    |
| UK          | 4.9%              | 4.9%    | 4.8%  | 0.328432 | -71.7%         |    320.312    |
| Japan       | 4.0%              | 6.2%    | 7.6%  | 0.34703  | -94.1%         |    111.097    |
| Norway      | 3.8%              | 3.8%    | 3.9%  | 0.258076 | -70.1%         |     87.5685   |
| Spain       | 3.6%              | 3.6%    | 3.7%  | 0.313207 | -85.0%         |     74.4213   |
| Germany     | 3.4%              | 3.9%    | 5.2%  | 0.305765 | -97.9%         |     60.2231   |
| Belgium     | 2.6%              | 2.6%    | 3.1%  | 0.246312 | -79.3%         |     22.5374   |
| Italy       | 1.5%              | 2.0%    | 3.5%  | 0.23252  | -85.9%         |      6.04297  |
| France      | -0.2%             | -0.0%   | 1.2%  | 0.227187 | -97.7%         |      0.831455 |
| Portugal    | -0.3%             | -0.3%   | -0.2% | 0.154719 | -98.4%         |      0.678942 |

*local_all_years: geometric mean real return in local currency, every year; local and usd: the
same over the years with dollar data (ADR 0004), so the two are comparable; sharpe: mean excess
return over bills divided by its volatility, full history; wealth_2020: real value of one unit
invested in 1900.*

## 3. In dollars: currencies and purchasing-power parity

A dollar investor earns the local return plus the change in the currency, deflated by US
inflation. Over a century, purchasing-power parity links the two: countries with higher inflation
saw their currencies fall against the dollar roughly one for one. After dropping the
14 hyperinflation and currency-reform country-years in which exchange rates and
prices are dated inconsistently (ADR 0004), the median market's dollar return was
+0.4 pp a year above its local return; the largest gap was
Italy at +1.5 pp, a long real appreciation
against the dollar.

**Table 2. Local and dollar real returns over common years**

| country     | local   | usd   |   years | difference   |
|:------------|:--------|:------|--------:|:-------------|
| Italy       | 2.0%    | 3.5%  |     119 | 1.5%         |
| Japan       | 6.2%    | 7.6%  |     118 | 1.4%         |
| Germany     | 3.9%    | 5.2%  |     113 | 1.3%         |
| France      | -0.0%   | 1.2%  |     120 | 1.2%         |
| Switzerland | 4.9%    | 5.8%  |     121 | 0.9%         |
| Finland     | 5.9%    | 6.6%  |     119 | 0.6%         |
| Belgium     | 2.6%    | 3.1%  |     121 | 0.5%         |
| Netherlands | 5.1%    | 5.5%  |     121 | 0.4%         |
| Denmark     | 6.2%    | 6.6%  |     121 | 0.4%         |
| Norway      | 3.8%    | 3.9%  |     121 | 0.1%         |
| Portugal    | -0.3%   | -0.2% |     121 | 0.1%         |
| Spain       | 3.6%    | 3.7%  |     121 | 0.1%         |
| USA         | 6.7%    | 6.7%  |     121 | 0.0%         |
| Australia   | 6.5%    | 6.4%  |     121 | -0.0%        |
| Sweden      | 6.0%    | 5.9%  |     121 | -0.1%        |
| UK          | 4.9%    | 4.8%  |     121 | -0.1%        |

**Table 3. A world portfolio in real dollars, 1900-2020**

|       |   wealth_2020 | annual   |
|:------|--------------:|:---------|
| gdp   |       2271.56 | 6.6%     |
| equal |       1487.09 | 6.2%     |
| USA   |       2440.8  | 6.7%     |

GDP weights use last year's real GDP at purchasing-power parity. The world portfolio earned
6.6% a year GDP-weighted and 6.2% equal-weighted,
close to the USA's 6.7%: the best-known market was not an outlier in
dollars, but many individual markets were far worse.

## 4. CFA model: the Gordon growth model

If dividends grow at a constant rate g and the market discounts them at r, the price is
P0 = D1 / (r − g) with D1 = D0 (1 + g), so

    r = (D0 / P0)(1 + g) + g.

Applied to history, the model says each market's return should equal its average dividend yield
plus its real dividend growth. The gap is what changing valuations (the price-dividend ratio)
added over the century.

**Table 4. The Gordon model against realised returns, 1900-2020**

| country     |   years | dividend_yield   | real_div_growth   | gordon   | realised   | gap    |
|:------------|--------:|:-----------------|:------------------|:---------|:-----------|:-------|
| Australia   |     121 | 4.59%            | 1.38%             | 6.03%    | 6.46%      | 0.43%  |
| Belgium     |     121 | 3.60%            | -1.61%            | 1.93%    | 2.61%      | 0.67%  |
| Denmark     |     121 | 4.53%            | 0.49%             | 5.05%    | 6.25%      | 1.20%  |
| Finland     |     108 | 4.73%            | 0.51%             | 5.26%    | 5.55%      | 0.28%  |
| France      |     121 | 3.45%            | -3.91%            | -0.60%   | -0.15%     | 0.45%  |
| Germany     |     118 | 3.35%            | 0.91%             | 4.30%    | 5.73%      | 1.43%  |
| Italy       |     121 | 3.63%            | -2.56%            | 0.98%    | 1.50%      | 0.52%  |
| Japan       |     118 | 3.91%            | -0.89%            | 2.98%    | 4.23%      | 1.24%  |
| Netherlands |      87 | 4.57%            | 0.85%             | 5.46%    | 6.73%      | 1.27%  |
| Norway      |     121 | 4.09%            | -0.47%            | 3.60%    | 3.77%      | 0.16%  |
| Portugal    |     100 | 3.06%            | -9.55%            | -6.78%   | 2.03%      | 8.81%  |
| Spain       |     117 | 4.31%            | -0.64%            | 3.65%    | 3.90%      | 0.25%  |
| Sweden      |     121 | 3.97%            | 1.21%             | 5.23%    | 5.96%      | 0.73%  |
| Switzerland |      85 | 3.17%            | 1.99%             | 5.22%    | 4.05%      | -1.17% |
| UK          |     121 | 4.36%            | 0.48%             | 4.86%    | 4.88%      | 0.02%  |
| USA         |     121 | 4.13%            | 1.90%             | 6.11%    | 6.66%      | 0.55%  |

Yield plus growth lands within 1.5 pp of the realised return in 15 of 16 markets.
The median gap, 0.53% a year, is the re-rating of the century; it is small next
to the dividend yield itself (4.0%). The exception is
Portugal, whose dividends collapsed after the 1974 revolution: real dividend growth
of -9.5% a year is a data history, not a steady state.

## 5. The implied equity risk premium

Turned around, the Gordon model gives the return that today's price implies. With the yield at the
end of each year and g set to the trailing 30-year growth rate, the implied real return minus the
real bond yield is the market's implied premium. Two growth assumptions bracket the answer:
real GDP growth (the CFA assumption that dividends grow with the economy) and each market's own
trailing real dividend growth.

**Table 5. The implied premium at the end of 2020**

| country     | dividend_yield   | g_gdp   | g_dividends   | real_yield   | erp_gdp   | erp_dividends   |
|:------------|:-----------------|:--------|:--------------|:-------------|:----------|:----------------|
| Australia   | 3.1%             | 2.9%    | 0.8%          | -0.6%        | 6.7%      | 4.5%            |
| Belgium     | 2.0%             | 1.6%    | 1.1%          | -1.7%        | 5.3%      | 4.8%            |
| Denmark     | 1.6%             | 1.5%    | 9.0%          | -0.9%        | 4.1%      | 11.6%           |
| Finland     | 3.5%             | 1.5%    | 4.7%          | -0.8%        | 5.9%      | 9.2%            |
| France      | 1.9%             | 1.1%    | 2.2%          | -1.1%        | 4.1%      | 5.2%            |
| Germany     | 2.5%             | 2.1%    | 3.6%          | -1.7%        | 6.3%      | 7.8%            |
| Italy       | 2.3%             | 0.3%    | 0.3%          | 0.6%         | 2.0%      | 2.0%            |
| Japan       | 2.3%             | 0.7%    | 4.3%          | -0.4%        | 3.4%      | 7.0%            |
| Netherlands | 1.4%             | 1.9%    | -0.6%         | -1.7%        | 5.1%      | 2.5%            |
| Norway      | 3.7%             | 2.2%    | 7.6%          | -1.8%        | 7.8%      | 13.4%           |
| Portugal    |                  | 1.1%    |               | -0.3%        |           |                 |
| Spain       | 2.7%             | 1.7%    | 1.8%          | -0.4%        | 4.8%      | 5.0%            |
| Sweden      | 1.4%             | 2.0%    | 4.5%          | -1.4%        | 4.8%      | 7.4%            |
| Switzerland | 3.2%             | 1.4%    | 6.8%          | -0.7%        | 5.3%      | 10.9%           |
| UK          | 3.1%             | 1.7%    | 0.0%          | -1.0%        | 5.8%      | 4.1%            |
| USA         | 1.8%             | 2.2%    | 3.1%          | -0.9%        | 4.9%      | 5.9%            |

At the end of 2020 the median implied premium was 5.1% with GDP growth and
5.9% with dividend growth. The two agree for the large markets but
diverge where past dividend growth was unusual: Norway (7.6% a year over
30 years) and Denmark (9.0%) would imply double-digit premia. Real
bond yields were negative in 15 of 16 markets
(median -0.9%), which adds that much to every premium; the implied real
equity return itself was a median 4.1%.

**Table 6. Median implied premium across markets, selected years**

|   year | gdp   | dividends   |
|-------:|:------|:------------|
|   1900 | 5.3%  | 2.9%        |
|   1910 | 4.5%  | 4.3%        |
|   1920 | 20.8% | 18.5%       |
|   1929 | 2.3%  | -2.1%       |
|   1938 | 5.2%  | 2.2%        |
|   1950 | 7.2%  | 1.4%        |
|   1960 | 3.9%  | 0.6%        |
|   1970 | 4.7%  | 0.4%        |
|   1980 | 6.9%  | 2.5%        |
|   1990 | 0.8%  | -4.7%       |
|   2000 | 0.8%  | -0.5%       |
|   2008 | 4.1%  | 4.8%        |
|   2010 | 3.6%  | 4.8%        |
|   2020 | 5.1%  | 5.9%        |

**Table 7. Implied premium by market and decade (GDP growth; median within the decade)**

| country     | 1900   | 1910   | 1920   | 1930   | 1940   | 1950   | 1960   | 1970   | 1980   | 1990   | 2000   | 2010   | 2020   |
|:------------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|:-------|
| Australia   | 5%     | 8%     | 4%     | 2%     | 8%     | 12%    | 5%     | 11%    | 4%     | 3%     | 5%     | 7%     | 7%     |
| Belgium     | 5%     | 6%     | 8%     | 0%     | -3%    | 2%     | 2%     | 8%     | 4%     | 1%     | 2%     | 5%     | 5%     |
| Denmark     | 6%     | 10%    | 3%     | 4%     | 8%     | 7%     | 6%     | 6%     | 1%     | -1%    | 2%     | 4%     | 4%     |
| Finland     |        | 5%     | 5%     | 1%     |        | -1%    | 4%     | 11%    | 7%     | -0%    | 4%     | 6%     | 6%     |
| France      | 2%     | 4%     | 11%    | 3%     | 15%    | 3%     | 4%     | 11%    | 6%     | 1%     | 3%     | 5%     | 4%     |
| Germany     | 5%     | 6%     | 6%     | 1%     | 3%     | 1%     | 1%     | 3%     | 3%     | 2%     | 3%     | 6%     | 6%     |
| Italy       | 2%     | 4%     | 6%     | -2%    | 10%    | 5%     | 5%     | 9%     | 6%     | 0%     | 4%     | 3%     | 2%     |
| Japan       | 8%     | 6%     | 2%     | 2%     | 15%    | 7%     | 7%     | 10%    | 5%     | 4%     | 2%     | 3%     | 3%     |
| Netherlands | 6%     | 8%     |        |        |        | 7%     | 5%     | 12%    | 5%     | 3%     | 4%     | 5%     | 5%     |
| Norway      | 4%     | 7%     | 1%     | 3%     | 7%     | 7%     | 6%     | 8%     | 4%     | 2%     | 4%     | 7%     | 8%     |
| Portugal    | 2%     | 4%     | 9%     | -1%    | 8%     | 4%     | 4%     | 6%     | 10%    |        | 4%     | 1%     |        |
| Spain       | 2%     | 3%     | 1%     | 0%     | 14%    | 7%     | 11%    | 14%    | 11%    | 3%     | 7%     | 6%     | 5%     |
| Sweden      | 4%     | 6%     | 2%     | 3%     | 8%     | 8%     | 5%     | 8%     | 2%     | -0%    | 3%     | 5%     | 5%     |
| Switzerland | 4%     | 7%     | -0%    |        |        |        | 4%     | 7%     | 5%     | 2%     | 2%     | 4%     | 5%     |
| UK          | 4%     | 4%     | 0%     | 0%     | 9%     | 8%     | 4%     | 7%     | 4%     | 2%     | 3%     | 6%     | 6%     |
| USA         | 6%     | 7%     | 6%     | 4%     | 12%    | 7%     | 5%     | 6%     | 3%     | 2%     | 3%     | 4%     | 5%     |

Across markets the premium was highest in the 1940s (8.3%) and
lowest in the 1930s (1.2%). Year by year, the median premium
was only 0.8% in 1990 and 0.8% in 2000, when
prices were high relative to dividends and real bond yields were positive.

## 6. Do dividend yields forecast returns?

Regressing the next h-year annualised real log return on today's log dividend yield, with each
market's own average removed (fixed effects), asks whether a market that is cheap relative to its
own history then does better. Windows overlap, so standard errors use Newey-West weights within
each market with h lags.

**Table 8. Pooled predictive regressions**

|   horizon |    n |   countries |   slope |   t_stat | r2   |
|----------:|-----:|------------:|--------:|---------:|:-----|
|         1 | 2138 |          16 |   0.051 |     3.51 | 1.3% |
|         2 | 2122 |          16 |   0.06  |     5.31 | 3.4% |
|         3 | 2106 |          16 |   0.058 |     5.33 | 4.9% |
|         5 | 2074 |          16 |   0.046 |     4.29 | 5.2% |
|         7 | 2040 |          16 |   0.034 |     3.89 | 4.4% |
|        10 | 1989 |          16 |   0.023 |     3.06 | 3.0% |
|        15 | 1904 |          16 |   0.016 |     2.72 | 2.7% |

The slope is positive and significant at every horizon (t-statistics 2.7 to
5.3), but the yield explains at most 5% of the variation.
Cheapness tilts the odds; it does not time the market. Two caveats: the yield is persistent, so
slopes are biased upward in small samples (Stambaugh 1999), and the overlap-robust t-statistics
are generous.

**Table 9. Ten-year predictive regression market by market**

|             |   slope_10y |   t_10y | r2_10y   |
|:------------|------------:|--------:|:---------|
| Australia   |       0.121 |    5.14 | 45.4%    |
| Belgium     |      -0.001 |   -0.06 | 0.0%     |
| Denmark     |      -0.018 |   -2.5  | 8.3%     |
| Finland     |       0.006 |    0.16 | 0.1%     |
| France      |       0.092 |    6.31 | 24.4%    |
| Germany     |      -0.006 |   -0.22 | 0.2%     |
| Italy       |       0.011 |    0.61 | 0.5%     |
| Japan       |       0.025 |    2.09 | 11.0%    |
| Netherlands |       0.041 |    1.31 | 5.6%     |
| Norway      |       0.002 |    0.09 | 0.0%     |
| Portugal    |       0.043 |    1.58 | 10.0%    |
| Spain       |       0.063 |    2.4  | 15.6%    |
| Sweden      |      -0.029 |   -1.6  | 2.8%     |
| Switzerland |       0.016 |    0.72 | 2.4%     |
| UK          |       0.064 |    2.69 | 15.0%    |
| USA         |       0.043 |    3.21 | 15.5%    |

The slope is positive in 12 of 16 markets.

## 7. Does economic growth pay shareholders?

**Table 10. Growth and returns, 1900-2020 (geometric means)**

| country     | gdp_growth   | gdp_pc_growth   | equity   | div_growth   |
|:------------|:-------------|:----------------|:---------|:-------------|
| Australia   | 3.3%         | 1.6%            | 6.5%     | 1.4%         |
| Belgium     | 2.0%         | 1.6%            | 2.6%     | -1.6%        |
| Denmark     | 2.5%         | 1.8%            | 6.2%     | 0.5%         |
| Finland     | 2.9%         | 2.3%            | 5.1%     | 0.5%         |
| France      | 2.1%         | 1.7%            | -0.2%    | -3.9%        |
| Germany     | 2.1%         | 1.7%            | 3.4%     | 0.9%         |
| Italy       | 2.3%         | 1.9%            | 1.5%     | -2.6%        |
| Japan       | 3.4%         | 2.5%            | 4.0%     | -0.9%        |
| Netherlands | 2.7%         | 1.7%            | 5.1%     | 0.8%         |
| Norway      | 3.0%         | 2.3%            | 3.8%     | -0.5%        |
| Portugal    | 2.6%         | 2.0%            | -0.3%    | -9.5%        |
| Spain       | 2.7%         | 1.9%            | 3.6%     | -0.6%        |
| Sweden      | 2.7%         | 2.1%            | 6.0%     | 1.2%         |
| Switzerland | 2.1%         | 1.3%            | 4.9%     | 2.0%         |
| UK          | 1.8%         | 1.4%            | 4.9%     | 0.5%         |
| USA         | 3.0%         | 1.8%            | 6.7%     | 1.9%         |

Across markets, total real GDP growth correlates at +0.37 with real equity returns, but
per-capita growth at -0.06, and per-capita growth with real dividend growth at -0.22.
The positive link with total GDP therefore runs through population growth, which is
financed partly by new firms and new shares; growth in income per person did not show up in
existing shareholders' dividends. This is Ritter's (2005) finding,
here over 120 years: what matters is dividends per existing share, not the economy.

## 8. The worst falls

**Table 11. Maximum real drawdown since 1870**

| country     | max_drawdown   |   peak |   trough |   recovered |   years_underwater | still_under   |
|:------------|:---------------|-------:|---------:|------------:|-------------------:|:--------------|
| Portugal    | -98.4%         |   1973 |     1984 |         nan |                 47 | True          |
| Germany     | -97.9%         |   1923 |     1948 |        1960 |                 37 | False         |
| France      | -97.7%         |   1942 |     1977 |         nan |                 78 | True          |
| Japan       | -94.1%         |   1937 |     1948 |        1961 |                 24 | False         |
| Italy       | -85.9%         |   1961 |     1977 |        1998 |                 37 | False         |
| Spain       | -85.0%         |   1973 |     1980 |        1996 |                 23 | False         |
| Finland     | -84.5%         |   1916 |     1921 |        1935 |                 19 | False         |
| Belgium     | -79.3%         |   1910 |     1918 |        1928 |                 18 | False         |
| Sweden      | -77.1%         |   1912 |     1921 |        1945 |                 33 | False         |
| UK          | -71.7%         |   1972 |     1974 |        1983 |                 11 | False         |
| Norway      | -70.1%         |   1916 |     1921 |        1934 |                 18 | False         |
| Switzerland | -62.6%         |   1914 |     1921 |        1926 |                 12 | False         |
| Australia   | -58.8%         |   1969 |     1974 |        1980 |                 11 | False         |
| Netherlands | -56.1%         |   1999 |     2008 |        2017 |                 18 | False         |
| USA         | -51.9%         |   1928 |     1932 |        1935 |                  7 | False         |
| Denmark     | -49.8%         |   2007 |     2008 |        2013 |                  6 | False         |

Portugal lost 98% in real terms;
2 markets (Portugal, France) had still not regained
their real peak by 2020. The US drawdown of the 1930s, 52% and
7 years to recover, is the mildest but one.

**Table 12. Market-years with a real loss of 20% or more, by decade**

| country     |   1900 |   1910 |   1920 |   1930 |   1940 |   1950 |   1960 |   1970 |   1980 |   1990 |   2000 |   2010 |   2020 |
|:------------|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| Australia   |      0 |      0 |      0 |      1 |      0 |      2 |      0 |      2 |      1 |      1 |      1 |      0 |      0 |
| Belgium     |      0 |      3 |      2 |      3 |      2 |      1 |      1 |      1 |      0 |      1 |      2 |      1 |      0 |
| Denmark     |      0 |      0 |      1 |      0 |      0 |      0 |      1 |      1 |      0 |      0 |      2 |      0 |      0 |
| Finland     |      0 |      3 |      1 |      0 |      3 |      1 |      0 |      3 |      1 |      2 |      3 |      1 |      0 |
| France      |      0 |      1 |      1 |      3 |      6 |      2 |      1 |      2 |      2 |      1 |      3 |      0 |      0 |
| Germany     |      0 |      1 |      4 |      2 |      1 |      0 |      1 |      2 |      1 |      0 |      2 |      0 |      0 |
| Italy       |      0 |      0 |      3 |      0 |      3 |      0 |      1 |      4 |      2 |      1 |      3 |      1 |      0 |
| Japan       |      3 |      1 |      0 |      0 |      2 |      1 |      0 |      1 |      0 |      1 |      3 |      0 |      0 |
| Netherlands |      0 |      0 |      1 |      2 |      2 |      0 |      0 |      2 |      0 |      0 |      3 |      0 |      0 |
| Norway      |      0 |      1 |      2 |      0 |      0 |      0 |      1 |      4 |      1 |      1 |      2 |      0 |      0 |
| Portugal    |      0 |      1 |      3 |      0 |      1 |      0 |      0 |      5 |      4 |      1 |      3 |      2 |      0 |
| Spain       |      0 |      1 |      0 |      1 |      1 |      1 |      0 |      4 |      0 |      0 |      2 |      0 |      0 |
| Sweden      |      0 |      4 |      1 |      3 |      0 |      0 |      1 |      2 |      0 |      1 |      2 |      0 |      0 |
| Switzerland |      0 |      1 |      0 |      1 |      0 |      0 |      1 |      2 |      1 |      1 |      3 |      0 |      0 |
| UK          |      0 |      0 |      1 |      0 |      0 |      0 |      0 |      2 |      0 |      0 |      2 |      0 |      0 |
| USA         |      1 |      1 |      1 |      3 |      0 |      0 |      0 |      2 |      0 |      0 |      2 |      0 |      0 |

**Table 13. Thirty-year real returns: worst, median and best window**

| country     | min   | median   | max   |
|:------------|:------|:---------|:------|
| Australia   | 2.5%  | 7.0%     | 10.2% |
| Belgium     | -3.3% | 2.7%     | 10.2% |
| Denmark     | 2.5%  | 5.2%     | 10.7% |
| Finland     | -2.4% | 5.0%     | 14.4% |
| France      | -9.2% | -0.7%    | 9.5%  |
| Germany     | -6.3% | 5.1%     | 13.8% |
| Italy       | -3.1% | 1.6%     | 8.7%  |
| Japan       | -4.8% | 5.7%     | 12.5% |
| Netherlands | -0.3% | 5.6%     | 11.1% |
| Norway      | -1.9% | 3.2%     | 11.3% |
| Portugal    | -8.6% | 0.6%     | 6.7%  |
| Spain       | -0.3% | 3.6%     | 10.9% |
| Sweden      | -1.1% | 6.3%     | 13.1% |
| Switzerland | 1.0%  | 5.2%     | 8.5%  |
| UK          | 0.9%  | 5.3%     | 11.2% |
| USA         | 3.4%  | 6.7%     | 10.3% |

## 9. Markets move together

**Table 14. Average pairwise correlation of real dollar returns, trailing 25 years**

|      |   correlation |
|-----:|--------------:|
| 1900 |          0.31 |
| 1920 |          0.51 |
| 1940 |          0.46 |
| 1960 |          0.27 |
| 1980 |          0.26 |
| 2000 |          0.42 |
| 2010 |          0.62 |
| 2020 |          0.71 |

**Table 15. Cross-country spread of annual real returns, median by decade**

|   year | median spread   |
|-------:|:----------------|
|   1900 | 9.7%            |
|   1910 | 12.8%           |
|   1920 | 21.9%           |
|   1930 | 15.9%           |
|   1940 | 24.8%           |
|   1950 | 21.3%           |
|   1960 | 13.7%           |
|   1970 | 17.8%           |
|   1980 | 25.4%           |
|   1990 | 13.5%           |
|   2000 | 9.1%            |
|   2010 | 8.9%            |
|   2020 | 11.3%           |

The average correlation rose from 0.31 in 1900 to 0.71 in
2020, and the cross-country spread of returns narrowed: international
diversification still pays, but less than in the first half of the century.

## 10. Limits

* **Survivorship.** All sixteen markets survived; Russia (1917) and China (1949), where equity
  investors lost everything, are not in the database. Cross-market averages are biased upward.
* **Dollar returns** drop 14 country-years of hyperinflation and currency reform
  (Finland 1918, Finland 1919, France 1946, Germany 1919, Germany 1920, Germany 1922, Germany 1923, Germany 1924, Germany 1949, Italy 1942, Italy 1944, Japan 1945, Japan 1946, Japan 1947).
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

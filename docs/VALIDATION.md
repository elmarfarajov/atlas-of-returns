# Validation

Output of `atlas validate` with the JST R6 file present (2027-01-01).

```
[PASS] real returns match a brute-force CPI deflation: max error 2.2e-16
[PASS] equity building blocks sum to the total: 3 countries, max error 1.4e-17
[PASS] housing rent + price sum to the total: max error 1.4e-17
[PASS] longest run breaks at gaps in data and in years: rows [3, 4, 5]
[PASS] volatility drag a - s^2/2 approximates the geometric mean: gap 0.0010 at vol 0.16
[PASS] shortfall odds match a loop over windows: 0.1636 vs 0.1636
[PASS] JST housing identity tr = capgain + rent: max gap 3.4e-08 over 1,909 rows
[PASS] JST equity identity tr = capgain + dividend: 183 of 2,163 rows differ by more than 1 pp (median 1.1e-08)
[PASS] JST coverage: 16 countries with at least one return series
9 checks, 0 failed
```

The equity identity check reports rather than enforces: `eq_tr` is spliced from several historical sources and does not always equal `eq_capgain + eq_div_rtn`. The atlas uses `eq_tr` as published. The check fails only if more than 10% of rows differ by more than one percentage point.

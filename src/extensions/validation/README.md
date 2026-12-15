# Does claims pressure predict payroll losses?

**Not reliably in this test.** The added interaction cut average error by only 0.0072 log points, with plausible differences on either side of zero. A forecast that assumed the historical average rate of payroll growth was substantially more accurate. The result does not support treating claims pressure as a general macroeconomic law.

This is a new-outcome robustness check for the signed claims interaction, using a U.S. establishment survey rather than the national household unemployment series. The pre-analysis plan was saved and hashed locally before this outcome was fetched and before any results were compared. It was not publicly preregistered. The original U.S. unemployment screen was already known. The time periods, country and claims inputs overlap, so this is not an independent new economic environment. Nonfarm payrolls measure **jobs**, not unique workers. Annual establishment benchmarks draw on unemployment insurance tax records, which differ from benefit claims. See the [BLS survey overview](https://www.bls.gov/web/empsit/cesprog.htm) and [benchmark methodology](https://www.bls.gov/web/empsit/cesfaq.htm).

## Design

Data vintages are reconstructed using the 15th of the month after each observation month. The forecast target is 100 times the natural log of current payrolls divided by payrolls six reference months later, using each endpoint as it appeared at its own cutoff. Positive values are losses; one log point is approximately a 1% payroll change for small movements. This is not a change in the unemployment rate or six full months of lead time from publication. Benchmark revisions can affect the change.

In the fixed model, **m** is the previous three months' cumulative log loss on the same scale. **x** compares the last four weeks of initial claims with the preceding 13. **p** compares the ratio of average continuing to average initial claims for the *prior* four weeks with that ratio in the 13 weeks before those. Both are log changes capped at ±ln(2). See [protocol.md](protocol.md) for the exact sequence, timing, controls, and decision criterion.

Fitted once on 501 months from January 1968 to September 2009, with labels through March 2010 as of April 15, 2010:

    Predicted payroll loss = −0.2820 + 1.2537 m + 4.1596 x + 0.2084 p + 13.8894 xp.

Only the functional form transfers from the original unemployment model. These payroll coefficients are newly estimated on the initial training sample, then kept fixed. The matched additive model was fitted independently without the product. The historical mean was a constant −0.7833 log points (growth).

## Out-of-sample evidence

175 common monthly forecast origins, March 2010 through December 2024, including the pandemic. March and September 2013 were omitted because September 2013 payrolls were unavailable by October 15 in the archive. December 2017 was omitted because the December 30 continuing claims observation was unavailable by January 15, 2018 for the current-claims comparator. No interpolation, substitution or selective omission.

| Fixed model | MAE | RMSE |
|---|---:|---:|
| Historical mean (drift) | 0.8462 | 2.3282 |
| Zero change | 1.3828 | 2.4218 |
| Payroll momentum alone | 1.1826 | 3.9112 |
| Six monthly payroll changes | 1.1844 | 4.2172 |
| Momentum and initial claims | 1.2051 | 3.7928 |
| Momentum and recent initial + continuing claims | 1.2097 | 3.8008 |
| Matched additive: m, x, p | 1.2054 | 3.7934 |
| Signed pressure: m, x, p, xp | 1.1982 | 3.5861 |

MAE is mean absolute error; RMSE gives large misses extra weight. Smaller is better. Error is in 100 × natural-log units. The pressure model's MAE was about **42% higher** than drift's.

The primary gain (additive MAE minus pressure MAE) was +0.00718, or +0.60% of additive MAE. The paired calendar-block bootstrap 95% interval was **−0.0892 to +0.1168** (12 months; 5,000 replicates). Six and 24 months also spanned zero. The coefficient was positive, but neither the lower-bound criterion nor beating drift was met. Positive coefficient does not imply reliable forecast value.

| Period of forecast origins | n | Drift MAE | Additive MAE | Pressure MAE |
|---|---:|---:|---:|---:|
| Mar 2010–Aug 2019 | 111 | 0.2290 | 0.2631 | 0.2653 |
| Sep 2019–Dec 2021, including horizons crossing pandemic onset | 28 | 3.8576 | 5.9132 | 5.8908 |
| Jan 2022–Dec 2024 | 36 | 0.4072 | 0.4491 | 0.4251 |

All six nonoverlapping calendar offsets were recorded: the interaction improved three and worsened three. Revisions checked by measuring both payroll endpoints at the later cutoff gave a gain of +0.0090 (95% interval −0.0882 to +0.1180). Recursive fitting gave +0.0257 (−0.0710 to +0.1293). Neither overturns the primary result. A distinct diagnostic directly transferred unemployment-model coefficients fitted on the initial vintage; its rank correlation with subsequent payroll losses was 0.400, versus 0.327 for additive and 0.393 for unemployment AR(6). This is a ranking test, not an accurate magnitude forecast. Observations overlap; the bootstrap is descriptive rather than proof of stability.

## Reproduction

- Run `python payroll_test.py` beside the bundled data, then `python verify.py`. The analysis requires NumPy and pandas. Tested on Python 3.12.16, NumPy 2.3.5 and pandas 2.2.3. No internet is needed. The second script uses only the standard library, independently reconstructs every fixed payroll training and test row, checks the OLS normal equations and omissions, and verifies fixed-model predictions and aggregate MAE and RMSE.
- [results.json](results.json) includes full-precision estimates, differences, intervals and diagnostics. [predictions.json](predictions.json) has one row per scored month: y = observed loss; same_vintage_y = revised-base diagnostic; fixed_*, recursive_* and transfer_* are forecasts. Fields d0 to d5 are monthly log losses ending in t to t−5. The original protocol and pre-run scripts are identified by [frozen.sha256](frozen.sha256). Check with `sha256sum -c frozen.sha256`.
- To fetch fresh public records without overwriting the snapshots, use `python retrieve.py new_data`, then `python payroll_test.py new_data new_results`. ALFRED may change its access form or archive. Compare uncompressed CSV hashes in both results files before treating a run as identical. The archived vintages are retrospective reconstructions, not a live strategy.

**Source credits.** U.S. Bureau of Labor Statistics: [All Employees, Total Nonfarm (PAYEMS)](https://alfred.stlouisfed.org/series?seid=PAYEMS) and [Unemployment Rate (UNRATE)](https://alfred.stlouisfed.org/series?seid=UNRATE). U.S. Employment and Training Administration: [Initial Claims (ICSA)](https://alfred.stlouisfed.org/series?seid=ICSA), [Continued Claims (CCSA)](https://alfred.stlouisfed.org/series?seid=CCSA). Retrieved via ALFRED, Federal Reserve Bank of St. Louis, December 15, 2026 UTC. Original archive metadata retained in each ZIP; [terms](https://fred.stlouisfed.org/legal). This study and its interpretations are not endorsed by any data provider.

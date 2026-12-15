# Monetary transmission: two separate negative screens

**Decision:** no A candidate qualified for final validation. The apparent success of the joint housing-pressure term against one model does not survive comparison with a simpler control. In the overnight market, no change was particularly hard to beat. This is evidence against these forecasting specifications, not a test of whether monetary policy matters.

## Run and inspect

Run in this directory with Python 3.12, NumPy 2.3.5 and pandas 2.2.3 (versions tested). File paths in the scripts are resolved relative to the scripts. No keys or paid feeds are required.

```bash
sha256sum -c protocol.sha256 -c screen.sha256
python screen.py --download
sha256sum -c sources.sha256
(cd funding && sha256sum -c protocol.sha256 -c funding.sha256)
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python funding/funding.py --download
(cd funding && sha256sum -c sources.sha256)
```

With verified local files, omit both `--download` flags for offline replay. Scripts write their own `results/` directories. Do not use optimized Python (`-O`), which disables assertions. Raw data are not redistributed. Each code path checks the local protocol and source bytes before fitting. A revised historical feed or even a format change can invalidate a download. Stop on a mismatch; do not silently re-hash a new version and call it the original. See [source record](SOURCES.md), [funding notice](funding/NOTICE.md) and [parser log](funding/implementation.md).

The two [rent](protocol.md) and [funding](funding/protocol.md) documents specify all predictors, controls, horizons, screening gates, train/test masks and prospective holdout rules. They were locally locked and sent to the coordinator and independent estimator before the respective fits, not registered with an external authority. Both designs share the mechanism-level prior of monetary transmission but have different frequency, outcome, information set, benchmark hierarchy and economic unit. Never combine their losses into a common average.

## A1 and A2: when purchase costs push would-be buyers toward leases

The payment on one unit of principal solves \(1=F\sum_{j=1}^{360}(1+i/1200)^{-j}\) for a quoted positive annual percentage rate \(i\). Thus \(F=(i/1200)/(1-(1+i/1200)^{-360})\). With fixed loan fraction, the change in log principal-and-interest payments relative to rent equals the sum of house-price growth relative to rent \(g\) and payment-factor growth \(f\). The identifying restriction is a hypothetical fixed loan fraction, **not** an observed loan, down payment, affordability ratio, user cost or credit cutoff.

The common model already contains \(g,f,g_+,f_+\), where \(a_+=\max(a,0)\). A1 tests extra **offset** when these movements oppose each other: \((g+f)_+-g_+-f_+=-\min(g_+,(-f)_+)-\min((-g)_+,f_+)\). A2 instead tests **reinforcement** when neither margin relieves pressure: \(\min(g_+,f_+)\). A1 and A2 enter separately. Theory motivates positive coefficients on these signed basis functions, not causal effects.

| Forecast (72 quarterly origins) | MAE, 100 log points | RMSE |
|---|---:|---:|
| Repeat last annual growth | 0.69685 | 0.94827 |
| 20-quarter mean | 0.87213 | 1.13028 |
| Direct AR | 0.58145 | 0.86023 |
| Rent lags, headline CPI and current payment-factor growth | **0.48820** | **0.69334** |
| Linear plus delayed price and finance inputs | 0.59057 | 0.76699 |
| Matched separate hinges | 0.60384 | 0.81686 |
| A1 offset | 0.60400 | 0.81322 |
| A2 reinforcement | 0.58744 | 0.80037 |

A2 beat the matched model in 48 of 72 quarters, and its estimated slope was positive in all 72 expanding fits. Yet it raised MAE by 20.33% against the simpler macro control. Its matched loss difference was −0.01640 (one-sided HAC p=0.0485 **for that contrast alone**; two-sided 95% basic 8-quarter block interval −0.03253 to +0.00465). There were only 15 active quarters. Roughly 93% of its net matched gain was on inactive rows, where re-estimating other slopes mattered. Its final expanding-window slope, 0.0831, has an approximate HAC(4) 95% interval [−0.0026, 0.1688]. The positive coefficient and isolated small p-value do not establish a reliable signal. A1's slope was positive in 45 of 72 fits, short of the sign threshold. The two conjunction tests each had Holm-adjusted p=1.

The target is the four-quarter growth of the average rent index. This is a historical replay using current-source values. The FHFA index is revised, includes appraisal data, and was not historically available over the entire training span. The second-month issue proxy deliberately ignores any next-quarter CPI reading already released; the common input cap makes model clocks comparable but cannot make this a real-time horse race. Geography, listing turnover, vacancy, financing eligibility and heterogeneous local supply are not observed.

## A3 and A4: cross-market pressure and overnight spreads

The dependent variable is the **difference**, in basis points, between the New York Fed's Secured Overnight Financing Rate and Effective Federal Funds Rate. For origin effective date \(t\) the forecast uses data through \(t\), issued hypothetically at 16:00 ET on the next common business date for the subsequent common transaction date. It is not a two-full-day trading forecast. [Provider notice](funding/NOTICE.md) applies to the derived information below.

A3 takes the middle of zero and two spreads' deviations from their own 20-date medians. This is signed overlap: zero if signs differ, otherwise the smaller absolute move with its sign retained. The tri-party pool is nested in the broader pool, and both spreads subtract the same unsecured rate. Overlap is not independent confirmation and need not identify funding scarcity. A4 instead interacts a centered SOFR-minus-BGCR wedge with a change relative to normal in the share of reported volume not in BGCR. That share is derived from rounded aggregate volume; median-rate differences are not weighted averages of venue rates. All direct regressions adjust for calendar pressure and are fitted with a fixed Huber algorithm. See [exact design](funding/protocol.md).

| Forecast (996 effective-date origins) | MAE, bp | RMSE, bp |
|---|---:|---:|
| Repeat last spread | **0.87651** | 2.27458 |
| Five-date median | 0.97892 | **2.03853** |
| Direct AR and calendar | 1.21337 | 2.36921 |
| Linear market controls | 1.20383 | 2.37656 |
| Matched additional magnitudes | 1.10134 | 2.19446 |
| A3 signed overlap | 1.09979 | 2.21223 |
| A4 volume modulation | 1.10202 | 2.19754 |

A3's slope was negative in **all 996** fits. A4's positive slope in 995 fits did not imply usefulness. Their MAE penalties versus persistence were 0.22328 and 0.22552 bp, respectively, with 20-observation basic 95% intervals [0.12315, 0.33190] and [0.12062, 0.34167]. Both lost on MAE in every development calendar year; neither beat the five-day median on pooled RMSE. A3's 0.14% matched gain was negligible and reversed for the 359 active dates. Both conjunction tests had Holm-adjusted p=1.

The calendar approximates holidays by skipping weekends only. Public releases are not the same as a contemporaneous market quote set. The overnight data are historical snapshots, not a certified file of first prints. Two provider records lack reported SOFR quartiles; these are excluded as common model origins, not removed from the underlying rate calendar. Thus parity and HAC/block lags are indexed by **scored rows** and differ from raw date offsets across one development gap. The final reserve spans a documented November 2024 methodology change. No final dates were evaluated here.

## Files, replication and next steps

Within either results directory: `development.csv` gives every common origin, target endpoint, actual, forecasts, training counts, candidate slopes, indicators and neutralizations; `scores.csv` includes phases and offsets; `coefficients.csv` contains the last rent fit with approximate HAC diagnostics, or year-end snapshots of robust funding fits without nominal OLS inference; `comparisons.csv` contains signed loss differences (negative favors candidate), synchronized block and HAC intervals, single-comparison p-values and leave-year ranges; `ablation.csv` compares fixed-slope neutralization against refitting; `gate.json` records every decision. The p-values are diagnostics on dependent observations, with local two-candidate corrections, not evidence of family-wide power or independence across research branches.

The independent econometrics worker rebuilt 576 rent and 6,972 funding forecasts in R from the source files. Maximum absolute discrepancies across those main forecasts were below 2.30e−13 log points and 4.87e−13 bp. This is internal AI computational replication; it does not remedy predictive failure or constitute human peer review.

**Backlog, not a retest:** collect independently released, geographically disaggregated lease-reset counts and housing-stock controls before testing actual substitution pathways. For funding, obtain a legally accessible venue-level quote or quantity outside the nested Treasury repo pools; distinguish the common unsecured-rate move from independently observed collateral demand. Require a new lock with a genuinely later or geographically independent exercise. Do not turn these four rejected screens into a positive claim by changing the horizon, sign, metric or comparator.

# Duration carryover gap | U.S. internal screen

**Decision: do not advance candidate B on this evidence.** It missed both local screening conditions: a positive coefficient on the proposed gap and a reduction of at least 1% in internal mean absolute error relative to the model that drops only that gap. The contemporaneous-shares benchmark had the smallest mean absolute error of these seven models; that result is exploratory and is not a successful result for B.

## Question and evidence

Does the composition of unemployment by elapsed duration add information about the six-month change in the U.S. unemployment rate? We use the seasonally adjusted monthly [unemployed](https://fred.stlouisfed.org/series/UNEMPLOY), [civilian labor force](https://fred.stlouisfed.org/series/CLF16OV), [unemployed 15 weeks and over](https://fred.stlouisfed.org/series/UEMP15OV) and [unemployed 27 weeks and over](https://fred.stlouisfed.org/series/UEMP27OV) counts from the BLS Current Population Survey via FRED. Each server-bounded extract contains exactly January 1994 to December 2019, 312 observations. Source queries and checksums are in raw/manifest.json. These are revised historical estimates, not original releases. The [BLS duration methodology note](https://www.bls.gov/cps/duration.htm) explains why the 2011 upper-limit change affected mean reported duration, not these duration-group distributions.

Write U, F, D and L for these four counts. Let u = 100 U/F, m = u(t) − u(t−3), A = ln[D(t)/U(t−3)] and G = ln[L(t)/D(t−3)] − A. The fixed fitted projection, in percentage points, was:

    predicted u(t+6) − u(t) = −0.22849 + 1.29938 m − 0.34178 A − 0.15763 G.

The coefficient on G was negative rather than positive, with Newey–West six-lag SE 1.19574 and 95% interval [−2.50123, 2.18597] (two-sided p = .895). This is imprecise evidence, not proof of a negative economic effect.

Exactly, G = ln[L(t)/D(t)] − ln[D(t−3)/U(t−3)]. In other words, G contrasts two duration shares measured in different months. It does not follow the same workers, measure the probability of staying unemployed, isolate departures into jobs, or align three calendar months exactly with either duration threshold. An influx of short spells can change a denominator even absent a change in individual prospects.

## Fixed internal benchmark

Training uses 151 monthly origins from December 1996 to June 2009 with the last target ending December 2009. Coefficients stay fixed. Internal selection uses 114 origins from January 2010 through June 2019; target observations end in December 2019. No later U.S. or Canadian observations enter this exercise. Score units are unemployment percentage points. Forecasts at overlapping horizons are dependent.

| Forecast | MAE | RMSE |
|:--|--:|--:|
| Proposed B: m, A, G | 0.283729 | 0.361074 |
| Drop G: m, A | 0.284893 | 0.361735 |
| Current shares: m, D/U, L/U | 0.274289 | 0.371140 |
| Direct AR: six monthly changes | 0.281898 | 0.367230 |
| Aggregate: m, gap to 36-month mean | 0.323468 | 0.406383 |
| No change | 0.333068 | 0.392006 |
| Historical drift | 0.506558 | 0.552474 |

Candidate MAE minus drop-G MAE was −0.001165 points, only a 0.409% reduction. Its paired 12-month circular block-bootstrap interval was [−0.003249, 0.000853] (5,000 draws); the lag-6 HAC interval was [−0.003428, 0.001099]. Both include zero. The intervals condition on the initial fits, not the entire research and selection process. The score period is mainly a recovery and expansion and contains relatively few independent multi-month blocks. The leading MAE and RMSE models differ.

## Separate post-screen observation

The already specified benchmark using current shares gives:

    predicted change = 0.210153 + 1.228086 m + 1.381896 D/U − 3.304372 L/U.

Both shares are fractions of all unemployed people. Since L is contained in D, the same equation puts +1.381896 on the 15–26 week share and −1.922475 on the 27+ week share relative to the under-15-week share. Neither original share coefficient is estimated precisely. A rise in the intermediate-duration group can reflect past inflows aging, while a high long-duration share can also occur when fresh inflows decline. This is a tentative interpretation after seeing the scores, not a prespecified sign prediction.

Secondary paired comparisons below use only the recorded predictions, not a new fit. Here positive numbers denote an improvement by current shares (rival MAE less current-shares MAE), reversing the candidate-minus-rival loss convention of the main table in scores.json.

| Rival | MAE improvement | 12-month block 95% interval |
|:--|--:|:--|
| Direct AR | 0.007609 | [−0.038685, 0.052453] |
| No change | 0.058779 | [−0.024847, 0.148829] |
| Aggregate m and gap | 0.049180 | [0.005708, 0.092279] |
| m and A | 0.010605 | [−0.022084, 0.040664] |
| Proposed B | 0.009440 | [−0.022260, 0.038224] |

The aggregate comparator's HAC interval [−0.001841, 0.100200] crosses zero. There was no matched momentum-only fit. No alternative was fitted after inspection. A separate test of current shares would need a fresh frozen protocol and independent data; selection as the best in-sample-period MAE benchmark does not confer validation.

## Reproducing the archived run

With Python 3.12, NumPy 2.3.5, pandas 2.2.3 and SciPy 1.17.0, run from this directory:

    python duration.py
    python audit.py
    python secondary.py

The first script verifies the protocol and data hashes, checks monthly coverage and nesting, and produces results/scores.json and results/predictions.csv without network access. The second independently reconstructs B, including alternative algebra for G, a least-squares solve, the complete Bartlett weight matrix and prediction checks. The third only reads existing prediction rows and computes labeled secondary comparisons. The raw snapshots suffice. To refresh official data, run collect.py in a copy of this folder; it requests only 1994–2019 and will replace that copy's snapshots, which may be revised. Local hash files and timestamps document the freeze; these are not third-party preregistration.

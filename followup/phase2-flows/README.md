# Candidate C | Does nonparticipation matter to a frozen unemployment forecast?

**Yes within this narrow flow comparison. No clear advantage over a simple autoregression.** Among 114 historical U.S. forecasts, tracking people outside the labor force lowered six-month unemployment forecast error from 1.145 to 0.293 percentage points. But a model using only six recent changes in unemployment scored 0.282. This internal exercise does not establish a new law or superior practical forecast.

## What was tested

The target was the change from month t to t+6 in the unemployment rate (percentage points, pp). The monthly origin means *after* the month-t stock and flow releases, not the last day of t. We used revised observations, not release-date vintages. The flows labeled t describe t−1 to t, so the first forecast update moves t to t+1. The last forecast origin is June 2019; the last outcome is December 2019. No Canadian data were used.

The [prespecified design](PROTOCOL.md) locks a two-state calculation (EU) and a three-state one (EUN). These are deliberately simple plug-ins, not estimated models of how transition rates evolve. The main question is whether keeping N helps compared with deleting it from the same matrix. A separate practical hurdle asks whether that beats the aggregate alternatives.

* **EU:** condition each row of E/U transitions on staying inside the labor force. Ignore both directions of movement between the labor force and N.
* **EUN:** include all nine transitions among employment (E), unemployment (U) and nonparticipation (N), and divide each row by its sum.
* **EUN-mix36:** keep the total chance that a nonparticipant enters the labor force unchanged. Replace only the split between entering employment and entering unemployment with the pooled split from t−36 through t−1. The other seven probabilities remain exactly the same. This tests whether the current destination mix helps against a lagged benchmark, not whether today's split is optimal.

All three rules fix the observed transition matrix P for six months. Starting from normalized month-t stocks x, project x P⁶, then divide projected unemployment by projected E+U and multiply by 100. Subtract the actual origin rate for the forecast of the change. Full stock normalization, matrix orientation and conditions are in the protocol.

## Results

Monthly forecast origins January 2010–June 2019. Aggregate models fit once at December 1996–June 2009 origins (151 observations, final target December 2009). July–December 2009 origins were excluded. All scores below use identical test dates.

| Forecast | MAE (pp) | RMSE (pp) | Mean actual minus forecast (pp) |
|:--|--:|--:|--:|
| EU only | 1.1451 | 1.1887 | +1.1437 |
| **EUN** | **0.2927** | **0.3711** | **−0.2386** |
| EUN-mix36 | 0.5350 | 0.6038 | −0.4091 |
| No change | 0.3331 | 0.3920 | −0.3241 |
| Mean training change | 0.5066 | 0.5525 | −0.5066 |
| Direct AR, six monthly changes | 0.2819 | 0.3672 | −0.1939 |
| Detrended momentum | 0.3235 | 0.4064 | −0.2136 |

Negative paired differences favor EUN. Intervals are 95%; the first uses 5,000 circular bootstrap samples of 12-month blocks; the second uses Bartlett HAC lag 6 with a normal reference. Both treat fitted coefficients as fixed. Six-month changes overlap, and the sample is dominated by a long recovery. The uncertainty is not adjusted for model searches across the larger research project.

| EUN minus comparison | MAE difference (pp) | Block interval | HAC interval | EUN wins |
|:--|--:|--:|--:|--:|
| EU only | −0.8524 | [−0.9553, −0.7537] | [−0.9537, −0.7511] | 109 / 114 |
| EUN-mix36 | −0.2424 | [−0.3418, −0.1396] | [−0.3273, −0.1574] | 100 / 114 |
| No change | −0.0404 | [−0.0814, +0.0018] | [−0.0785, −0.0023] | 68 / 114 |
| Mean training change | −0.2139 | [−0.2602, −0.1652] | [−0.2574, −0.1703] | 107 / 114 |
| Direct AR | +0.0108 | [−0.0250, +0.0498] | [−0.0226, +0.0442] | 56 / 114 |
| Detrended momentum | −0.0308 | [−0.0636, +0.0026] | [−0.0607, −0.0008] | 69 / 114 |

**Interpretation.** EUN reduced MAE by 74.44% vs EU and 45.30% vs EUN-mix36. The first comparison mainly exposes the severe downward bias of an EU rule conditioned on remaining in the labor force. It does not show that every two-state model is defective. The second comparison shows that the recent destinations of entrants from N carried more information than that one slow-moving alternative. Neither identifies a causal channel. For example, at the January 2010 origin, 45.14% of entrants from N went to unemployment, versus 37.90% in the previous 36 months pooled. Holding the total entry probability at 8.14%, this changed the predicted six-month unemployment-rate movement from −1.088 pp to −0.264 pp; the observed change was −0.361 pp. This is the first test date, not a selected best fit.

EUN's MAE exceeded direct AR's by 3.83%; the paired interval includes zero. Direct AR had slightly smaller MAE in both prespecified parts: 0.3548 vs 0.3732 at 2010–14 origins and 0.2009 vs 0.2032 at 2015–June 2019 origins. The gains over no-change and detrended momentum were not decisive either: the block intervals include zero even where HAC intervals do not. **The internal EU comparison passed; the practical hurdle failed.**

## Definitions, sources and limits

[BLS CPS labor-force status flows](https://www.bls.gov/cps/cps_flows.htm) are research estimates based on matching adjacent interviews. The nine core flows omit entries to and exits from the survey universe. Row normalization conditions on the modeled destinations; it is not an assertion that each core row adds to an independently published stock. The three-state projection deliberately closes the population over its six steps. Using labor force minus unemployed for E ensures that every forecast starts at the same stock-based unemployment rate.

U.S. Bureau of Labor Statistics, monthly seasonally adjusted series in thousands via FRED, Federal Reserve Bank of St. Louis. Stocks: [unemployed](https://fred.stlouisfed.org/series/UNEMPLOY), [civilian labor force](https://fred.stlouisfed.org/series/CLF16OV), [not in labor force](https://fred.stlouisfed.org/series/LNS15000000). Rows below are origins; columns are destinations.

| From / to | E | U | N |
|:--|:--|:--|:--|
| E | [170](https://fred.stlouisfed.org/series/LNS17000000) | [174](https://fred.stlouisfed.org/series/LNS17400000) | [178](https://fred.stlouisfed.org/series/LNS17800000) |
| U | [171](https://fred.stlouisfed.org/series/LNS17100000) | [175](https://fred.stlouisfed.org/series/LNS17500000) | [179](https://fred.stlouisfed.org/series/LNS17900000) |
| N | [172](https://fred.stlouisfed.org/series/LNS17200000) | [176](https://fred.stlouisfed.org/series/LNS17600000) | [180](https://fred.stlouisfed.org/series/LNS18000000) |

[Barnichon and Nekarda (2012), especially pp. 92–95](https://www.brookings.edu/wp-content/uploads/2012/09/2012b_barnichon.pdf#page=10), already compare flow-based models and discuss a constant-rate alternative. Their two-state model infers hazards from unemployment durations, and the main models forecast future rates. Our two-state restriction, discrete-time iteration, destination-mix diagnostic and tests are different. The result must not be advertised as beating their models, as evidence of newness, or as a real-time result.

## Reproduce offline

Use Python with NumPy and pandas (tested versions in results/results.json). In this directory:

    python evaluate.py
    python audit.py

The first script recreates results/predictions.csv (rate changes in pp), results/matrices.csv (row probabilities by origin) and results/results.json (all coefficients and scores). The audit checks the recorded input and code hashes, reconstructs every forecast by scalar recursions and normal equations, and independently recomputes MAE, RMSE and HAC standard errors. See results/audit.txt. Hashes document a local freeze, not an external registration.

The input extracts were taken on 15 December 2026 UTC from the team's FRED downloads, stopping at the specified dates. An initial direct multi-series fetch did not respect the expected range and was rejected before analysis. The retained [manifest](inputs/manifest.json) records sources, timestamps, date restrictions and hashes. To fetch current revisions in a separate copy use python collect.py --refresh; this version enforces the date guard locally even if server date filters are ignored. The audit deliberately expects the original hashes. Do not confuse a new download with a real-time vintage.

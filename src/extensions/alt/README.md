# ALT | Does low reserve cover accelerate external adjustment?

**Decision: failed the prespecified practical test.** Across 3,100 holdout forecasts in 172 economies for 2005–2024, the proposed interaction reduced mean absolute error (MAE) by **0.204%** relative to removing that interaction. The target was at least 1% against every benchmark. There is a small historical signal, but this is not a proven rule. Crucially, the gain almost disappears for the cases where the proposed mechanism is active.

## How to read the equation

Let A be the signed current-account balance as a percentage of GDP and M be gross reserves in months of imports, both for year t. A positive change in A means a shrinking deficit or a growing surplus. Use three terms:

* G = median(A for the five years before t) − A(t), the distance from the recent norm.
* D = max(−A(t), 0), the size of any deficit, in percentage points of GDP.
* R = max(1 − M(t)/3, 0), the fraction of a three-month import buffer missing.

Fitted on training years only, the forecast for A(t+1) − A(t), in percentage points (pp), is

    −0.56073 + 0.08858 G + 0.21926 D + 0.14128 R + 0.04930 D R

The interaction D R tests whether a deficit predicts more adjustment when reserves are low. A hypothetical 6% deficit and 1.5 months of reserves give D R = 3: the interaction contributes +0.148 pp within this equation. That is **not** the difference against the separately fitted additive model. All coefficients can change when the interaction is removed.

## What held up and what did not

| Forecast | MAE, pp | RMSE, pp | Candidate MAE gain |
|:--|--:|--:|--:|
| No change | 3.66634 | 6.45335 | 2.964% |
| Additive: G, D, R | 3.56493 | 6.28417 | 0.204% |
| Dynamic additive: also A, last change in A, log(1+M) | 3.56897 | 6.05342 | 0.317% |
| Proposed: G, D, R, D R | 3.55766 | 6.27402 |  |

* The reduction vs additive was 0.00727 pp, less than one basis point of GDP in mean absolute error. Separate 95% paired bootstrap intervals for MAE saved were [0.00207, 0.01312] pp by economy and [0.00336, 0.01099] pp using circular three-year blocks across all economies. These are conditional on the historical fit, not joint two-way intervals or corrections for testing other ideas.
* Against additive, 89/172 economies and 15/20 years improved. Equal-economy average savings were 0.00806 pp (median 0.00082). Relative gains were 0.256% in 2005–14 and 0.155% in 2015–24.
* On 780 observations from 44 economies held out by hash, candidate MAE was 3.50701 vs additive 3.51388, dynamic 3.46133 and no change 3.48740. The final two beat the candidate. The dynamic model also had lower pooled RMSE.
* In the 739 deficit/low-reserve cases where D R > 0, MAE fell only 0.027% vs additive, compared with 0.263% elsewhere. As the intercept and slopes are refitted together, most of the pooled gain occurred when the interaction itself was zero. That weakens the proposed interpretation.

## Design, data and limitations

[Protocol](protocol.md) fixed before retrieval. All 217 World Bank non-aggregate economies considered, 1970–2024. From 10,633 potential 1976–2024 targets, 4,832 lacked a required observation. Of 5,801 complete rows, 664 pre-2005 rows were withheld by geography. Fit once by Huber loss (3 pp) on 2,037 country-years in 113 economies for 1976–2004. No post-fit re-estimation. The next 20 target years cover 172 economies, including both prespecified held-out economies and economies first observable after training. This unbalanced sample favors economies with longer series.

[World Bank WDI current account](https://data.worldbank.org/indicator/BN.CAB.XOKA.GD.ZS), sourced from IMF, World Bank and OECD, and [reserves](https://data.worldbank.org/indicator/FI.RES.TOTL.MO), sourced from IMF IFS, both updated 11 November 2026. Downloaded 15 December 2026 UTC, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We filtered years, removed aggregates using the country metadata, reshaped and merged the two indicators. See [source manifest](sources.json) for the official archive URLs, source notes, dates and hashes. The revised data do not reproduce what a forecaster actually knew when each year ended. This is a historical next-observation test, not a real-time backtest.

[The WDI measure](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/FI.RES.TOTL.MO) includes gold and divides gross reserves by one month of contemporaneous goods and services imports. Those imports also affect the current account. Changes in import spending, GDP or financing conditions can mimic the proposed pressure channel. The [IMF's 2011 assessment](https://www.elibrary.imf.org/view/journals/007/2011/008/article-A001-en.xml) discusses the conventional three months of *prospective* imports and the weak basis for an exact cutoff. Three months here is a fixed modeling choice, not an adequacy recommendation.

[Milesi-Ferretti and Razin (1998)](https://www.imf.org/external/pubs/ft/wp/wp9889.pdf#page=18) studied deficits and reserves in months of imports as predictors of large reversals; [Edwards (2004)](https://www.nber.org/papers/w10276) also studied external adjustment. The underlying idea is established. Only the particular interaction, continuous one-year target and forecast comparison are candidates for originality. No priority or causal claim is made.

## Replication

Use Python 3.12 with NumPy, pandas and SciPy (tested versions in results.json). From this directory:

    python evaluate.py
    python audit.py

The saved wdi.csv supports offline replication. Predictions, subgroup tables and results.json are regenerated. The audit separately rebuilds records with explicit year indexing and fits the same Huber equations by iteratively reweighted least squares. It verified all 3,100 target values; the largest forecast discrepancy across the fitted models was below 0.000001 pp. To update data, run python fetch.py --refresh **only in a separate copy**. The audit checks original snapshot hashes, so it is not intended for a different data vintage.

Local timestamps and hashes document a specification freeze, not a public preregistration. The original evaluation attempt stopped at a pandas name conflict before emitting test metrics. evaluate_frozen.py preserves the first code. implementation_fix.diff shows the only change: access the column named squeeze with brackets instead of reading a pandas method when forming the two diagnostics. The audit checks this diff and both versions' hashes. No formula, threshold, dates or observations were changed.

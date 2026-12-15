# B3 | Do repeated fiscal reconciliation gaps predict the next one?

Internal pre-score lock. Distinct second investigation, not a change to
B1 or B2. Data engineering can see coverage to validate ingestion; the
hypothesis branch has not inspected values or scores from this source.
Not a public preregistration. The historical file is revised.

## Mechanism

Let d_t be general government gross debt (% GDP), b_t the overall balance
(net lending positive, % GDP), and G_t fiscal-year nominal GDP (local
currency). With D_t=G_t d_t/100 and B_t=G_t b_t/100, define

    S_t = 100(D_t − D_{t−1} + B_t)/G_t
        = d_t − d_{t−1}(G_{t−1}/G_t) + b_t.

A positive stock-flow adjustment (SFA) means gross debt increased by
more than recorded borrowing. Debt revaluations, transactions in financial
assets, timing and perimeter shifts all matter. Persistent financing
patterns can coexist with transitory jumps; treating every jump as
persistent or all discrepancies as zero can both be misleading.

Use m_t=median(0,S_t,S_{t−1}). This retains the smaller absolute amount
with its sign when both adjustments agree in sign; otherwise it is zero.
Model: Ŝ_{t+1}=γ m_t. A common recurring component predicts 0<γ≤1.
This is a test of persistence of a fiscal accounting residual, not a
debt-sustainability condition or an estimate of fiscal misconduct.
Estimate γ on training observations by through-origin least absolute
deviations (LAD). Equivalently minimize Σ |m_t| |S_{t+1}/m_t−γ| over
m_t≠0; take the first ascending ratio at which cumulative weight reaches
half of total weight. Do not force the sign or cap the slope.

## Data, exclusions and information set

IMF.RES WEO SDMX 9.0.0 annual, indicators GGXWDG_NGDP (d), GGXCNL_NGDP
(b) and NGDP_FY (G); retain only economies, use the project's normalized
ISO3 codes. No substitution of CPI, USD GDP or calendar-year GDP in the
primary test. Hold out economies whose first SHA256 byte over ASCII
"phase3:" + ISO3 is <64. All development years 1980–2012, excluding
reserved economies. Compute with exact calendar-year lags inside each
economy. Require G positive and all four consecutive S values (S_{t−2}
through S_{t+1}) finite; compare on identical observations. No trimming
or imputation in the primary score. No criteria derived from future
performance or complete-panel membership. One row per origin and
economy, equal row weights. Retain currency and fiscal breaks as risks,
not outlier exceptions. Revised-data pseudo-forecast, not available at t.

* Fit on 1984–2002 target years, score 2004–2012 targets (origin years
  2003–11). Omit 2003 targets from fitting. Require ≥300 training rows,
  ≥150 development rows across ≥20 economies, ≥50 training m≠0 cases
  and all evaluation years represented. No refitting within a window.
* Advance only a passing rule for independent validation. Refit on all
  nonreserved 1984–2012 targets. Score 2014–2024 targets separately in
  nonreserved economies and reserved economies, never pooled for a
  decision. Minimum 150 rows and 20 economies for time only, 75 and
  10 for joint transfer; require all test years. 2013 targets do not
  enter training. No new parameter or benchmark choice after screening.

## Comparators, criteria and inference

Compare against zero, current S, unscaled m, rolling three-year mean of
S, rolling three-year median of S, intercept + S_t + S_{t−1} by pooled
OLS and independently by pooled LAD (linear program over unrestricted
coefficients with nonnegative absolute residual slack). These models
receive the same historical S values. Require full rank for regressions.
Lower absolute loss is primary; also report RMSE, bias and losses
conditional on m being active. Confirm on the non-overlapping regional
and calendar tests only if all screening criteria hold.

Development requires 0<γ≤1, MAE ≥1% and ≥0.02 GDP percentage points
below every comparator, RMSE not above zero's, and a strict MAE
advantage over zero both 2004–07 and 2008–12. Final tests separately
require the same sign and RMSE conditions, at least 2% and 0.05 pp MAE
advantage over every comparator, positive advantage over zero and LAD
in both 2014–19 and 2020–24 and when dropping each evaluation economy.
For both zero and LAD require a positive lower bound against each in
each final panel, with one-sided Bonferroni α=0.05/3 for B1–B3. For
the conditional forecast contrast, resample synchronized whole years
in circular blocks of 2 and 3 (uniform independent starts, concatenate
then truncate to panel length and divide gains by sampled row counts;
9,999 draws using NumPy default_rng(41000+block length) reset per
contrast; percentile method). Few calendar years make even a pass
exploratory. If criteria or data minimums fail, no final read.

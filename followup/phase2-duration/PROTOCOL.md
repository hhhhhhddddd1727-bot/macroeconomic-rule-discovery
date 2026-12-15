# Candidate B: U.S. duration carryover gap, internal discovery only

This protocol is fixed locally before collecting the duration series or scoring the exercise. It is not external preregistration or an untouched confirmation. No Canadian observations and no U.S. observation dates after December 2019 are permitted in this analysis. No alternative window, transform, regressor, scoring choice or sample may replace the specification after results. Revised historical values may incorporate later seasonal re-estimation; the exercise cannot establish real-time performance.

## Inputs and dates

Monthly seasonally adjusted BLS Current Population Survey series from FRED. Request only January 1994 through December 2019 via server-side date restrictions. U = unemployed persons (UNEMPLOY), F = civilian labor force (CLF16OV), D = unemployed 15 weeks or longer (UEMP15OV), L = unemployed 27 weeks or longer (UEMP27OV), all in thousands. Validate frequency, uniqueness, complete monthly support, positivity and plausible nesting. No interpolation, filtering out extreme periods or smoothing. Use u=100 U / F in percentage points (unrounded ratio of published counts, not the one-decimal headline series), comparable to candidate A. Inputs refer to month t, available in principle on release of the monthly employment report, not on the last day of t.

## Fixed rules

Target y_t = u_(t+6) - u_t in percentage points. For natural logs, A_t = ln(D_t/U_(t-3)); G_t = ln(L_t/D_(t-3)) - A_t. Momentum m_t = u_t - u_(t-3). The candidate OLS equation includes an intercept, m, A, G. The economic conjecture is a positive G coefficient conditional on m and A. G is a contrast of unlinked group counts, not an estimate of person-level survival. The 15- and 27-week thresholds do not exactly correspond to three-calendar-month shifts.

Comparators (all fitted models with intercept):
1. Drop only G (m, A). This is the primary comparison.
2. No change (predict zero) and constant drift (training mean of y).
3. Contemporaneous duration shares m, D_t/U_t, L_t/U_t as fractions; no log.
4. Direct AR forecast: regress y on six monthly rate changes, from u_t-u_(t-1) through u_(t-5)-u_(t-6).
5. Candidate A aggregate control: m and u_t minus its trailing 36-month mean including t.

For common estimation dates with A, use a fixed fit at origins December 1996 through June 2009, inclusive (151 rows); this allows the trailing 36-month mean after a January 1994 start. Last training target is December 2009. Exclude July–December 2009 origins from fitting because their six-month endpoints fall in 2010. Fixed internal evaluation origins January 2010–June 2019 inclusive (114 rows), outcomes ending December 2019. Do not update fitted coefficients during evaluation. Do not choose any alternative model after seeing the internal results.

## Accuracy, inference and screening

Report MAE and RMSE in percentage points for every model, plus average signed error (actual minus forecast). The paired difference is candidate absolute error minus rival absolute error, so a negative difference favors the candidate. Use paired circular block resampling of the 114 fixed loss differences: 12 consecutive months per block, 5000 draws, NumPy default_rng seed 1352026 (same block draws for all), percentile 95% interval. Also report normal-reference Newey–West Bartlett lag-6 standard errors and 95% intervals without small-sample correction for fitted coefficients and mean paired absolute losses. These are conditional on fixed training fits and rely on approximate weak-dependence arguments across a small number of business cycles. Do not use their p-values as evidence of genuine external validation. The simple screening criterion is a positive coefficient on G AND a ≥1% relative MAE reduction vs dropping G. Separately report whether it beats no change and duration shares. No scientific priority, universal law, causal claim or survival interpretation follows from this screen.

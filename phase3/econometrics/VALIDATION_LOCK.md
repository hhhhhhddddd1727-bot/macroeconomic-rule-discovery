# Phase III: independent validation overlay, v1

Protocol recorded 2026-12-15T07:34:43Z (UTC computer clock).
This file covers promoted point-forecast comparisons only; it does not
supplant candidate-specific development or final gates. No Phase III
outcomes or empirical scores have been read by this validator before this lock.
This is a project-internal, self-timestamped commitment, not a third-party
preregistration. No data are certified unobserved globally by a digest.

## Access protocol

1. Record candidate ID, mechanism, equation/transformations, complete data
   identifiers and vintage, estimand, units, directional restrictions, horizon
   h in calendar sampling units, eligibility and release lags, training end
   dates and refit policy, disjoint country/time rules, minimum sample size,
   strong required benchmarks, score, economic margin(s) and rejection criteria
   in a hashed file before evaluating the relevant holdout. Development scores
   may be used to *select* previously stated candidates, not to retune them
   on a later holdout. Record pre-screen failures; no holdout run for them.
2. Check overlapping variables, countries and dates across streams. For shared
   providers such as PWT, segregate streams and freeze designs before exchanging
   any scores. Disclose any overlap; different splits of one outcome are not
   independent replications. Limit raw-data processing to the eligible subset
   until the authorized run. Record hash and file size before reading results.
   Revised histories are pseudo-out-of-sample, not real-time forecast evidence.
3. Before reading the final evaluation, require the candidate's own dated
   lock and a positive preliminary decision. Re-estimate from original inputs
   in R independently of Python on the common support; compare keyed forecasts
   and actuals, not only aggregates. Any unresolved discrepancy >1e-6 in the
   stated score units per forecast or unequal keys blocks validation. Report
   input and time exclusions by reason. Do not revise a gate on a used holdout.
4. Reserve up to eight promoted claims for Phase III (distinct specifications,
   outcomes, directions, optional horizons or independently selectable strata
   count separately). All excess claims are exploratory. All eight slots are
   charged regardless of the number screened or carried forward. Test each
   claim one-sided at 0.05/8 = 0.00625. Within a claim require **every** named
   benchmark and mandatory validation split to pass (intersection-union);
   any selectable success gets its own slot. This is not a familywise guarantee
   against cross-stream leakage or invalid small-sample approximations.

## Forecast gate

For the same unit i and calendar origin t, subtract benchmark loss from
candidate loss, d_it = L(candidate) - L(benchmark). Use absolute errors by
default, squared errors for MSE/RMSE gates; do not test average absolute errors
as a surrogate for RMSE. Negative mean favors the candidate. Use the candidate's
locked primary nonnegative weights, default one per scored row. Report the
point estimates and relative improvement against each benchmark; require
each practical threshold from the candidate-specific lock in addition to
evidence of superiority over zero. The latter does **not** establish that the
true improvement clears the practical threshold. No post-hoc trimming.

Build a complete calendar index of length T over the declared evaluation
span. Missing origins contribute zero weight, not zero loss. Sum weighted
loss differentials D_t and row weights W_t across all units; estimate
d = sum(D_t) / sum(W_t). Draw circular contiguous calendar blocks with
replacement and truncate the last block to length T. Resample all countries
at each origin together, recomputing the ratio for each draw. Use lengths
2h and 3h, 49,999 draws each, base R Mersenne-Twister, Rejection sample,
seeds 301203 + block length. Use type-7 empirical quantiles. For *each*
length require both one-sided 99.375% upper bounds Q(1-alpha) and
2d - Q(alpha) to be strictly below zero. Also report ordinary two-sided
95% intervals of both types. Zero-denominator draws or degenerate bootstrap
variance make the comparison inconclusive. Never bootstrap individual cells.

Cross-check using a calendar Bartlett HAC score z_t = D_t - d W_t, lag 2h,
variance [sum z_t^2 + 2 sum_k (1-k/(2h+1)) sum_t z_t z_(t-k)] /
(sum W_t)^2. Require a strictly negative one-sided normal upper bound at
the same alpha, positive variance, and mean differential < 0 after deleting
each calendar year and (for panels) each single country in turn. Deletion
is a sensitivity of held-out losses, not re-training. For panels also report
country-equal performance, per-country gain prevalence and a geographical
transfer slice excluded from estimation where applicable.

Require at least six nonoverlapping complete 3h calendar blocks of scored
origins, enough support to compute every deletion and the candidate minimum
sample. Fewer means **inconclusive** for positive certification regardless of
significance; descriptive estimates and sensitivities may still be reported.
This is a conservative anti-overclaim floor, not a proof of power at six
blocks. Do not shorten blocks to manufacture precision. Overlapping horizons,
calendar gaps, regime instability and common shocks may leave little effective
information even in large panels. Circular wrap-around and stationarity are
assumptions, not properties of the data. Inference conditions on fitted paths,
observed units and observed releases; it cannot recover missing historical
information, causal effects or population validity outside that support.

Nonforecast structural propositions need separately locked identification,
effect-size and dependence-robust inference criteria, not this forecast gate.
A numerical pass is necessary, never sufficient for economic novelty or an
external scientific claim. This is internal AI validation, not human review.

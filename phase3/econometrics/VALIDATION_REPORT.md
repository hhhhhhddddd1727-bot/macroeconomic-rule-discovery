# B3: independent historical validation

**Decision: reject the predictive claim.** A rule that retains the common part of two annual fiscal reconciliation gaps beat a zero forecast in both evaluation panels. But a regression using the same two lags and minimizing the same absolute loss beat the proposed rule in **both** panels. Estimating a scale factor also added too little to justify it over the direct, unscaled rule. This is a benchmark result, not a finding that fiscal gaps never persist.

Alex Chen is project creator and lead. A separately tasked AI validator implemented the analysis in R from the written protocols. This is internal computational replication, not independent human peer review. The validator knew some development summaries before reconstructing them; no validation scores were received before the final lock.

## What was tested

The [study protocol](../structural/fiscal/PROTOCOL.md) defines annual general government gross debt and overall balance as percentages of GDP, with net lending positive. Denote them by \(d_t,b_t\) and fiscal-year nominal GDP in domestic currency by \(G_t\). Define

\[
  S_t=d_t-d_{t-1}G_{t-1}/G_t+b_t,\qquad
  m_t=\mathrm{median}(0,S_t,S_{t-1}),\qquad
  \widehat S_{t+1}=\widehat\gamma m_t .
\]

The median retains the smaller absolute fiscal reconciliation gap when consecutive signs agree; otherwise it returns zero. The target is the next gap, not a debt default, fiscal irregularity or causal effect of policy. The three-year controls require prior history as well, so all methods use the same consecutive four-gap window. There was no sample-dependent trimming. The [data record](../data/README.md) documents the revised IMF WEO 9.0.0 calendar and separate metadata.

For nonzero \(m_t\), absolute error is \(|m_t|\,|S_{t+1}/m_t-\gamma|\). The remaining rows contribute a constant. The unrestricted least-absolute-deviation (LAD) optimum is the first sorted ratio at which cumulative absolute weight reaches half. This is a weighted **ratio** median, not an equal-weight median of countries. It puts substantial weight on large historical gaps.

The strongest competing method was pooled LAD with an intercept and the two separate lagged gaps. R solved the corresponding linear program using a smoothed warm start and searching for a vertex supported by three linearly independent rows. If \(r=y-X\beta\), dual feasibility requires \(X'u=0\), \(|u_i|\leq1\), with \(u_i=\operatorname{sign}(r_i)\) on nonzero residuals. Then \(u'y=u'r=\sum |r_i|\), which matches the primal value; weak duality certifies optimality up to numerical error. On the final training sample the absolute primal-dual gap was below \(2\times10^{-12}\), the largest absolute moment below \(5\times10^{-13}\). These are [numerical certificates](results/fiscal_final_parameters.csv), not formal proofs about the accuracy of forecasts.

## Selection, transfer and identification

Development used 583 complete rows for training, 1984–2002 targets; 1,147 rows in 133 economies for scoring, 2004–12 targets. The scale was 0.873893. Equatorial Guinea supplied 51.98% of total absolute training weight, so the fit depended strongly on that economy. Development MAE was 4.9641 percentage points of GDP, versus 5.0220 for the unscaled median. The 1.153% gain just exceeded the 1% development gate. This justified a test, not a discovery.

Before receiving any validation files, the validator fixed the 1984–2012 refit using the original development calendar, including previously unscored 2003. Across 1,827 rows in 133 economies, 1,188 active, the scale was 0.855372. The largest country supplied 26.95% of the absolute weight. The model, date windows and comparators were not changed after seeing validation performance. The country hash split withheld the first quarter of the SHA-256 byte range, not a hand-picked list of unusual economies.

Both tests use 2014–24 targets and identical rules. “Time” means economies not assigned to geographical reserve; not every eligible economy necessarily had an observed training row. “Joint” means the separate geographical reserve, with history used for features but never for fitting. The two panels share global calendar shocks; they are not independent time replications.

### Held-out performance

All losses below are mean absolute errors in GDP percentage points. Smaller is better. Panel rows are economy-years, not independent trials.

| Forecast | Development | Time | Joint |
|:--|--:|--:|--:|
| Number of rows | 1,147 | 1,519 | 578 |
| Number of economies | 133 | 139 | 53 |
| Zero | 5.4238 | 5.1933 | 4.3313 |
| Last gap | 6.1406 | 5.1538 | 4.0662 |
| Unscaled median with zero | 5.0220 | 4.3521 | 3.6413 |
| Three-gap mean | 5.8534 | 4.5328 | 3.7223 |
| Three-gap median | 5.7011 | 4.5283 | 3.6633 |
| Two-lag OLS | 5.4983 | 4.2849 | 3.5532 |
| Two-lag LAD | 5.3255 | **4.2241** | **3.4903** |
| Proposed scaled rule | **4.9641** | 4.3342 | 3.6230 |

Sources: [development](results/fiscal_development_metrics.csv), [time](results/fiscal_time_metrics.csv), [joint](results/fiscal_joint_metrics.csv) and [paired Python outputs](validation/b3_scores.csv).

The rule improved on zero by 16.54% and 16.35%, respectively. The unscaled signal already accounts for 97.91% and 97.42% of that absolute improvement. Adding the fitted scale reduced MAE versus the unscaled signal by just 0.0180 and 0.0183 pp (0.41% and 0.50%). Both miss the required 0.05 pp **and** 2% margins. The fitted scaling contribution changes sign between early and late evaluation years in each panel.

Against two-lag LAD, mean absolute loss instead **rose** by 0.1101 pp (2.61%) and 0.1328 pp (3.80%). The direction was unfavorable in both 2014–19 and 2020–24, and even on the active subset, where the candidate was not mechanically tied to zero: 4.5697 versus 4.5321, and 3.9757 versus 3.8523. The [decision record](validation/b3_decision.csv) shows that the sign, coverage and RMSE-versus-zero requirements were not the decisive failures.

### Uncertainty and limitations

The original validation test required strictly positive one-sided lower limits for the **gain**, comparator MAE minus candidate MAE. Synchronized circular calendar blocks preserve all countries observed in a sampled year; the denominator is the number of sampled rows, not the number of years. For each length, 9,999 draws with the locked NumPy start sequence were decoded independently in R. The numbers are lower quantiles at 0.05/3, not two-sided 95% endpoints.

| Comparator | Time, 2 years | Time, 3 years | Joint, 2 years | Joint, 3 years |
|:--|--:|--:|--:|--:|
| Zero | 0.644 | 0.657 | 0.451 | 0.473 |
| Two-lag LAD | −0.243 | −0.219 | −0.289 | −0.286 |
| Unscaled, descriptive only | −0.018 | −0.013 | −0.016 | −0.012 |

See [original contrasts](validation/b3_contrasts.csv), and R [time](results/fiscal_time_block_gate.csv) and [joint](results/fiscal_joint_block_gate.csv). A negative lower bound does not, by itself, show that the candidate is statistically inferior. The point losses and failures of the predeclared superiority tests support rejection of the stated claim; they do not prove an opposite economic law.

The [independent overlay](VALIDATION_LOCK.md) worked in the opposite sign convention: candidate minus comparator loss. It used all seven benchmarks, 49,999 independent R draws per length, reflected and percentile bounds, calendar HAC, year and country omissions, and an eight-slot family correction. The two holdouts cover just 11 years: three disjoint complete three-year blocks against six required. This was known **before** the test. The overlay classifies precision as insufficient independent of the sign. See [time](results/fiscal_time_dependence.csv) and [joint](results/fiscal_joint_dependence.csv). Inference conditions on the observed units and fitted path. Cross-sectional size, repeated resampling and significance against zero cannot overcome the small number of episodes.

Using only rows whose three fiscal metadata fields all designate at least the target year as actual removes 34 time and 3 joint rows. With forecasts fixed, MAE remains higher than LAD: 3.9323 vs 3.8999 on 1,485 rows and 3.6049 vs 3.4784 on 575. This [sensitivity](results/fiscal_metadata_sensitivity.csv) is not a new validation or a real-time reconstruction. Common data revisions, fiscal-year definitions, debt coverage, currency changes and denominator breaks remain material limitations.

## Reproducibility and deviations

The [final implementation lock](B3_FINAL_LOCK.md) was recorded at 07:45:19 UTC, 15 December 2026. The data team recorded [extraction](../data/validation_opened.utc) at 07:45:38 UTC. These are internal timestamps rather than a third-party registry. The first R preflight stopped **before scoring** because the full calendar contained a late entrant, Yemen, with 33 additional 1980–2012 keys. All three required fields were blank for those years. The [guard-only patch](B3_PREFLIGHT.diff) verifies exactly those blank cells and exact equality on every other historical key before scoring. It does not remove a single row from the scoring object. The original script and hashes are preserved. R then ran before executing the separate Python validation program.

Both ledgers matched on all joint keys (economy, origin and target). The largest absolute discrepancy among 16,776 held-out forecasts was below 6.68×10⁻¹³ GDP pp; the eight required block contrasts agreed within 10⁻¹⁵ pp. Agreement establishes the specified calculations, not predictive validity. The holdout is now used. A subsequent model needs independent data or a prospective timestamped forecast ledger and a new lock, not improvements scored on the same years.

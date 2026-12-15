# V1 | development data stability check

Exploratory data-quality check, initiated after the B3 final verdict was relayed.
This does not change any forecast, candidate, gate, benchmark, split or inference.
Use the IMF's explicitly archived October 2025 and April 2026 SDMX WEO flows
if available. Compare them with October 2026 only for the original B3
development economy-year keys, 1980–2012. No validation scores, reserve
comparisons or refitting. Earlier publications postdate every year examined.
This check cannot establish historical information at time t.

For each physical indicator and vintage compare missingness, available
common counts, nonzero revisions and median and 95th percentile absolute
changes (percentage points for debt and balances; absolute annual nominal
growth difference in percentage points for fiscal GDP, rather than combining
different currency levels). Also compute the scale of revisions to the
one-period stock-flow accounting residual in percentage points of GDP,
on common same-economy calendar pairs with both years' fiscal GDP positive.
Count absolute residual revisions above 0.02 pp as a size reference to the
development MAE hurdle only. This prevalence cannot be interpreted as a
forecast-loss test or proof of bias. Keep every tail observation; do not
substitute a different economic series if unavailable.

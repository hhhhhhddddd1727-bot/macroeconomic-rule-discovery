# Theory, originality and independent expenditure tests

This branch contributes the [cross-candidate evidence map](PRIOR_ART.md), [fiscal originality and identification review](B3_ORIGINALITY.md), [search record](SEARCH_LOG.md), the T1 cross-country expenditure test below and a separate [weekly regional fuel-price investigation](gasoline/README.md). The coordinator records team configurations. This work is AI-assisted and does not constitute independent human review.

## T1 | Does a trade loss predict a disproportionate investment slowdown?

**Rejected at development.** A large negative slope in 2007–09 did not predict the next three years well. It is not enough for the fitted coefficient to carry the expected sign.

Gross fixed investment can fall more than household consumption if a terms-of-trade loss makes some imported equipment unaffordable or new investment difficult to finance. The more demanding hypothesis is that this loss has a larger effect after unusually intensive investment, when more expansion projects might be deferred. This assumption can fail for committed projects, import price increases borne directly by households, temporary price swings or an investment share inflated by relative prices. A merchandise terms-of-trade index is not itself an identified exogenous shock.

See the [frozen development specification](T1_SCREEN.md) for the economic derivation, WDI identifiers, gate and exclusions. In brief, the response is next year's real fixed-investment growth **minus** household and NPISH consumption growth, in percentage points. Denote current investment, consumption and real GDP growth by I, C and Y; q is the merchandise terms-of-trade index and s is the fixed-investment share in percent of GDP. With positive parts denoted by a superscript +:

$$
Q=10\log(q_t/q_{t-1}),\quad D=(-Q)^+,\quad
S=(s_{t-1}-\operatorname{med}(s_{t-6},\ldots,s_{t-2}))/5,\quad P=S^+.
$$

The candidate adds Z=DP to a regression on (1,I,C,Y,Q,D,S,P). This controls the separate kinks. A one-unit interaction at D=P=1 corresponds to a 10-log-point loss and an investment share 5 percentage points above the preceding five-year median. The coefficient is the extra fitted effect beyond the levels and hinges, **not** a causal multiplier; actual differences from the matched model also depend on the changes in its other slopes.

### Evidence

The masked WDI extract has 156 economies and 33 calendar years, but terms-of-trade coverage becomes broad only in 2005. Of 936 potential country–target-year rows over 2007–12, 559 met all data requirements. Missing-input counts in the [numerical output](T1_results.json) overlap. The 2007–09 fit used 269 observations from 92 economies (94 active); 2010–12 scoring used 290 observations from 102 economies (66 active). No approval for opening the country reserve or the post-2012 T1 window was triggered. These are revised historical accounts with publication lags; a one-step shift in reference year is not a real-time test.

| Equal-weighted assessment years, 2010–12 | MAE, pp | RMSE, pp | Bias, pp |
|---|---:|---:|---:|
| Candidate, Huber | 12.359 | 19.667 | −6.414 |
| Matched, Huber | 11.971 | 19.202 | −6.104 |
| Zero spread | 10.073 | 16.099 | −1.960 |
| Repeat latest spread | 16.005 | 25.207 | −2.254 |
| Training median | **10.048** | **16.068** | −1.689 |

Bias is forecast minus actual. Huber loss with a 10 pp residual breakpoint reduces the influence of large response misses, but not necessarily extreme predictors. Complete forecasts enter scoring without truncation. The 3.24% deterioration against matched and 22.99% against the training median both fail the required 2% improvement. In the active subset, candidate MAE was **12.742 vs 10.839** matched; outside it, 12.055 vs 12.272. These subgroup scores also average years equally, so they need not recombine in proportion to the row counts. Re-estimation explains why inactive forecasts can differ.

| Interaction coefficient, pp per unit of Z | Huber | OLS | OLS SE by economy | OLS SE by year |
|---|---:|---:|---:|---:|
| 2007–09 fit | −4.455 | −4.831 | 5.244 | 1.726 |
| 2007–12 descriptive refit | −0.235 | −0.774 | 0.892 | 0.988 |

The two OLS columns of uncertainty are separate one-way CR1 estimates, not two-way clustering. Only three and six date clusters make conventional significance claims indefensible. A crisis and its rebound are not independent replications. The difference in MAE relative to matched was +1.238 pp in 2010, −0.060 in 2011 and −0.014 in 2012: two small annual wins did not offset one large loss. Omitting each scoring economy without refitting did not reverse the overall disadvantage (range +0.298 to +0.407 pp). In the six-year descriptive refit, the 216 enumerated two-year circular block combinations gave a 2.5–97.5% coefficient range of −5.011 to +1.094, not a calibrated confidence interval. Two of six one-year deletions flipped the sign. No multiple-comparison-adjusted significance or causal finding is claimed.

### Reproduce

From the theory directory in the released tree, use the data team's documented collector to restore the five WDI archives first. Then run:

```sh
python ../data/wdi.py
sha256sum -c T1_SCREEN.sha256 T1_CODE.sha256
python t1.py
python ledger.py
OPENBLAS_NUM_THREADS=1 python gasoline/wti.py --fetch
```

The first script creates only the masked calendar. The next two Python scripts produce the T1 aggregate report and the ignored comparison ledger for R. T1 requires Python, NumPy and pandas; T2 additionally requires xlrd 2.0.1. The first run used Python 3.12.16, NumPy 2.3.5 and pandas 2.2.3. The T1 screen refuses a changed input slice. If a current WDI revision differs, preserve that discrepancy and recover the matching snapshot; do not overwrite the lock. No raw provider data or per-observation ledgers are distributed. The recorded output SHA-256 fingerprints identify the original environment's bytes; small floating-point differences across BLAS libraries can change serialization without changing the verdict. Compare numeric values as well.

### Work log | 2026-12-15 UTC

1. Reviewed H1–H8, the A–D follow-up and audit, then considered a different response variable and screened the closest terms-of-trade literature. Requested five WDI series with an inaccessible-to-this-screen country/time split.
2. Recorded T1's internal method lock first, then code lock; fit and evaluated the single candidate. Stopped it for aggregate and conditional loss deficits. R comparison uses the separate prediction ledger. No threshold revisions.
3. Reviewed monetary and structural protocols against primary sources; flagged the algebraic equivalences of B1 and B2, repo reference-set overlap, and U.S. rent-policy competing effects.
4. Investigated a separate, higher-frequency fuel-price setting with a stronger cost comparator. Recorded both strict preflight failures before running the independently specified WTI-only sensitivity. Repeated the bounded T1 and T2W programs and checked their output hashes locally.
5. Traced the fiscal sign operation to the classical minmod function and the slope estimator to standard LAD. Wrote a country-heterogeneity counterexample and stock-reporting-error check without reading terminal outcomes. The separate validation report, not this memo, adjudicates the held-out comparison.

### Research backlog

Obtain expenditure-side vintages and longer input-price histories before a new trial. Use fixed pre-period trade baskets to distinguish export losses from import-price rises. Link direct project orders or commitments to test the deferral assumption rather than inferring it from a nominal share alone. For fuel prices, pre-register a fresh trial using release-stamped regional wholesale quotes and explicit checks for rank and calendar coverage. No reserve sample is a sandbox for designing these alternatives.

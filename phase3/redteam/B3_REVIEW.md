# Fiscal stock–flow adjustment: independent challenge to B3

**Verdict: reject the proposed rule as a superior forecasting method.**
The two-year agreement filter clearly beats assuming a zero stock–flow
adjustment on the historical panels. But it loses to ordinary and
absolute-deviation regressions on the same two lagged values. The fitted
scaling coefficient adds very little to the simple filter. The data also
raise a material comparability question.

This internal AI review was not external or human peer review. It did
not open the raw validation calendar or validation forecast rows.
I reconstructed the original estimator and the final training-only
refit independently from the development extract. After the validator
released the [aggregate scores](../econometrics/validation/b3_scores.csv),
I audited them against annual, exposure-state and metadata summaries.
I chose no new model, sample or gate in response to validation outcomes.

## The signal and its limits

Write G for nominal GDP for the fiscal year, d for the gross debt ratio
and b for the net lending ratio (both percentage points of GDP). The
reconstructed discrepancy is

    S(t) = d(t) − d(t−1) G(t−1)/G(t) + b(t).
    m(t) = median{0, S(t), S(t−1)}.
    predicted S(t+1) = γ m(t).

Two consecutive residuals with the same sign give the one closer to zero;
otherwise the model forecasts zero. A positive discrepancy is not a
measure of undisclosed spending. Asset transactions, valuation, changes
in the reporting perimeter and timing differences can all contribute.
A transient error of ε currency units in the debt stock at t adds
100ε/G(t) to the current discrepancy and subtracts 100ε/G(t+1) from the
next. Serial dependence alone cannot identify an economic mechanism.
The [IMF WEO FAQ](https://data.imf.org/Datasets/WEO/Frequently-Asked-Questions)
supports using fiscal-year GDP but also explains why historical WEO
observations need not be final releases.

### Two forms of leverage

For nonzero m, the absolute residual equals |m| times the absolute
distance of γ from the ratio of next discrepancy to m. At m=0 all
values of γ tie. The training criterion is therefore a weighted-median
problem, not one vote per country. Using exact fractions of provider
decimal values, I checked that the weight *strictly* on either side of
the reported solution is at most half the total. This is arithmetic
precision, not a claim that the underlying estimates are exact.

| Target years | Rows / nonzero | γ | Ratio at median | Largest economy by total weight | γ without that economy |
|:--|--:|--:|:--|:--|--:|
| 1984–2002 | 583 / 394 | 0.873893 | Equatorial Guinea, 1993 | Equatorial Guinea, 51.98% | 0.704703 |
| 1984–2012 | 1,827 / 1,188 | 0.855372 | Kuwait, 2006 | Equatorial Guinea, 26.95% | 0.755492 |

A single country need not supply the median ratio even when it supplies
over half the mass, because its ratio observations can straddle other
countries' ratios. In the first fit it did supply the pivot. The second
fit includes the previously omitted 2003 target year by design. The
deletions above diagnose leverage; they are not replacement coefficients.
[Exact-rational replay](fiscal.py) · [Outputs](B3.json)

**Source discrepancy requiring reconciliation.** The inspected WEO
GGXCNL_NGDP series for Equatorial Guinea reports roughly −557.5% and
−217.9% for 1992 and 1993. In the IMF's [Equatorial Guinea: Statistical
Appendix, 98/33, Table 15](https://www.imf.org/external/pubs/ft/scr/1998/cr9833.pdf),
subtracting central-government spending and net lending from revenue
including grants implies about −8.9% and −15.1%, respectively. Scope,
accounting and vintage differ. This comparison cannot establish which
figure is correct or justify dividing a series by an arbitrary factor.
No row was corrected or excluded. The discrepancy warrants checking
institutional coverage and historical source units before practical use.

**Concentration in development.** All numbers here compare with the zero
forecast, not with the best model. Across 1,147 observations in 2004–12,
the 529 positive signals gained 1.256 points of mean absolute error (MAE)
on average, the 199 negative signals lost 0.689, and 419 inactive signals
tied by construction. Positive and negative refer to m observed at the
origin, not the future outcome. B3 won in 65 of 133 economies, lost in
67 and tied in one. Kuwait accounted for 39.2% of net gains. The five
largest contributors (Kuwait, Kiribati, Qatar, Liberia and the United
Arab Emirates) supplied 76.8%. Removing them after the fact still leaves
a 0.111-point gain over zero. Against unscaled m, by contrast, the gain
was 0.0579 points and B3 won in 97 economies. These post-hoc breakdowns
cannot establish the superiority of an asymmetric variant.

## Holdout verdict: what changed with the benchmark?

The [freeze](../econometrics/B3_FINAL_LOCK.md) requires success in
**both** 2014–24 panels. Time transfer holds back dates for nonreserved
economies. Joint transfer additionally holds back the economies from
estimation. Both panels experience the same world shocks. These are
revised-history tests, not an experiment in releasing forecasts live.

| Absolute error, points of GDP | Time: 1,519 rows, 139 economies | Joint: 578 rows, 53 economies |
|:--|--:|--:|
| Zero residual | 5.1933 | 4.3313 |
| Unscaled m | 4.3521 | 3.6413 |
| **B3: 0.855372 m** | **4.3342** | **3.6230** |
| Intercept + two lags, least squares | 4.2849 | 3.5532 |
| Intercept + two lags, least absolute deviations (LAD) | 4.2241 | 3.4903 |

* **Against zero:** B3 reduced MAE by 16.54% and 16.35%. It beat zero
  in each of eleven annual cross sections in each panel. This is stronger
  than a one-episode win but does not make zero the right comparator.
* **Against the same unscaled signal:** fitting γ reduced error only
  0.0180 and 0.0183 points, or 0.41% and 0.50%. Measured as
  (MAE of m − MAE of B3)/(MAE of zero − MAE of B3), fitting supplied
  just 2.09% and 2.58% of the gain over zero. Even this comparison fails
  the 0.05-point and 2% final margins.
* **Against two-lag regression:** B3 had 2.61% and 3.80% *higher* MAE
  than LAD. The fitted LAD forecast is about
  0.64038 + 0.29698 S(t) + 0.15832 S(t−1). It can be nonzero on sign
  disagreement. On those inactive rows B3 incurred 77.84% and 35.70%
  of its total excess loss versus LAD. B3 also lost on the active rows
  alone in both panels. The deficit cannot be attributed solely to
  mandatory zero predictions. [Coefficients](../econometrics/validation/b3_benchmarks.csv)
* **Sensitivity:** LAD wins on both sides of the 2020 break, in every
  single-economy and every single-year deletion, and after equalizing
  country weights. B3 beat LAD in only 3/11 and 4/11 annual averages
  and 61/139 and 17/53 economy averages. Dropping data past the WEO
  last-actual metadata boundary removes 34 and three observations,
  respectively. This shrinks the LAD loss on the time panel to 0.0324
  points but does not reverse either LAD ranking. The OLS comparison
  *does* reverse for the time panel after filtering. This filter is not
  a reconstruction of first releases. [Metadata sensitivity](../econometrics/results/fiscal_metadata_sensitivity.csv)

I recombined calendar-year MAEs and active/inactive scores independently,
using their own row counts. Across all 16 panel-by-model comparisons the
largest discrepancy was below 8 × 10⁻¹⁵. This check is consistency of
aggregate reports, not a second unseen sample. [Code](final_review.py) ·
[Machine-readable results](B3_final.json)

### What the decision does and does not mean

Both panels fail the candidate's own economic margins and stability
requirements. The separate project-wide validation rule also requires
six complete, nonoverlapping three-year blocks. Eleven dates yield three
blocks, a limitation known before opening the results. The lack of power
is **not** the only obstacle. Even with no block minimum, measured MAE
fails against both regression comparators. Conversely, the adverse point
estimates and deletion checks do not prove population inferiority:
several [paired block intervals](../econometrics/validation/b3_contrasts.csv)
cross zero. No specification earns promotion by revising a gate.

## Originality and next falsification

The signed two-value agreement statistic is the established **minmod**
operator; [Huynh (2024), §5](https://iccfd.org/iccfd12/assets/pdf/papers/ICCFD12_Paper_10-A-01.pdf#page=12)
states the identical median formula in numerical analysis. That use is
not an economic forecasting result. [von Hagen and Wolff (2006)](https://doi.org/10.1016/j.jbankfin.2006.05.011)
already discuss persistence of stock–flow adjustments, [Weber (2012)](https://www.imf.org/external/pubs/ft/wp/2012/wp1239.pdf)
examines cross-country discrepancies, and [Buettner, Strifler and
Kangasrääsiö (2026), Appendix G](https://doi.org/10.1515/jbnst-2026-0001)
estimate lagged interactions including the adjustment in European data.
This search did not establish priority or identify an exact earlier
match for the specific pooled LAD-scaled fiscal filter and benchmark
suite. The defensible contribution is a comparative experiment.

A new study should first reconcile large country observations using
nominal stocks and flows and independent fiscal-account releases. Test a
different, precommitted economic mechanism with contemporaneously
published inputs and a rolling two-lag LAD comparator. Track which
calendar-year labels were staff estimates at each forecast date. The
already-open validation panels cannot serve as fresh confirmation for
a revised sign filter, hand-picked subgroup or new coefficient.

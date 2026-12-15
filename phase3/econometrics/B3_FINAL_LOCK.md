# B3 implementation freeze: forecast of the fiscal reconciliation gap

Recorded 2026-12-15T07:45:19Z before receipt of the validation calendar.

One claim charged to the eight-slot family. No adjustment to the original
B3 gates or independent overlay. Both time and joint panels are mandatory.
The data engineer holds back the validation extract until receipt of this
commitment. The original full IMF release already exists outside this
validator's workspace. No public preregistration or genuinely new vintage.

* Before seeing the validation extract, development R agreed with all
  1,147 Python keys and all eight forecasts (maximum error <2.1e−13 GDP pp).
  The 583-row fit yields gamma 0.8738934339362; the 1.1533% improvement on
  the hardest MAE comparator (unscaled) is narrow. The largest country
  supplies 51.9828% of the development LAD ratio weight. Do not remove it.
* The final **refit is fixed now**, using only the existing nonreserved
  1984–2012 target-year calendar in weo_dev.csv. Unlike development it
  includes 2003. On 1,827 rows across 133 economies (1,188 active), gamma
  is 0.855372299 rounded to nine decimal places. No parameter search. R
  estimates the unrestricted LAD via the absolute-residual LP's primal
  vertex and numerical dual certificate; the original Python program uses
  a separate LP solver. Both estimate the same criterion.
* Validate 2014–24 targets (2013–23 origins): annual h=1. Group label time
  means nonreserved ISO3, joint means the first SHA256 byte of phase3:ISO3
  is below 64. No input released after t in the reference-year convention;
  reference year is **not** a release timestamp. Preserve every ratio and
  every outlier with the locked positive-GDP and finite S requirements.
  Development-calendar equivalence is checked against the unsealed data.
* Require both the original PROTOCOL.md gate and the additional
  VALIDATION_LOCK.md gate on all prescribed comparisons. For the original
  2- and 3-year blocks use independently generated NumPy integer starts
  (9999 by ceiling(11/L), 0..10, seed 41000+L), decoded and scored in R.
  Use mean absolute error reductions in GDP percentage points, positive
  favorable; lower type-7 0.05/3 quantile >0 for zero and LAD. For the
  overlay all seven comparators must pass. The independent overlay uses
  R-only 49,999-replicate upper bounds on the opposite-signed difference.
  Its calendar requirement already cannot pass (11 years <18), making
  this evaluation at most a short-window historical result, regardless
  of the candidate-specific outcome. Cross-check both panels in Python.
* Additional diagnostics only: loss by target year, largest-country
  leverage, leave-one-country-out evaluation, and observed-through-year
  metadata sensitivity where all three provider last-actual labels are
  known and at least the target year. This does not reconstruct first
  releases. Do not change the gate based on metadata. No model selection,
  tuning, sign flips, clipping or crisis exclusions on held-out observations.

This commitment is internal. Subsequent replay of this already-opened test
is a reproducibility check and never a fresh validation.

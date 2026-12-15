# Statistical audit | What the forecast comparisons establish

**Scope:** [v0.2.0, commit ba8fc48](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/tree/ba8fc4830d88b2b956edf9c77605ab93212e6db0) · statistical review, not human peer review.

**Decision: retain the negative conclusion.** The computations support the reported failure of candidate D. They do not establish that its expected loss is greater than persistence in every setting, that the duration variables have no information, or that three favorable comparisons demonstrate a robust gain. An important practical weakness is extrapolation: the April 2020 forecast was **+10.42** percentage points against a realized **−7.87**. A model that wins more often can still accumulate more error.

## 1. Frozen decision and reproducibility

I scored the archived six-month forecasts independently of the study's code. With four hash-matched ALFRED CSV members I also rebuilt the complete 271-origin D estimation sample as of 15 January 2020. Its coefficients, HAC(6) standard errors, approximate p-values, confidence limits and 67 D forecasts from archived predictors agree with the release to within 1.5 × 10⁻¹². This is not an independent check of every forecast-date release, which requires the separate source and vintage audit. The tracked forecast file's **gap** column is the momentum-plus-gap **prediction**, not the raw 36-month gap; the replay reuses that column name.

Use Δ = mean(|candidate error| − |rival error|); **negative favors the candidate**. This reverses the sign of phase one's reported “gain.” All D quantities below are unemployment percentage points except relative gains and p-values.

| D vs. | Δ MAE | Relative gain | Frozen percentile 95% | HAC(6) 95% | HAC p, two-sided | All five gates? |
|---|---:|---:|---:|---:|---:|---|
| No change | +0.2216 | −22.58% | [−0.2557, +0.9020] | [−0.3940, +0.8372] | .4804 | No |
| Momentum | −0.1590 | +11.67% | [−0.3771, −0.0149] | [−0.3383, +0.0204] | .0824 | Yes |
| Momentum + gap | −0.1430 | +10.62% | [−0.3230, −0.0190] | [−0.2932, +0.0072] | .0620 | Yes |
| Direct AR(6) | −0.1978 | +14.12% | [−0.4989, −0.0128] | [−0.4534, +0.0579] | .1295 | Yes |

Only the frozen percentile intervals enter the original decision. D had 67 eligible origins of 77 planned (minimum 55). Against persistence it missed the 0.02 pp and 5% MAE reductions, upper interval limit below zero, and RMSE hurdle (3.431 vs. 1.936). Only the 2021-onward MAE condition passed. Drift was descriptive. All 20 gate flags, the overall decision, 54 period metrics, five differences and relative gains, and ten percentile endpoints were checked. See [gate detail](results/d_gates.json) and [numerical differences and hashes](results/execution.json). The planned missing months did not become forecast errors of zero; inference applies to the **common, scorable subset**, ending August 2025.

## 2. Statistical strength of the apparent wins

Everything outside the frozen checks is **post hoc**. None of these diagnostics changes the equation, acceptance rule or sample.

- **Dependence.** Adjacent six-month changes share much of the same history. The actual lag-one pair correlations of the loss differences are .504, .665, .611 and .060 in table order. I used a [paired-loss comparison](https://www.tandfonline.com/doi/abs/10.1080/07350015.1995.10524599) and [Bartlett HAC](https://www.nber.org/papers/t0055): for centered loss differences z, variance of the mean is z′Kz/n², Kᵢⱼ = max(0, 1 − |monthᵢ − monthⱼ|/(L+1)). Calendar gaps are not compressed. Intervals use normal critical values without small-sample scaling, not exact tests. For L = 5, 6, 11, 12, 18, no required comparison excludes zero at 95%; L = 0 is a dependence-blind contrast. [HAC](results/d_hac.csv) · [Correlations](results/d_loss_dependence.csv)
- **Bootstrap.** The published 5,000 paired circular draws (seed 1352026, 12 observed rows) are reproducible. Each uses only six start draws, with the last block truncated. The procedure crosses an internal calendar gap and can join 2025 to 2020. Changing the block length to 3, 6, 9, 18 or 24 retains the direction of the three favorable percentile intervals. Enumerating all 46,656 resamples of six whole origin years, keeping the partial final year and weighting by observed rows, also gives those signs. This second design ignores cross-year dependence. Neither creates extra episodes. Reflecting the published percentile endpoints around the observed estimate (the basic interval) gives upper limits **+.0592, +.0370, +.1034** against the three fitted rivals. The disagreement reflects asymmetry and scant independent shocks; the alternative is not automatically more accurate. These are conditional loss intervals, not prediction intervals or proof of 95% coverage. [Block sensitivity](results/d_bootstrap.csv) · [Whole years](results/d_year_resampling.csv)
- **Multiplicity.** The original rule requires passing *every* rival. This conjunction is not a search for any one significant win and does not automatically require a Bonferroni penalty for the global gate. For separate claims of pairwise success, a four-comparison Bonferroni sensitivity uses .00625 and .99375 quantiles. The AR(6) upper bound becomes +.0110; the other two favorable upper bounds remain just negative. Only about 31 draws populate each extreme tail. [Holm adjustment](https://www.ime.usp.br/~abe/lista/pdf4R8xPVzCnX.pdf) across four HAC(6) comparisons gives a minimum adjusted p of .248. Local families do not correct for every model, period, diagnostic or design decision explored across releases.

## 3. Crisis leverage, specification and benchmarks

D wins 37 of 67 dates against no change and has lower median absolute error (.268 vs. .282), yet higher MAE (1.203 vs. .981). **2020 contributes 80.48% of absolute and 98.90% of squared D error.** No single deletion reverses the MAE deficit (range +.0670 to +.2762). Omitting all 2020 reverses it (−.1048); the gain in 2021 alone is .6401, while the 43 origins from 2022 favor no change (.217 vs. .172). Splitting by calendar month modulo six gives D three winning and three losing subsets. Each has just 10–12 observations; these are not six independent studies. [Period results](results/d_periods.csv) · [Influence](results/d_influence.csv)

The common cutoffs, training window, target, and fixed coefficients are reasonable controls. But beating an overlapping family of extrapolative OLS models is a low bar during an unprecedented reversal. OLS targets squared loss while the primary score is absolute loss. Simple 50:50 averages of no change with D, momentum or AR(6) achieve MAEs of 1.009, 1.044 and 1.106, all below D but above persistence. These untuned examples show sensitivity to shrinkage, **not** validated substitutes. A fair future design would precommit to robust/median fits and shrinkage competitors, retain persistence and specify operational treatment of missing releases. [Benchmark comparisons](results/d_alternative_comparisons.csv)

Training diagnostics explain why nominal significance can mislead:

- The 15+ and 27+ shares correlate .989, with VIFs 55.5 and 57.0. Individual HAC(6) p-values are .208 and .055, but a joint two-slope Wald statistic is 21.59 (p ≈ .0000205). Re-expressing shares as 15–26 and 27+ changes the latter slope to the sum, −1.559 (SE .336) per unit fraction, without changing a prediction. The signal is not evidence of individual duration effects, transition probabilities or causation.
- First-order residual correlation is .739. An auxiliary Wald test of residual squares on predictors is sensitive to bandwidth and not significant after adjustment. Adding squared and cubed fitted values (RESET) and allowing a coefficient split at January 2010 both reject at adjusted p < .001; the January 2008 split does not. Tests use HAC(6/12), omit the six origins with endpoints crossing each split, and apply Holm across ten diagnostic tests. These selected breaks flag possible instability, not an identified break date. RESET could also reflect changing regimes. Significance assumes sufficiently stable moments and weak dependence; the diagnostics themselves give reason for caution.
- Thirteen evaluation momentum values fall outside the training range [−.765, +1.532]. The April 2020 input was +11.169. Its design distance x′(X′X)⁻¹x reaches 6.84 versus a training maximum .105. Out-of-sample distance need not be below one. A constant linear response far beyond observed support is the main practical hazard.

[Training support](results/training_support.json) · [Coefficients](results/training_coefficients.csv) · [Tests](results/training_diagnostics.csv)

## 4. Older studies and selection

[Development comparisons](results/development.csv) reproduce the failed A and B screens. A lost .0213 pp to its aggregate baseline; B gained only .41% against dropping G, below 1%. C's three-state model beats restricted EU by .8524 pp, but loses .0108 to AR(6). Across 14 displayed development comparisons, only C against EU and its mix ablation survives a local Holm adjustment. D's development advantage over AR(6) is .00761 pp (two-sided HAC p = .780). Choosing D after inspecting those scores is model selection, not independent discovery. The later historical window overlaps regimes already studied in phase one; the four stages do not furnish a prospective validation.

[U.S. phase one](results/phase1_us.csv): I recomputed selected scores from archived row-level outputs, not from raw macroeconomic inputs. H1–H6 matched-model Δs are +.12576 (thousand homes), −.00776, −.01833, −.00013, +.01590 (unemployment pp), and −.00718 (payroll log points). None survives Holm across the six matched contrasts (minimum adjusted p .390). H4/H5 aggregate losses within month before inference: 1,200 state rows and 360 division rows each give **120 dates**. HAC lags are four quarters for H1 and six months otherwise. Year splits classify **origins**, not full exposure windows; late-2019 forecasts can straddle 2020. H3 loses .00941 pp to persistence overall and .13008 from 2022. H6 loses .35199 to drift.

[International panels](results/phase1_panels.csv): matched Δ is −.00727 pp for H7 (0.204% gain, below 1%) and +.09812 for H8. Neither sign changes on dropping a single country or year. A supplementary crossed resampling draws whole countries and independently draws synchronized three-year circular blocks, retaining observed cells and recomputing the denominator (10,000 draws, seeds 61215/61216). Percentile ranges are [−.01541, +.00010] and [−.02605, +.25522]. H7's near-zero upper endpoint changes sign with block length. These are stress tests, not calibrated two-way confidence sets: crossing can overweight idiosyncratic noise; countries need not be exchangeable; only 20 and 14 target years are present. Separate clustering in the paper and crossing here both condition on fitted coefficients. Geography, common shocks, omitted fiscal and exchange-rate factors and vintage selection remain unresolved.

**Editorial assessment.** The paper is supportable as a transparent negative forecasting study. A claim of general predictive superiority would require materially new forecast episodes, a timestamped prospective protocol and a broader fixed benchmark set. The reproduced arithmetic cannot answer originality, causal identification or source authenticity.

## Reproduction

Run from a full Git clone containing the audited SHA. Set `AUDIT` to the directory containing this file. The core call reads pinned Git objects, not a mutable working tree. Python, NumPy, pandas and SciPy versions are in [execution.json](results/execution.json).

```sh
python "$AUDIT/audit.py" --repo . --out build/statistics-core
```

This needs no downloads and checks B, C, D and D-development scores from tracked forecasts. I reran this entry point; D results were byte-identical to the expanded run. Only the differing [core manifest](results/core-check/execution.json) and [development subset](results/core-check/development.csv) are retained separately.

The expanded run requires untracked source snapshots and forecast rows. Use the [root replication instructions](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/blob/ba8fc4830d88b2b956edf9c77605ab93212e6db0/README.md) and [follow-up instructions](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/blob/ba8fc4830d88b2b956edf9c77605ab93212e6db0/followup/README.md) in a **separate** v0.2.0 checkout. Create `followup/phase2/raw` before the A collector if absent. Set `SRC` to that checkout. Each optional input can be supplied separately.

```sh
python "$AUDIT/audit.py" --repo . --out build/statistics-full \
  --alfred "$SRC/followup/phase2-data/periods" --revised "$SRC/followup/phase2/raw" \
  --us "$SRC/build/reproduction" --payroll "$SRC/build/payroll" \
  --wdi "$SRC/src/extensions/alt" --credit "$SRC/build/credit"
```

A source and D member hashes must match. H1–H8 input hashes are recorded rather than enforced; the script checks selected forecast scores against the pinned metrics at absolute tolerance 10⁻⁸. Provider changes or missing archived inputs can prevent the full run. Matching summary scores alone cannot certify every source row. The audit redistributes no raw downloads.

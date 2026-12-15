---
title: "Independent Scientific Verification of Simple Macroeconomic Forecasting Rules"
subtitle: "Mathematical proofs, replication, and an adversarial assessment of release v0.2.0"
author: "Macroeconomic Rule Discovery research project"
date: "December 15, 2026"
abstract: |
  We verify a fixed public release using independent formal, computational, data, statistical, literature and adversarial checks. Verification is not a finding that a forecasting rule works. The original negative acceptance decision survives the audit. The most immediate reproducibility defect is the omission of two provenance checksums from the reserve-cover extension; the exact archived sidecars repair execution in a disposable checkout. The most consequential inferential limitation is that gains against fitted benchmarks depend on the uncertainty estimator and a small number of macroeconomic episodes. No universal rule, causal mechanism or scholarly priority is established.
fontsize: 11pt
geometry: margin=0.98in
colorlinks: true
linkcolor: MidnightBlue
urlcolor: MidnightBlue
---

# Scope and verdict

The audited object is public release [v0.2.0](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/releases/tag/v0.2.0), commit [`ba8fc48`](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/commit/ba8fc4830d88b2b956edf9c77605ab93212e6db0). The audit appended records without rewriting the original paper or its release tag. All numerical comparisons distinguish forecasts from forecast-error summaries and historical replay from genuine future evidence.

| Dimension | Audit question | Decision |
|:--|:--|:--|
| Mathematical correctness | Are specified identities and conditional bounds derivable? | 100 declarations compiled under stated assumptions |
| Numerical reproducibility | Do the same data reproduce forecasts and losses? | Numerical agreement on tested models; original public reproduction has documented gaps |
| Data integrity | Do original snapshots support the joins and real-time cutoffs? | Scoped reconstruction passed; archival portability is incomplete |
| Statistical validity | Do inferential claims survive dependence, selection and benchmark changes? | Qualified; sensitivity is material |
| Predictive performance | Does any candidate pass its original acceptance gate? | No |
| Economic originality | Has a substantively new relationship been established? | No |

: Audit dimensions are independent. Passing a mathematical or numerical check does not imply valid inference or predictive usefulness.

The project is credited to the Macroeconomic Rule Discovery research project; Alex Chen is project creator and lead. Six separately tasked GPT-6.3 Astra subagents at Max reasoning effort handled the six roles, with a coordinator integrating the evidence. The code was executed. This is an independent-team AI audit, not human peer review, an institutional endorsement or a journal acceptance.

# Formal verification

The pinned Lean 4.25.2 toolchain and Mathlib revision executed the proof suite with warnings promoted to errors. The compiler exited 0. The audit checked all 100 declaration-axiom records, covering real-number identities, inequalities, conditional propositions, concrete counterexamples and exact comparisons. The only transitive axioms reported were the standard Lean foundations `propext`, `Classical.choice` and `Quot.sound` (each appears in 97 records). There is no project-defined axiom, proof admitted with `sorry`, `sorryAx` dependency, or unreported proof obligation masquerading as a theorem.

The checks cover the claims stock recurrence, equilibrium, finite-horizon response, convergence and mixed-partial signs; the sharp housing stock bounds with separate accounting assumptions; transformations and clipping; nesting and the active conditions in reserve and credit interactions; unemployment duration identities and the stored coefficient re-expression; finite-state transition normalization; and elementary identities for forecast loss and least squares. Exact arithmetic checks of published gate comparisons are conditional on the inputs to those checks. Lean does not authenticate statistical data, establish that a true economy satisfies the recurrences, certify the entire R or Python runtime, or show that a forecast will generalize.

Counterexamples clarify where the algebra is easy to overstate. Slower exit rates give a strictly larger multi-period response only with positive conversion, legitimate probability bounds and a horizon beyond one week. The technical supplement supplies those restrictions more explicitly than the main text. Clipping need not preserve subtraction of logs. A stochastic transition matrix alone does not prove that the final employment-plus-unemployment denominator is positive. The housing lower bound is a feasible accounting bound and not an observed cohort.

# Reproduction and reproducibility

## Same-code benchmark

From a fresh local clone of the public tag, eight release unit tests passed. On retained source archives, the coordinator ran the released U.S. national, state, division, housing, payroll, WDI, IMF/BIS and unemployment follow-up programs. Across 12 report objects, all 2,608 numerical fields present on both sides were exactly equal. Checksum metadata differ for the initial national test because the original reports hash provider HTML tables and the replay collector emits CSV, including a merged weekly series. The six original HTML hashes match the original report and all 5,148 overlapping numeric observations match. Weekly replay inputs have longer histories; the streams are not byte-identical.

A cold public WDI checkout fails when the forecast code tries to read the absent protocol digest. The separate IRLS audit also expects an absent implementation-fix digest. With both original archived checksums restored in a disposable clone, the published WDI result ran and the IRLS audit reproduced individual forecasts to within \(4.35\times 10^{-7}\) pp. The two sidecars are in the appended audit support files; neither the historical tag nor numerical results were rewritten. In an additional offline probe, changing only a source timestamp's UTC representation from +00:00 to Z caused the audit to reject the file, even though the provider data did not change.

Two smaller usability defects matter. The A collector expects an untracked raw-data directory the public instructions do not create. The D forecast CSV overwrites its intermediate `gap` feature column with the forecast from the momentum-plus-gap benchmark. Its `gap` values are valid for comparing forecasts; they must not be read as the raw predictor. That overwrite occurs after model inputs have been used, so it does not invalidate the reported forecasts.

## Independent R implementation

A fresh R 4.5.0 implementation used original BLS/ALFRED snapshots and the written method rather than translating the release's Python. For D, the R code reproduced all 77 planned origin and target dates (including 10 exclusions), 402 forecasts across six models, 54 level-loss summaries, and all 20 acceptance conditions. The maximum discrepancy was \(2.49\times10^{-14}\) pp on forecasts and \(1.78\times10^{-14}\) on the reported loss metrics. D's MAE remained \(1.20304\) pp versus \(0.98142\) for no change. Comparisons based on an independent R bootstrap stream are not bitwise comparisons: all 20 A–D interval comparisons retained both endpoint signs, with a largest endpoint difference of 0.00516 pp.

| Experiment | Observations | Candidate MAE | Unit |
|:--|--:|--:|:--|
| Revised national claims | 300 | 0.5606557 | Percentage points |
| National real-time claims | 175 | 0.7596995 | Percentage points |
| State claims and LAUS | 1,200 | 1.0217750 | Percentage points |
| Census division claims | 360 | 1.0486344 | Percentage points |
| Payroll outcome | 175 | 1.1982246 | 100 log-points |
| Housing completions | 103 | 8.520472 | Thousands of homes |
| WDI reserve cover | 3,100 | 3.557660 | Percentage points of GDP |
| IMF/BIS growth | 448 | 2.250287 | Percentage points |
| Follow-up A | 114 | 0.3447790 | Percentage points |
| Follow-up B | 114 | 0.2837286 | Percentage points |
| Follow-up C, three states | 114 | 0.2926933 | Percentage points |
| Follow-up D | 67 | 1.2030401 | Percentage points |

: Selected independently reproduced R results. Each entry uses its own outcome and sample; the values should not be compared across different units.

Across 30,763 forecast cells checked (not unique observations), the largest absolute discrepancy was \(4.35\times 10^{-7}\) pp in WDI; IMF/BIS differed by at most \(1.31\times10^{-7}\) pp. All other model forecast discrepancies were below \(2.4\times 10^{-13}\). All 121 deterministic comparison groups met their tolerances after correcting an initial R data assembly omission: eligible August–December 1999 training bridge rows must enter the revised claims forecast as each outcome becomes available. The original R run and reason for correction are recorded.

The housing AR/starts alternative was underspecified in the narrative. The initial reasonable R proxy produced an MAE of 8.489879 thousand; exact feature labels from the archived metadata permitted a separately documented reconstruction. The distinction is between reproducibility from the narrative alone and matching the full release specification. The WDI replay used the archived pre-model country panel; the IMF/BIS reconstruction independently parsed the provider JSON and ZIPs. R source, archived outputs, residual discrepancies and bootstrap variations accompany the report.

# Data and release timing

The data auditor verified 39 retained ALFRED series archives, encompassing 61,281 reported intervals and 21,168 monthly keys, with no overlapping or missing effective-date intervals within the returned period histories. Forty-two keys were never numeric. The auditor independently reconstructed 271 D training rows, the 77-origin evaluation calendar, exactly 67 scored origins, and the ten exclusions; the longest and shortest realized forecast-cutoff-to-target-release lead times were 219 and 167 calendar days. This is an archived-information-set check, not a guarantee that every historical release was captured.

A direct official BLS cross-check matched all 292 values in 73 archived Employment Situation releases. Of 1,436 archive-versus-BLS date comparisons, 1,435 agreed using documented historic-calendar reconciliation; the remaining UNEMPLOY release in March 2000 is dated a month later in ALFRED, outside D’s scored sample and irrelevant to the January 2020 training snapshot cutoff. Fresh authoritative downloads reproduced all four D CSV members byte for byte, but none of the four outer ZIP hashes matched. The release scripts require the exact ZIP bytes and consequently reject these equivalent re-downloads. Audit metadata preserve both fingerprints; future tooling should validate the uncompressed CSV and record container differences separately. The audit also verifies dated BLS release comparisons and official source hashes, with exceptions kept rather than silently imputed. Fresh World Bank, IMF, and BIS source inputs matched the recorded five international hashes and reproduced the international panel coverage. The standard BIS debt-service database was introduced in September 2015; 128 of 448 scored growth outcome rows are from 2011–2014, before it was available as that regular database. The score is a revised-data historical test, not an implementable real-time forecast in that interval. Independent weekly-claims and LAUS construction recovered 106,583 state records across 50 states and the final state/division samples of 12,689/1,886 training rows and 1,200/360 test rows. The feature join checked the lagged claims date rather than trusting row adjacency.

Changing both target endpoints to latest revisions changes all 67 scored D outcomes; the mean absolute difference is 0.0461 pp. This is a different target, not proof of leakage. The retrospective 2010–2019 development selection used revised inputs: 190 of 1,248 pre-2020 series-month entries differ from the January 2020 version. The scored D features are vintage-controlled, but selection is not a historical real-time exercise. Independent seasonal adjustment also means the residual difference of 15+ and 27+ weeks does not exactly reproduce BLS's separately adjusted 15–26-week series: 65 of 271 fit rows and 13 of 67 scored rows differ by a thousand persons. Interpret the decomposition as algebra on reported nested inputs rather than a data source for the separate published series.

# Statistical reliability and robustness

The vintage duration model D has MAE \(1.20304\) pp against \(0.98142\) for no change across 67 common origins. It failed the predeclared overall gate, even though its MAE was lower than for three fitted controls. The smaller 2021-onward aggregate advantage over no change was dominated by 2021; the unchanged forecast wins across 2022 through August 2025. None of these data are genuinely prospective evidence.

The original percentile circular bootstrap is reproducible. It is not decisive statistical evidence. On calendar-aware Bartlett HAC(6) loss tests, the two-sided \(p\)-values for D versus momentum, momentum plus gap and direct AR(6) were 0.0824, 0.0620 and 0.1295. On reflected basic circular-bootstrap intervals, all three upper endpoints exceeded zero (0.0592, 0.0370, and 0.1034 pp). These are post-hoc robustness comparisons, not replacements for the frozen gate. The fact that success required passing all controls is distinct from claiming simultaneous significance for selected positive contrasts. Familywise adjustments are reported as sensitivity, not a claim that the original conjunction must be Bonferroni-corrected.

The D duration shares were almost collinear (correlation about 0.989; VIFs around 55–57). A joint HAC Wald test of both share coefficients is stronger than either individual coefficient test; nonetheless, specification RESET and a 2010 coefficient-shift diagnostic remained small after local Holm correction. The 2020 origins contributed 98.9% of D's full-sample squared error; 13 of 67 momentum inputs fell outside the training range. In April 2020, 3-month momentum was approximately +11.17 pp against a training maximum of +1.53 pp. No deletion of a single origin overturns D's overall MAE deficit against no change. These facts counsel against extrapolation and against reading the coefficients as stable economic parameters.

For the older exercises, full-precision archived row losses agree with the headline summaries. The national, geographical and payroll improvements generally fail dependence-adjusted or multiplicity-sensitive comparisons; the WDI effect is small and the IMF/BIS candidate loses on its average. Extra cross-country synchronized-block stresses are exploratory. Real macroeconomic forecast errors are dependent over time and across countries; row counts exaggerate independent information.

# Prior art and substantive claim audit

A new independent search revisited the proposed mechanisms and closest equations. Prior studies already use unemployment inflows and outflows to forecast unemployment, stock and construction flows to explain completions, reserves and current-account behavior to analyze reversals, and debt service and credit growth to forecast GDP. Duration-specific labor-market transitions, current duration bins, synthetic-cohort ratios and recall risk likewise predate the study. In particular, [Ochsen (2008, pp. 15–16)](https://www.econstor.eu/bitstream/10419/39724/1/610649833.pdf) already regresses log unemployment on two duration shares with an omitted third category. Ochsen uses different bins, controls, data and a level target, so the precedent limits substantive originality without duplicating the six-month U.S. vintage benchmark. The credible contribution is a set of narrowly specified comparisons, not priority for a mechanism or equation family.

The audit flags two citation defects as bibliographic, not numerical: the published printed reference names Garimella with the wrong initial (the author is Rohit Garimella), and a journal-version Drehmann–Juselius citation directs the reader to the 2013 BIS working-paper version. The separate originality memo documents search queries, primary-source locations, and what cannot be established by a literature search.

The adversarial reviewer independently recovered all eight headline phase-I loss summaries from retained per-origin output. Across 12,262 scalar consistency comparisons, including the follow-up, the largest numerical discrepancy was \(2.27\times10^{-13}\) in the units of the respective checked quantities. These are consistency comparisons, not independent forecasts or observations. A matched comparator can still differ through re-estimation: 96.68% of the WDI net gain and about 90.6% of the BIS net deterioration accrued on rows where the proposed interaction itself is zero. This is compatible with the model formulas, since adding the term changes other fitted coefficients. It falsifies an interpretation that the measured net gain or deficit arose primarily where the interaction was active, not the reported numerical result. D won 37 of 67 origins individually but had higher full-window mean loss, and its MAE defeat survived all leave-one-origin deletions. The direction of an average improvement, frequency of wins, magnitude of misses, and significance are distinct.

The adversarial tests also extracted distributional sensitivity: April–June 2020 alone contributed about 25.93 pp of cumulative excess absolute loss for D against no change, more than the 14.85 pp overall. One should neither exclude those difficult periods by hindsight nor assume the concentrated losses generalize. The substantive verdict is therefore a reproducible negative-results study with publication-quality reporting improvements still needed, especially on raw archival recovery and test independence. It does not establish a forecasting law, causal channel or proof that the hypothesized effect is absent in every setting.

# What would strengthen the research

1. Use a fully timestamped prospective forecast ledger with an explicit baseline and a frozen, genuinely new holdout. Keep archival gaps and revised values labeled separately.
2. Benchmark a parsimonious no-change forecast, tuned persistence chosen within training, and a well-specified flow comparator. Use the same release eligibility rules for all competitors, with a fixed plausible fallback when a long-history feature is unavailable.
3. Treat individual pre-fit coefficient signs and model selection as exploratory when terms are correlated or break stability. Report error by regime, leakage checks, and multiple-inference sensitivities alongside point losses.
4. Fix packaging and data-schema ambiguities without changing archived outputs. Have a human empirical macroeconomist review the released artifact, claims and reporting before interpreting it as journal-ready.

The accurate conclusion is narrow: specific benchmark results are reproducible, the mathematical statements have explicit conditions, and no proposed rule clears the scientific acceptance standard. The audit improves the evidence record rather than discovering a new rule.

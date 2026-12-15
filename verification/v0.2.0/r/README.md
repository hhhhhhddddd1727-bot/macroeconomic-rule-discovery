# Independent R replication of the macroeconomic forecast tests

**Finding.** The negative decision survives a separately written R implementation. The release's D equation reproduces, but its mean absolute error (MAE) was 1.20304 percentage points versus 0.98142 for no change. The paired difference was +0.22162 pp. D therefore fails its overall criterion, even though it beat the three fitted controls. This result is about a historical sample, not a mathematical proof or a prospective forecast.

Scope: [v0.2.0, commit ba8fc48](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/tree/ba8fc4830d88b2b956edf9c77605ab93212e6db0), paper ``3–7, experiment protocols, follow-up specifications, diagnostic design and international extension protocols. This AI audit used R 4.5.0 and jsonlite 1.9.1. It recalculates forecasts and estimation from archived inputs without calling or translating the study's Python analysis. The published headline results were known. Independence here means separate implementation, not a blinded test, a new sample, independent source collection or human refereeing.

## Evidence

| Experiment | Test observations | R candidate MAE | Key comparator MAE |
|---|---:|---:|---:|
| Revised national claims | 300 | 0.560656 | 0.568420 additive |
| ALFRED claims | 175 | 0.759699 | 0.750286 no change |
| Payroll loss | 175 | 1.198225 | 0.846238 drift |
| State holdout | 1,200 | 1.021775 | 0.987750 no change |
| Division holdout | 360 | 1.048634 | 0.900278 no change |
| Housing | 103 | 8.520472 | 8.394712 total stock |
| WDI external adjustment | 3,100 | 3.557660 | 3.564932 additive |
| IMF/BIS real growth | 448 | 2.250287 | 2.003795 median trend |
| A: temporary layoffs | 114 | 0.344779 | 0.323468 aggregate |
| B: duration contrast | 114 | 0.283729 | 0.284893 without contrast |
| C: participation flows | 114 | 0.292693 | 0.281898 direct AR(6) |
| D: current shares | 67 | 1.203040 | 0.981419 no change |

Units: percentage points except payroll (100 log points) and housing (thousands of homes). The WDI target is the change in the current-account balance as a percentage of GDP. A, B and C reuse the same development sample. The duplicate control forecasts and overlapping outcomes in the tables are not independent evidence.

- [Follow-up discrepancies](results/followup_discrepancies.csv): R reconstructed the 271-row D estimation sample and the [77 planned forecast dates](results/D_calendar.csv), including ten exclusions. The maximum differences were 2.49 × 10⁻¹⁴ pp for 402 D forecast cells and 1.78 × 10⁻¹⁴ for the 54 period metrics. All 20 individual gate conditions agree. In the public forecast CSV, `gap` is the forecast of the momentum-plus-gap model, not the gap regressor. B and C agree across 798 forecasts apiece. No public A row-level prediction table was available, so its checks use coefficients, HAC inference, losses and paired contrasts.
- [Original discrepancies](results/original_discrepancies.csv): all 28,765 original-study forecast cells checked using optional retained row files agree within numerical tolerances. Maximum absolute deviations are below 2.4 × 10⁻¹³ outside the two Huber fits. WDI and IMF/BIS reach 4.34 × 10⁻⁷ and 1.30 × 10⁻⁷ pp respectively. R uses independent fixed-threshold iteratively reweighted least squares, stopping at a coefficient change below 10⁻¹² and checking the score. The small differences do not affect decisions.
- [Training diagnostics](results/diagnostic_wald.csv): 90 coefficient records with HAC inference, VIFs, condition numbers, ADF statistics and lag choices, KPSS statistics and the six Wald/Holm comparisons reproduce. The ADF and KPSS p-value interpolation algorithms were not replicated. The residualized national interaction's sum of squares is concentrated in May 1980 (26.10%). Evidence of nonlinearity or instability is not remedied by numerical agreement.
- [Bootstrap differences](results/bootstrap_differences.csv): all 20 A–D paired comparisons retained both endpoint signs. The maximum absolute endpoint difference was 0.005159 pp or less. R uses Mersenne-Twister with rejection sampling, not NumPy's stream. D versus no change gives [−0.25661, +0.89939] in R, versus [−0.25572, +0.90198] in the release. These are distinct Monte Carlo draws, not a bitwise match. [Observed-row HAC(6)](results/D_paired.csv) also illustrates sensitivity: all three fitted-model loss-difference intervals include zero. This diagnostic does not replace the frozen percentile criterion.

## How to reproduce

Requirements: a local Git clone containing the pinned commit, Bash, Git, tar, GNU sha256sum, R with standard packages and jsonlite. Use the same **external** input layout as the coordinator's replay. The script needs no credentials or network, creates a new output directory and does not change the original checkout. It checks all 29 input hashes before analysis. Start from this directory:

```bash
sha256sum -c code.sha256
bash run_r_replay.sh /path/to/repository /path/to/inputs /path/to/new-output
```

The driver copies just the R scripts into the new directory, loads comparison tables from the pinned Git tree *after* fitting, and writes results and logs under `results/` there. `_local/` contains sensitive-to-license source links, cached release records and derived row files. Do not redistribute it. To use an alternative R executable, set `R_BIN` to its absolute path.

| External input path | Source archive or collector in v0.2.0 |
|---|---|
| `us_raw/{input,vintage_input,state_input}` | `data/raw` after the national and geographic collectors (`src/collect_data.py --scope all`): FRED series and matched weekly claims CSV, ALFRED interval ZIPs, ETA 539 and LAUS files |
| `payroll_periods/PAYEMS_periods.zip` | `src/extensions/validation/retrieve.py`; the other three vintage files are byte-identical to the US archive |
| `wdi.csv` | Initial WDI country-year extract from `src/extensions/alt/fetch.py`. The R audit starts from the source-value panel, not World Bank API payloads. |
| `imf_sources/NGDP_RPCH.json`; `intl_sources/{BIS_DSR,BIS_GAP}.zip` | IMF DataMapper JSON and BIS flat files from `src/extensions/data`; not the processed annual panel |
| `a_raw`; `b_raw`; `c_inputs`; `d_periods` | `followup/phase2/raw`, `followup/phase2-duration/raw`, `followup/phase2-flows/inputs` and `followup/phase2-data/periods`, collected as described in the [release instructions](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/blob/ba8fc4830d88b2b956edf9c77605ab93212e6db0/followup/README.md) |

The [input manifest](inputs.sha256) lists the exact filenames in the driver's staged layout. Some data are historical downloads or assembled source-value extracts, not immutable upstream resources. A fresh download, archive repack or vintage revision can change these fingerprints. The strict driver stops in that event. It does not claim that every original byte is recoverable today. Unpack and compare member hashes separately for a suspected ZIP repack before describing any alternative run. Data licenses are separate from the code license. See the release's [data registry](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/blob/ba8fc4830d88b2b956edf9c77605ab93212e6db0/data/sources.csv) and [international source terms](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/blob/ba8fc4830d88b2b956edf9c77605ab93212e6db0/src/extensions/data/SOURCES.md). No raw provider observations or private row panels are bundled.

**Two tested comparison modes.** With matched inputs and only v0.2.0's public comparison outputs, [the driver checked 97 groups, 5,325 fields and 1,998 forecast cells](results/public_comparison_execution.log). To repeat the more extensive comparison, supply a fourth path with the nine retained row-level reference outputs specified by [optional_comparators.sha256](optional_comparators.sha256). These are not distributed. They are not regression inputs. [That run](results/execution.log) covered 121 groups, 47,504 fields, including 30,763 forecast cells. Counts include labels, diagnostics, repeated models and controls. The comparison CSVs report numerical tolerances explicitly: generally 10⁻⁹ for ordinary calculations, 10⁻⁸ for scaled diagnostic/auxiliary table comparisons, 10⁻⁶ for Huber estimates and forecasts. These audit tolerances are separate from economic acceptance thresholds and were not externally preregistered.

## Implementation and corrections

1. `common.R` parses inclusive real-time periods and implements OLS/HAC and paired circular resampling. `followup.R` computes D from the intersection of numerical unemployment and labor-force vintage intervals, plus A–C from historical component series and gross flows. All pairing in this audit uses **candidate absolute loss minus comparator**; negative favors the candidate. The D fit uses the January 15, 2020 snapshot only; evaluation uses next-month fifteenths and the first joint target vintage. Missing dates are not filled. Twelve-row blocks can bridge gaps. Normal-reference coefficient SEs use six lags without finite-sample correction.
2. `national.R` enforces calendar Saturdays, 21 matched weeks, six-month leads and availability cutoffs; the initial ALFRED fit uses the April 2010 snapshot. `supplement.R` sources it, adds housing comparators and reconstructs training diagnostics. For training HAC in the original US study, lag 4 or 12 uses the n/(n−k) adjustment; half and double bandwidths are also reported. Original-study block checks are independent R sensitivities, not a promise of identical random draws. US tests use 5,000 draws and seed 1352026 except payroll (302641). Geographic tests resample aligned monthly average losses. International tests use 10,000 draws, separate country resampling and three-year circular blocks, seeds 51215 and 51216.
3. `geography.R` starts from the ETA 539 and LAUS tables, aligns the reflected continuing week, builds division sums only from complete membership, and repeats four region and nine division holdouts. `international.R` uses annual WDI records and independently joins IMF growth with Q4 private-sector BIS data, splitting by full ISO3 SHA-256 modulo 5. `compare_*.R` and `verify.R` account for discrepancies. Not every secondary diagnostic or plot was reproduced.
4. Local initial implementation hashes and run milestones are in [frozen.sha256](frozen.sha256) and [freezes.log](freezes.log). They record what was run, not external timestamps. Early connection handling, ISO-date ordering and LAUS missing markers required parser fixes. The first R comparison of D treated a blank CSV date as different from JSON null for the one unavailable endpoint. The revised reader normalizes that representation. Likewise logical flags spelled `True/False` are parsed as logical values before comparison.
5. The first revised-data R recursion incorrectly omitted origins August–December 1999 forever rather than admitting their targets as they matured. Its interaction MAE was 0.5606805; 1,495 of 1,800 forecast cells differed by more than 10⁻⁹, by at most 0.022694 pp. This was a **replication bug**, not an error in the release. The [correction](national_correction.diff) restores those origins only when eligible. The [initial script](history/national_initial.R.txt), [initial comparison](history/compare_original_initial.log) and [corrected comparison](results/compare_original.log) make the change inspectable. The fixed fit was unaffected.
6. The original narrative does not state the exact AR/starts lag structure. The first R proxy (one completion change and the starts gap) gave 8.489879 thousand versus the published 8.465128; the first joint proxy gave 8.496436 versus 8.536340. Both are retained as `_proxy` rows, **not** as matches. After examining the public coefficient labels, the supplemental AR/starts design used an intercept, ΔCₜ, ΔCₜ₋₁, Sₜ−Cₜ, Sₜ₋₁ and Sₜ₋₂. The joint design used an intercept, both conversion gaps, Sₜ−Cₜ, Uₜ and the same two completion changes. Both then matched. This verifies the full package, not the sufficiency of the prose.

The reproduction confirms the reported historical behavior of these specifications. It cannot establish structural invariance, causal identification, future performance or scientific priority.

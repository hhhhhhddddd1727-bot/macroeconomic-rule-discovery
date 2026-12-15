# Reconstructing the published fact: statement and press conference surprises

**Scope.** This is a numerical replication of **Table 1 only**, printed p. 14 (PDF p. 16), in Miguel Acosta, Andrea Ajello, Michael Bauer, Francesca Loria & Silvia Miranda-Agrippino, [*Financial Market Effects of FOMC Communication: Evidence from a New Event-Study Database*](https://www.frbsf.org/wp-content/uploads/wp2025-30.pdf#page=16), FRBSF Working Paper [2025-30](https://doi.org/10.24148/wp2025-30), revision August 27, 2026. It reconstructs the published scalar facts before interpreting a separate two-contract diagnostic. It does not replicate the authors' other figures or identify the effects of a press conference.

## What replicated

| Published panel | Paired dates | Printed correlation | Recovered correlation | OLS: PC on STMT |
|---|---:|---:|---:|---:|
| Since first press conference | 81 | −0.14 | −0.13770 | −0.13474 |
| April 2011 to January 2022 | 58 | +0.23 | +0.22714 | +0.15259 |
| March 2022 to December 2024 | 23 | −0.27 | −0.26796 | −0.31021 |
| 2015 to 2019 | 24 | +0.44 | +0.43930 | +0.33341 |

The last column of the paper is a **Pearson correlation**, not an OLS slope. Regressions here include intercepts and use the identical matched sample. The correlation is unitless; the slope multiplies a one-basis-point statement surprise. Neither statistic estimates how much the Chair deliberately corrected the statement.

* With whole calendar months/years as printed, 25 of 26 numeric cells match to two decimals, including every correlation. The exception is the pre-liftoff minutes SD: 0.913629 basis points for 87 releases versus 0.92 printed.
* **Post hoc calendar check, not a change to the baseline.** The first press conference occurred April 27, 2011. If both rows starting in April 2011 instead begin on the first press conference date, the April 5 minutes drop out. The pre-liftoff minutes SD becomes 0.918867 (86 releases), and the since-PC minutes SD 1.103801 (109 releases). Then 26 of 26 numeric cells match to two decimals. The same printed values could arise under other choices; the public package contains the factor script, not the authors' date-slicing code for Table 1. Merely extending the original pre-liftoff endpoint one month to February 2022 yields 0.936837, not a match.
* As a separate computational check, the full December 2026 snapshot reconstructs all 835 nonmissing values in the public factor files (281 STMT, 97 PC, 281 ME, 176 MIN), with identical keys and missingness and maximum absolute difference below 5 × 10⁻¹⁶ percentage points on the tested machine. This is a code check, not a forecast or independent economic validation.

## Data and replay

Run from this directory, with Python and NumPy, pandas and openpyxl. Tested with Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 and openpyxl 3.1.5.

~~~sh
python table1.py --fetch
# Or use pre-existing, matching originals and write separate comparison files:
python table1.py --input ../data/private --output /tmp/table1-replay
~~~

The [SF Fed USMPD page](https://www.frbsf.org/research-and-insights/data-and-indicators/us-monetary-policy-event-study-database/) supplies [USMPD.xlsx](https://www.frbsf.org/wp-content/uploads/USMPD.xlsx) and [monetary-policy-surprises.zip](https://www.frbsf.org/wp-content/uploads/monetary-policy-surprises.zip). The December 10, 2026 release was checked on December 15, 2026. The source URLs are mutable: the optional download accepts only matching SHA-256 hashes, never replaces an existing file, and stops on drift. Future readers need the matching originals if the source changes. Raw third-party materials and source scripts are not included or relicensed here. The paper PDF checked had SHA-256 `d5ec6ce65460a28f9c48993b5ac5d453e24cb55026a1e575c08e8705b81fc5c4`.

`table1.py` is a fresh Python implementation of the public methodology, using Bauer and Foshee's `mps.R` in the archive as a specification. This script neither sources nor executes downloaded code. The dated ZIP includes one-year Treasury yields (`y1.csv`, SVENY01), a snapshot of the [Federal Reserve Board yield curve data](https://www.federalreserve.gov/data/yield-curve-tables/feds200628_1.html). The bundled series stops December 4, 2026, before the latest meeting. Re-running the authors' unmodified script today may refresh those yields. Here the embedded snapshot is deliberately kept fixed for comparison with the embedded factor files.

## Estimator

1. Work separately on each event sheet. STMT (statements), PC (press conferences), and ME (entire monetary events) use MP1, MP2, ED2, ED3, ED4. MIN (released minutes) starts in 2005 and omits MP1, which is zero by construction. MP1 and MP2 refer to the current and next scheduled policy decision. ED labels refer to quarterly Eurodollar futures and, from January 2022, aligned SOFR contracts. ED2/ED4 then use the third/fifth active quarterly SOFR contracts, not fixed two/four-month rates. See [Online Appendix A.4](https://www.michaeldbauer.com/files/fed-mps_online_appendix.pdf#page=9).
2. Restrict the estimation sample **before** standardization to the end of 2024 for the paper, with a separate full-snapshot fit only for the computational check. Drop incomplete inputs for each event type. Center and divide each input by its sample SD. Compute the first principal component score z by SVD. Form daily first differences in SVENY01 **before** matching dates, then fit Δy = α + βz + ε on days with a yield change. Define the surprise as βz, not the fitted value α + βz. A sign flip of the PC score cancels in the product. These are full-sample factors, not real-time innovations.
3. Retain all factor dates, including dates without a matching yield. The 2024 cutoff recovers 265 statements/monetary events, 81 press conferences and 160 minutes. The normalization uses 263, 80 and 160 observations, respectively. The two Sundays without yields are May 9, 2010 (STMT/ME), and March 15, 2020 (STMT/PC/ME). The full-snapshot yield normalization also loses December 9, 2026.
4. Report each event type's available-date sample SD in basis points (100 times percentage points). Only the correlation uses paired dates. ME is a separately estimated factor, not the sum of two PCA scores. No adjacency filter is imposed in this replication.

The authors' [Online Appendix A.3, Figure A.1 and footnote 3](https://www.michaeldbauer.com/files/fed-mps_online_appendix.pdf#page=6) describe the windows. The statement runs −10 to +20 minutes from its release, the press conference −10 to +60 from its start. Endpoint prices are medians over ten-minute intervals centered on those times, subject to widening when prices are sparse. A 30-minute gap thus places the end of the first change and start of the second at the same nominal price interval. This is a measurement issue worth investigating, not evidence that the reversal was caused by noise.

## Output guide

* `table1_comparison.csv`: printed versus recovered statistics, numeric differences, sample sizes and rounding checks. Blank cells were not imputed.
* `first_pc_sensitivity.csv`: full alternate replay with only the April 2011 start-date convention changed.
* `correlations_not_slopes.csv`: two directions of OLS and the Pearson coefficients, on matched dates.
* `normalization.csv`: PCA variance shares, observation counts, yield-date exceptions.
* `replication.json`: workbook, archive and member hashes, discrepancies and match counts. The pipeline errors on factor date/missingness disagreement or absolute discrepancies above 10⁻¹⁰ percentage points. Floating-point residuals can vary across numerical libraries.

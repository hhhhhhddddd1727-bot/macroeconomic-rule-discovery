# What did earlier work find about rate reversals?

**Scope.** Byun, Fees, Jacobson and Walker (2026), [*The Fed’s Fine-Tune: Coarse Statements and Predictive Pressers*](https://doi.org/10.17016/FEDS.2026.029), FEDS 2026-029, is a staff working paper. Figure 2 compares the press-conference rate move with the preceding statement move for the **same** one-year-ahead contract. The authors describe a positive relationship for Bernanke/Yellen, a Powell slope not statistically distinguishable from zero, and individual reversals, especially in 2022–24. Their content-based explanation is that a press conference can refine a coarse statement. Neither a single opposing move nor a regression slope identifies that explanation. This check does not reproduce the authors’ language model, sentiment measures, policy projections or structural estimates.

**What is and is not recoverable.** Section 3.1 uses CME DataMine transactions. The Board’s [accessible archive](https://www.federalreserve.gov/econres/feds/files/feds2026029.zip) contains only two HTML files, a paper and figure descriptions, not the tick data, paired event values, or estimation code. The [PDF](https://www.federalreserve.gov/econres/feds/files/2026029pap.pdf) embeds Figure 2 as a raster. Our script independently **reads the plotted fitted lines**, not individual points. It locates the original axis ticks, finds the centroids of two separated, unobstructed line segments per chair group, and corrects for the unequal horizontal and vertical pixel scales. A two-pixel perturbation in the vertical difference changes these slopes by about 0.0034 and 0.0020, respectively. This is a resolution diagnostic, not statistical uncertainty or a bound on digitization error. It cannot recover the original regression sample.

| Period | Approx. plotted slope | Public-data slope | Pairs | Own 90% reference interval |
|---|---:|---:|---:|---:|
| Apr 2011–Jan 2018 | +0.144 | +0.149 | 28 | [−0.167, +0.464] |
| Feb 2018–Apr 2025 | +0.015 | −0.056 | 54 | [−0.394, +0.282] |
| Jan 2019–Apr 2025, overlapping subset | not plotted | −0.057 | 50 | [−0.397, +0.284] |

**Different-window comparison, not exact replication.** We regress press changes on statement changes with a constant using the [SF Fed USMPD](https://sffed.us/usmpd) December 10, 2026 workbook, ED4, same-date matched statements and press conferences. The contract is fourth Eurodollar through 2021 and fifth quarterly SOFR from 2022 ([Acosta et al.](https://www.frbsf.org/wp-content/uploads/wp2025-30.pdf), §2). Multiply rate changes in percentage points by 100 for basis points; the slope is dimensionless. A total of 83 pairs precede the explicit Appendix A exclusion of Sunday March 15, 2020. We retain March 3, 2020 here. The authors report 85 press conferences for the archive, not a directly verifiable Figure 2 regression count. Our reference intervals use HC3 with a t critical value and n−2 degrees of freedom, not the authors’ fitted-line bands. They are descriptive, not serial-dependence-robust tests or a formal test of a change of chair.

Byun et al. Figure B.2 describes observations from 10 minutes before to 20 minutes after each event starts. The Figure 3 caption instead refers to 20 minutes after the press conference **ends**. USMPD uses −10/+20 minutes around the statement and −10/+60 around the press conference **start**. We cannot align these intervals or verify matching price construction from the released materials. USMPD reproduces the **directions** in the June 15, 2022 example in Figure 3: +6.5 bp at the statement and −22.5 bp at the press conference. The Powell fitted slope changes sign across sources. The public result remains imprecise; the difference cannot be attributed uniquely to window choice, quote construction, or sample composition. Neither source identifies a causal effect of holding a press conference.

## Replay

From this directory, with Python, openpyxl and SciPy installed:

```sh
python compare_byun.py ../data/private/USMPD.xlsx > replay.json
diff -u comparison.json replay.json
```

The optional second argument is a cache directory for the PDF and ZIP; it defaults to the workbook's directory. If absent, the public documents are downloaded into memory. All three SHA-256 checks fail closed if an edition changes. Inputs checked December 15, 2026. The script outputs aggregate estimates, archive contents and the one named public event comparison; it does not distribute the authors’ images or source files. The scalar comparisons are separate from the locked cross-maturity test.

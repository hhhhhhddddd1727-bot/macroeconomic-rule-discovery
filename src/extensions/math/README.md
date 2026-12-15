# Supplemental national-rule diagnostics

- mechanisms.md gives the conditional stock-flow derivations, testable restrictions and sources.
- appendix.md reports results and interprets uncertainty.
- design.md records the supplemental plan before executing the main diagnostics, after the original forecasting study. The matrix, support and concentration audit is an additional descriptive check.
- diagnostics.py reconstructs both estimation samples independently of the forecast program. It compares the four initial coefficient vectors against the archive if results.json is present. It never constructs a validation-period forward change.
- audit.py checks the covariance matrices with a separate matrix formula, verifies the four-week lag identity, and reports leverage, partial sums of squares and joint support.

## Replication

Use Python 3.12 with the packages listed in requirements.txt. From this directory, set DATA below to the path of the folder that contains claims.csv and the four FRED extracts (HOUST1F, COMPU1USA, UNDCON1USA and UNRATE, as .csv or original .txt tables). The two scripts do not download data.

    python -m pip install -r requirements.txt
    python diagnostics.py --input DATA --out rerun
    python audit.py --input DATA --out rerun

When placed at teams/math beside the archived national input folder use --input ../../input. To point to a non-adjacent file, diagnostics.py optionally accepts --archive PATH_TO_RESULTS_JSON; otherwise it looks for results.json in the parent directory of DATA. The optional archived file is used only to validate initial coefficient vectors. Reports mark this check as 'not checked' if no such file is supplied.

Expected: 100 and 379 original training origins, 99 and 378 in the stricter samples. Estimates, stationarity, correlations, collinearity and specification tests are CSV tables. Interpretation and independent matrix checks are JSON. Raw HTML tables versus CSV extracts change input checksums but reproduced byte-identical five CSV tables in our environment. Different numerical-library versions may change terminal digits. Source HTML names in interpretation.json refer to the original FRED archive; the portable equivalents hold the same numeric training series.

The first sample is labelled initial and the second strict. Term codes: mature_gap and total_gap are converted stock less current completions; start_gap is starts less completions; i=x; p is the lagged claims-ratio log change; ip is their product; mom is the three-month unemployment change. Regression targets y are next-quarter completion changes in thousands of homes and six-month unemployment changes in percentage points. Correlations use the named predictor columns, not the original levels. In the table of specification tests, augmented_coef and augmented_se refer to the focal regressor in the augmented equation (the early-period coefficient in the shift regression), not the shift size.


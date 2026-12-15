# Independent R replication

This is an internal AI replication, not external or human peer review. The primary
estimates in R were computed and saved from the lock and workbook before consulting
the primary Python results. The cross-language comparison, extra audit fields and
separately locked error sensitivity followed that first run. The earlier Eurodollar
period is descriptive; an initial uniform diagnostics routine also computed
intervals for it. Those play no role in the design or conclusions, and the release
code does not run inference on this period.

## Reproduce

Run from the repository root in a shell with Python 3.10+, the primary pipeline's
Python dependencies, base R (tested on R 4.5.0), and either sha256sum or shasum.
No R package installation is needed. Keep the checked-out protocol files in LF
format because the scripts check their exact bytes.

    cd phase4
    python replicate_published/table1.py --fetch
    Rscript --vanilla independent/table1.R
    Rscript --vanilla independent/replay.R
    Rscript --vanilla independent/sensitivity.R
    python analysis/reversal.py
    python analysis/sensitivity.py
    python independent/compare.py

The fetch step only accepts matching December 2026 source files. If the
[SF Fed distribution](https://www.frbsf.org/research-and-insights/data-and-indicators/us-monetary-policy-event-study-database/)
has rolled forward, obtain the pinned files from a lawful archive and place
USMPD.xlsx and monetary-policy-surprises.zip in phase4/data/private/; do not
substitute a revised series. The R steps may also run alone on those files.
The workbook parser reads only the pinned spreadsheet's XML layout with
base R and the operating system SHA-256 tool. It checks unique ordered dates,
calendar date versus timestamp, and sheet sizes. Local seconds are rounded to
the nearest integer to remove Excel serial-date floating-point noise. No
private event panel or downloaded provider code is copied to public output.

For a check of **existing aggregate artifacts only**, with no worksheet or
statistical software required, run from the repository root:

    python phase4/independent/compare.py

That command is not an independent raw-data reproduction.

## What the files establish

- [table1.R](table1.R) reconstructs [Acosta et al., Table 1](https://www.frbsf.org/wp-content/uploads/wp2025-30.pdf)
  (paper p. 14, August 2026 revision), not all results in the paper. It takes the
  leading eigenvector of each event type's standardized futures cross-product
  matrix. The slope normalizing the resulting score to daily one-year yield changes
  uses the ZIP's yield history and only dates with a matching daily change.
  A missing normalization observation need not remove a factor score. The sign
  of an eigenvector cancels in this scaling. Paper factors are reestimated through
  December 2024, not truncated after fitting to later observations. Reestimating
  over the archive horizon separately reproduces all 835 supplied scores to
  within 1e-12 percentage points; see [archive_check.csv](archive_check.csv).
- In [table1.csv](table1.csv), volatility is the sample standard deviation in
  basis points. The correlation is Pearson's r on paired meeting dates, not
  a slope. Using inclusive printed months reproduces 25/26 printed cells to
  two decimals. Pre-liftoff minutes SD is 0.91363 bp (87 dates), versus the
  printed 0.92. Starting both affected panels on the first press conference
  (27 April 2011) rather than 1 April excludes the 5 April minutes release,
  gives 0.91887 bp (86 dates), and matches all 26 cells. This is a diagnostic
  after finding the discrepancy, not proof of the authors' exact convention.
- [design.R](design.R) and [replay.R](replay.R) independently implement
  [the frozen screen](../LOCK.md) and report [cumulative counts and estimates](replay.csv).
  STMT, PC and ME counts come before the common-date join; later counts are
  survivors after each successive screen. No SOFR dates are dropped within the
  periods under study. Of 30 distinct earlier dates, 25 have all windows and
  23 are scheduled. The earlier panel includes one 0.50 bp ED4 closure gap.
  A is the near-to-far cross-window covariance minus the far-to-near covariance
  in bp². The net concentration measure is the largest absolute within-meeting
  difference of centered pair products divided by their sum in absolute value.
  The opposed-entry threshold is half the magnitude of A because opposite
  perturbations to the two off-diagonal covariances add; equal changes cancel.
- Jackknife and [leave-year](leave_year.csv) estimates recompute the centered
  covariances for each deletion. Circular blocks of 3 and 5 meetings are sampled
  with replacement for 19,999 draws each, truncating the final block after n
  observations. R uses Mersenne Twister with seeds 52003 and 52005 reset for each
  panel, sample.kind Rejection, and type-7 percentile endpoints. Different
  streams than Python's PCG64 give different endpoints by design. Both
  implementations' intervals contain zero for both lengths and both SOFR
  periods. Neither period qualifies. These are small-sample diagnostics, not
  evidence of population symmetry. No policy announcement is randomized.
- [sensitivity.R](sensitivity.R) separately checks the
  [auxiliary error bound](../analysis/SENSITIVITY_LOCK.md). It constructs the
  minimum-norm joint quote perturbation proportional to the gradient with
  respect to the shared price and recomputes A after undoing the perturbation.
  [The thresholds](sensitivity.csv) are adversarial, not estimated noise levels.
- [compare.py](compare.py) compares deterministic fields from the two sets of
  aggregates at absolute tolerance 1e-10 (date, count, target and categorical
  checks exact). It exits nonzero on a deterministic failure. The
  [comparison](comparison.json) reports all failures, per-section maximum
  differences and independent Monte Carlo endpoint differences, with no
  numerical equality gate on the latter. Reproducibility of those calculations
  does not validate a causal interpretation or the theory.

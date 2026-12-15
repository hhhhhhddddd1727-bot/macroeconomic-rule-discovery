# B3 | When do repeated public-debt reconciliation gaps persist?

**Development passed; independent final tests rejected B3.** This was
a distinct fiscal screen, not a revised sign test of B1. The independent
[econometrics branch](../../econometrics/) refit through 2012 and obtained
γ=0.855372. In 2014–2024:

| Final sample | Economy-years | Zero MAE | B3 MAE | AR(2) LAD MAE |
|:--|--:|--:|--:|--:|
| Time transfer, 139 economies | 1,519 | 5.1933 | 4.3342 | **4.2241** |
| Time and geography, 53 economies | 578 | 4.3313 | 3.6230 | **3.4903** |

B3 reduced MAE by over 16% against zero in both panels, but was
2.61% and 3.80% worse than fitted LAD. The unscaled alternative also
came within 0.51% of B3 in both panels. The evidence does not justify
the extra restriction over an ordinary robust forecasting regression.
See the [final scores](../../econometrics/validation/b3_scores.csv)
and [candidate gate decisions](../../econometrics/validation/b3_decision.csv).
This summary uses the evaluator's aggregate results only. No specification
was revised or retested on the final panels.

## Accounting and economics

Let G denote nominal fiscal-year GDP in the country's currency, D gross
general-government debt, and B overall net lending (negative for a
deficit). Write d=100D/G and b=100B/G. The difference between the change
in gross debt and recorded net borrowing, measured in percentage points
of current GDP, is

    S_t = 100(D_t − D_{t−1} + B_t)/G_t
        = d_t − (G_{t−1}/G_t) d_{t−1} + b_t.

The second equality follows by multiplying 100D_{t−1}/G_t by
G_{t−1}/G_{t−1}. In particular, subtracting consecutive debt ratios
without the GDP correction measures a different object. A constant
rescaling of all G within a currency leaves the ratio unchanged; a
currency break need not.

Stock-flow adjustments can reflect foreign-currency valuation, asset
transactions, timing, changing public-sector boundaries, liabilities or
source error. A recurring component may persist, while a one-time
adjustment may not recur. A transitory error in D_t affects S_t and
S_{t+1} with opposite signs even if true adjustments are serially
uncorrelated. Neither a residual nor its predictability identifies
misconduct, policy intent, or a causal treatment.

Consider the most conservative magnitude shared by two successive
same-direction adjustments:

    m_t = median(0, S_t, S_{t−1})
    forecast(S_{t+1}) = γ m_t.

If S_t and S_{t−1} are positive, the middle observation is their smaller
value; if negative, the middle observation is the one closer to zero;
otherwise zero is the middle observation. Thus the exposure cannot exceed
either observed adjustment in absolute value. It is not robust against
two consecutive bad inputs. For nonzero m, absolute loss satisfies

    |S_{t+1} − γ m_t| = |m_t| |S_{t+1}/m_t − γ|.

Zero-m rows contribute a constant to training loss. The remaining
objective is minimized at a weighted median: the slope of this convex
piecewise-linear sum switches from nonpositive to nonnegative where
the cumulative weight first reaches half of total weight. The locked
estimator takes that first crossing; the program also checks the loss
against an independent linear program. Thus the slope can be sensitive
to a high-exposure country even when individual response outliers are
downweighted relative to squared loss. The forecast is not constrained
to pass the hypothesized sign or size restriction.

### Attribution and prior work

* [Weber (2012), IMF WP 12/39](https://www.imf.org/external/pubs/ft/wp/2012/wp1239.pdf)
  studies stock-flow adjustments and their persistence across countries.
  [Jaramillo et al. (2016)](https://www.imf.org/en/publications/wp/issues/2016/12/31/the-blind-side-of-public-debt-spikes-44336)
  examine related debt-spike forecast errors. Neither the accounting
  definition nor the notion of persistence is new.
* The two-input median with zero is the established **minmod** operator,
  see [Huynh (1991), §2](https://ntrs.nasa.gov/api/citations/19910011517/downloads/19910011517.pdf).
  For the through-origin LAD weighted-median result, see
  [Koenker (2005), ch. 1](https://assets.cambridge.org/97805216/08275/excerpt/9780521608275_excerpt.pdf).
  The potential contribution is the specific cross-economy forecasting
  application and comparison. No claim of priority.

## Source, chronology and rerun

Source: IMF, *World Economic Outlook*, October 2026, IMF.RES:WEO(9.0.0)
annual SDMX. We use GGXWDG_NGDP for d, GGXCNL_NGDP for b, and NGDP_FY
for G. The [WEO FAQ](https://www.imf.org/en/Publications/WEO/frequently-asked-questions)
explains why the fiscal-year, not necessarily calendar-year, denominator
is appropriate. Archive identifier, URL, byte count, retrieval time and
SHA-256 are in [weo_checksums.json](../../data/weo_checksums.json).
See [IMF terms](https://www.imf.org/en/About/copyright-and-terms).
The research team computed all residuals, predictions and statistics.
Only evaluation summaries and retrieval code are distributed, not WEO
observations or the per-observation forecast ledger.

From this directory after [the data build](../../data/) with NumPy,
pandas and SciPy installed:

```sh
sha256sum -c frozen.sha256
sha256sum -c implementation.sha256
sha256sum -c input.sha256
python screen.py
python stress.py
python falsify.py
python verify.py
```

The implementation digest pins the primary screen and the validator
before independent scoring. The development-only scripts reject
reserved countries and post-2012 inputs; their expected derived-file
fingerprint is committed. The [candidate protocol](PROTOCOL.md) and
[validation overlay](../../econometrics/VALIDATION_LOCK.md) both apply.
Only the independent evaluator is to invoke the separate validation
entry point with the documented hash for the full extract; its ledger
must be local and private. The final training set is refit through target
year 2012, **not** the development-estimated coefficient below. These
are revised estimates. A one-year target horizon measured from the
reference period does not imply fiscal data had been published then.

## Development evidence

1984–2002 training contains 583 complete rows from 90 economies (394
active exposures). The 2003 target is not used for estimation. 2004–12
scoring uses 1,147 rows from 133 economies, including 728 active
exposures. Historical coverage changes sharply: complete cases rise from
583/2,679 possible cells to 1,147/1,269. See [missingness by input](results/coverage.csv);
categories overlap. Each score is equally weighted per economy-year.

Estimated γ=0.873893. Results in percentage points of fiscal-year GDP:

| Comparator | MAE | RMSE | MAE reduction from using B3 |
|:--|--:|--:|--:|
| Zero | 5.4238 | 11.5516 | 8.48% |
| Current adjustment | 6.1406 | 13.6158 | 19.16% |
| Unscaled m | 5.0220 | 11.1165 | 1.15% |
| Three-year mean | 5.8534 | 12.1896 | 15.19% |
| Three-year median | 5.7011 | 12.2029 | 12.93% |
| AR(2), OLS | 5.4983 | 11.6821 | 9.71% |
| AR(2), LAD | 5.3255 | 11.4080 | 6.79% |
| B3 | **4.9641** | **10.9653** | — |

The best alternative was the same transform with γ fixed to one.
Relative to that benchmark, the fitted correction reduced MAE by just
0.0579 pp or 1.153%, narrowly above the **development** threshold.
The advantage over zero was 0.5590 pp in 2004–07 and 0.3857 pp in
2008–12. See [full scores](results/scores.csv), [year diagnostics](results/calendar.csv),
[block contrasts](results/contrasts.csv), and [gate flags](results/decision.csv).
Block contrasts resample complete years, conditional on fitted parameters,
and are not deployment guarantees from just nine years.

## Challenges to interpretation

1. **Leverage.** Equatorial Guinea carries 51.98% of absolute training
   exposure; its 1993 target is the weighted-median pivot. For 1992
   the SDMX data and the separately rounded DataMapper series both
   imply an exceptionally negative overall balance, about −557.5% of
   GDP. The [historical IMF country appendix, table 15](https://www.imf.org/external/pubs/ft/scr/1998/cr9833.pdf)
   uses a different government perimeter and vintage. This is a
   comparability warning, not permission to replace the series. Leaving
   that economy out of training gives γ=0.704703, development MAE 4.9544,
   and advantage of only 0.1194 pp over the also-refit LAD benchmark,
   rather than 0.3614. See [all refits](results/all_refits.csv).
2. **Asymmetry.** In 529 positive-exposure rows B3 improves on zero
   by 1.2558 pp. In 199 negative rows it loses by 0.6885 pp. In the
   other 419 rows forecasts equal zero. See [stress tests](results/stress.csv).
   The GDP-growth band used there is 0.75–1.50 for the nominal GDP
   ratio; target-conditioned splits are descriptive only.
3. **Post-hoc alternatives.** [These comparisons](results/alternatives.csv)
   cannot promote a model. Zeroing the negative forecasts would reduce
   development MAE to 4.8447, but this change was inspired by the same
   observations and is not a new test. We also tried half the exposure,
   a four-element median with zero and three lags, independent slopes
   by sign, continuation on sign agreement, an asymmetric LAD with
   three lags and the positive parts of its two most recent lags, and
   a historical median. An initial diagnostic median on eligible
   fit/evaluation rows (5.8788) omitted other available origin history.
   The reported median uses every available current S from 1983 to the
   origin (5.6883). Neither diagnostic changes the protocol.

A stronger future test needs first-release government accounts,
reconciliation tables that separate valuation from asset acquisition,
documented changes in coverage, and a new validation sample. Separate
positive and negative persistence is a backlog item only; do not reuse
the held-out panel for that claim.

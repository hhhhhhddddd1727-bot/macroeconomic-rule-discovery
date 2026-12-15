# Independent adversarial review | Phase III

**No new forecasting rule qualified.** One fiscal candidate passed development.
It beat a zero forecast in every evaluated year in both transfer tests, yet
lost to both two-lag regression benchmarks. [Read the fiscal review](B3_REVIEW.md)
for exact coefficients, a historical source discrepancy, benchmark dependence
and the validation verdict. [Decision ledger](decision_ledger.csv)

This is separately assigned internal AI review, not external peer review.
It uses the earlier [audit of v0.2.0](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/tree/15878ba074ce7718c680d6d353439c82a247ad5f/verification/v0.2.0)
to target weak comparisons, gains accumulated when hypothesized channels
are absent, sensitivity to isolated episodes and unrecoverable vintages.
The GDP, housing, fiscal and market prediction exercises are not policy
rules. The checks below cannot confer causal or structural interpretation.

## Development decisions and what could mislead

Within each comparison a positive gain is benchmark MAE minus candidate
MAE, calculated on the same rows. Units differ across experiments.

| Design | Adversarial check | Implication |
|:--|:--|:--|
| A1 / A2, tenant rent | A1 MAE 0.6040 and A2 0.5874, versus 0.4882 for the simpler macro forecast. A2 beat the matched regression by 0.0164 log points, but 92.89% of that net gain came on the 57 inactive quarters. | A compelling mechanism does not establish incremental value. [Decomposition](A.json) |
| A3 / A4, overnight spreads | A3 gained only 0.00156 basis points over its matched control and **lost** 0.0142 on the 359 active dates. A4 also lost on its active dates. Persistence MAE was 0.8765 versus 1.0998 and 1.1020. | Reject both. The two secured-vs-unsecured spreads share EFFR as well as some underlying transactions. [Date checks](A34.json) |
| B1, retrenchment | MAE fell 3.16%, but the training slope +1.0288 contradicts the predicted negative sign. A second basis reproduces the very same forecast. | Do not reverse the theory after observing the sign. [Identity](B1_orientation.json) |
| B2, capital composition | With stock growth controlled, adding services minus stock is the same forecast space as adding services. All three nonoverlapping origin phases lost against matched for the original fixed fit. | Composition does not identify a technology shock. [Results](B.json) |
| C01, capital dilution | Independently reconstructed all 789 eligible development rows: maximum outcome difference 6.13 × 10⁻¹⁴ log points. Every three-origin deletion still loses to matched. | Agreement is reproducibility, not usefulness. [Results](C01.json) |
| C02, CPI–deflator wedge | MAE 3.7649 versus 3.7572 without either product and 3.7581 for zero. The constrained coefficient ties two interactions to equal and opposite values. | A gain over the unrestricted estimate does not justify the restriction over omission. [Results](C02.json) |
| T1, investment vs consumption | MAE 12.359 points vs 11.971 matched, 11.626 when only the product is neutralized, 10.048 for the training median. Three scoring years. | No robust inference from row counts or a bootstrapped handful of years. [Results](T1.json) |
| T2, gasoline breadth | Independent calendar scan: 207 initial rows versus 400 required, 23 breaks between eligible development weeks. The two spot gaps were never positive on common support, so their absolute values are exactly their negatives. | **Ineligible**, not a scored primary failure. The [separate crude-cost sensitivity](../theory/gasoline/T2W_results.json) loses to a simpler regional design and cannot rescue T2. [Checks](T2.json) |

### B1: an orientation problem, not a rounding issue

Let p denote recent growth of output per worker, e employment growth;
[x]₊ = max(x,0). The presumed windfall is W = min([p]₊,[−e]₊). The
mirror is W* = min([−p]₊,[e]₊). Then

    W + W* = [p]₊ + [e]₊ − [p+e]₊.

All three right-hand terms are in the matched regression. The full fit
with coefficient β on W can be written with −β on W* and adjusted
nuisance slopes. This is a reparameterization, **not** a rank defect in
the original X plus W design. Forecasts agree to 1.13 × 10⁻¹³ on 1,121
observations. Yet fixing the respective nuisance slopes and zeroing each
signal separately produces MAEs of 2.6019 and 2.4706. Neither intervention
identifies the effect of layoffs. [Formal identities](../formal/Identification.lean)

The 20 economies without all 12 dates account for 76.18% of summed net
gain on only 101 rows. Mean gain was 0.07924 overall, 0.02075 among the
85 complete histories. The five largest gain contributors were Serbia,
Armenia, Ukraine, Romania and Poland (67.52% of net).

**Post-hoc regional challenge.** Those contributors prompted a descriptive
comparison with a list of Central and Eastern European and former Soviet
transition economies. The observed 20 in that list contribute 97.05%
of net gain on 128 rows. The remaining 993 observations have candidate
MAE 2.20905 vs 2.21169. This is not the same group as the incomplete
histories; the two cuts overlap. The grouping was chosen after inspecting
results and is not a new rule or an accepted subsample. [Exact analyst
list and contributions](B1_scope.json). Different post-transition labor
adjustments were already documented by [Rutkowski, World Bank WPS3894
(2006)](https://documents.worldbank.org/curated/en/503261468019793470/pdf/wps3894.pdf).
The [2010 OECD Employment Outlook, Box 1.7](https://www.oecd.org/content/dam/oecd/en/publications/reports/2010/07/oecd-employment-outlook-2010_g1ghce03/empl_outlook-2010-en.pdf)
compares productivity movements across recessions and recoveries. Neither
prior establishes this specific restriction.

## Negative controls and diagnostic scope

**Signal versus re-estimation.** A matched competitor is separately fitted
without the channel. A neutral forecast instead uses the candidate's
other slopes with its channel value set to zero. Thus

    matched loss − full loss
      = (matched loss − neutral loss) + (neutral loss − full loss).

For A2 the first term is 85.31% of the net change, a different comparison
from splitting the original gain by active rows. An exact decomposition
is not a unique economic attribution; B1 demonstrates why.

**Wrong location.** Within each origin, replace a fitted term's contribution
with that of another economy in a seeded random cycle, leaving controls
and outcomes alone. The number of assignments with MAE no higher than
the candidate, out of 999: B1 0, B2 994, C01 997, C02 18, T1 714, B3
development 0. This preserves the origin and unweighted contribution
distribution, not covariate consistency, unequal unit weights or economic
feasibility. These counts are **not p-values**. Even a model beating every
wrong assignment can lose to an ordinary benchmark. The test is a
deliberate mismatch of archived contributions, not new economic data.

**Stale signal.** On 68 common rent origins, delaying the fitted term
four quarters gives A1 MAE 0.6164 vs 0.6199 current, A2 0.6115 vs 0.5985.
The macro control gets 0.5111 on these same rows. Using two earlier common
overnight dates without filling gaps leaves 993 rows: A3 deteriorates
from 1.0993 to 1.2195, A4 from 1.1015 to 1.1033. None of these are new
competitors eligible to advance.

**Clock and revisions.** The [FHFA all-transactions HPI](https://www.fhfa.gov/faqs/hpi)
includes refinancings and may revise past values as new repeat observations
arrive. [BLS rent](https://www.bls.gov/cpi/factsheets/owners-equivalent-rent-and-rent.htm)
uses rotating panels, not a spot asking-rent sample. Lag restrictions
do not reconstruct their release vintages. The rent screen intentionally
stops at quarter-end information even when an extra monthly print might
be known at its assumed clock. WDI, PWT and WEO similarly represent
revised historical accounts. No historical score here is prospective.

For A3/A4 the 1,437 common effective dates include two missing SOFR
interquartile ranges. These dates are ineligible as fitted origins but
remain part of the target clock. Reconstructing the 996 scored dates
reproduced both incremental terms to 3.56 × 10⁻¹⁵. The weekend-only
target proxy differed from the observed target date 86 times, as
expected when public holidays intervene; actual future dates must not
replace the proxy in model features. The [New York Fed](https://www.newyorkfed.org/markets/reference-rates/additional-information-about-reference-rates)
publishes volumes rounded to the nearest billion dollars; conservative
intervals of ±0.5 billion around both reported volumes leave the sign
of the volume deviation unresolved on 86 dates, only 26 with nonzero
rate-gap deviation. Equal counts are coincidental. See the [provider
notice](../monetary/funding/NOTICE.md). No first-print verification
or assumption of unreported market quotes is made.

## Replay and evidentiary boundary

1. Run the main Phase III reproduction instructions first. The full
   diagnostics need generated development ledgers, a pinned PWT workbook,
   WDI and WEO development calendars, C02 archived WDI inputs, EIA
   bounded extracts and NY Fed inputs. Do not substitute a live vintage
   if an input check fails. All published files here are code, aggregate
   diagnostics or review notes; no provider archive is included.
2. From this directory run the following commands, preferably in a fresh
   checkout. The scripts regenerate their own JSON. The last script is
   also a standalone fast integrity check of the distributed results.
   Exact JSON byte checks apply to the original files. BLAS, library
   versions or formatting can change last-place digits on regeneration;
   compare those numerically before concluding estimates differ.

       python -B challenge.py
       python -B channels.py
       python -B scope.py
       python -B overnight.py
       python -B fuel.py
       python -B fiscal.py
       python -B final_review.py
       python -B verify.py

3. The [first note](diagnostic_design.md), [overnight addendum](overnight_design.md)
   and [fiscal addendum](fiscal_design.md) have local UTC records and
   digests. These document workflow, not independent registration. C01
   development was already known before its probe; C02 and T1 controls
   are retrospective applications. Grouping B1 geographically, inspecting
   the fiscal pivot and recombining validation aggregates were post-hoc.
   The reviewer did not inspect raw validation labels. The fiscal review
   used the validator's released aggregate tables and never authorized a
   new holdout or changed a threshold. Re-running code is reproduction,
   not an independent test of future observations.

The versioned protocol and acceptance ledger, not any diagnostic here,
determine research outcomes. Different country panels can share dates
and sources. Do not pool their row counts as independent trials or choose
a favorable split instead of requiring both. Keep a future release ledger
with origin, issue timestamp and timezone, units, eligible fields, raw and
decoded payload hashes, benchmark forecasts, missing-signal fallback,
first-release outcome and revision history. Never overwrite an earlier
forecast with a later vintage.

# B1–B2 | Which productivity gains endure?

**Development only. Neither productivity channel advanced.** The separate
[B3 fiscal study](fiscal/README.md) passed development but failed both
independent final tests. See [execution history](LOG.md).

We asked if the *composition*
of recent growth helps forecast real output per person engaged three years
ahead. One channel reduced the average error but moved opposite to its
theoretical prediction. Treating that sign reversal as the discovery would
have changed the test after observing it.

## Run and inspect

Python 3.11+, NumPy, SciPy, pandas and openpyxl. From this directory:

```sh
sha256sum -c frozen.sha256
python screen.py
python stress.py
python verify.py
```

Both estimators also accept `--source /path/to/PWT110.xlsx` for the
pinned workbook; without it they retrieve the file in memory. The reader
verifies the full archive, then ignores all reserved country codes and all
rows after 2006 before extracting any indicators. This is a code-level
split of an already accessible public file, not a physically sealed sample.
The development scripts expose no final-score option. See
[the analysis lock](PROTOCOL.md), [the superseded draft](preliminary.md)
and [lock time](lock.utc). To preserve a common firewall with C01, the
branch signed off on the revised country split and earlier cutoff before
extracting series or computing scores. The two protocols are not two runs.

**Source.** [Penn World Table 11.0](https://www.rug.nl/ggdc/productivity/pwt/?lang=en)
by Robert C. Feenstra, Robert Inklaar and Marcel P. Timmer, under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/);
[Dataverse NL workbook 554105](https://dataverse.nl/api/access/datafile/554105).
The archived file used here was independently downloaded and byte-matched
on 2026-12-15 UTC. See also Feenstra, Inklaar and Timmer (2015),
[The Next Generation of the Penn World Table](https://doi.org/10.1257/aer.20130954).
The ledger contains our transformations and forecasts, not a new raw
series. The source provides a revised history through 2023. National
prices reference 2021, and service levels are normalized to that year.
Growth rates cancel a fixed scalar, not historical revisions to levels,
coverage, asset weights or imputed inputs. The exercise is **not** a
demonstration of data availability at forecast dates.

We use three-year annualized log growth in GDP per engaged person, not
hourly productivity or total factor productivity. With Y real GDP, E
persons engaged and P=Y/E, the exact growth identity is p=gY−gE. At
origin t, growth draws on observations at t and t−3. The dependent
variable uses t+3 and t. The shared endpoint can induce mean reversion
from measurement noise even without economic adjustment. Nine-year
growth uses t−9. Neither look-ahead smoothing nor analyst interpolation
is added.

## What the two hypotheses predict

* **B1.** If p is positive and e=gE negative, the portion of p lost
  by freezing E, capped at the gain itself, is W=min(max(p,0),max(−e,0)).
  Temporary selection or effort could dissipate as staff return. This
  predicts a *negative* coefficient given the common regressors. Relevant
  precedents include [Gordon and Sayed (2022)](https://doi.org/10.3386/w30267)
  on changing cyclical productivity and
  [Cyclical Worker Flows (2021)](https://doi.org/10.3386/w28802)
  on competing composition effects. Aggregate E cannot separate
  composition, hours, selectivity, migration or effort.
* **B2.** A rise in capital services relative to the capital stock,
  K=gS−gN, might precede later productivity gains if new inputs take
  time to deploy. The predicted sign is *positive*. The
  [OECD capital manual](https://doi.org/10.1787/9789264068476-en)
  explains why service flows and stock growth need not coincide.
  With gN already in the model, adding K merely adds the information in
  gS: b·gN+c·K=(b−c)·gN+c·gS. No novel decomposition or causal
  identification follows.

Common controls are an intercept, p, e, gN, nine-year productivity growth,
and separate positive parts of p, e and p+e (output). Compare against
zero growth, recent growth, nine-year growth, the training mean, matched
OLS and a second-order expansion. The full coefficients are in
[regressions.csv](results/regressions.csv).

### Identification check

The red team highlighted an exact observational equivalence. Write
M=min(max(−p,0),max(e,0)). Then W+M=[p]₊+[e]₊−[p+e]₊ by considering the
two opposite-sign quadrants (and both sides vanish in equal-sign
quadrants). Because all three positive parts are regressors, replacing W
by M, negating its coefficient and adding the corresponding shifts to the
three hinge coefficients gives precisely the same in-sample fit and
out-of-sample prediction. B1 tests a nonlinear *asymmetry*; a staffing
mechanism is not uniquely identified. Removing only the fitted W term
without refitting is therefore a parameterization-specific diagnostic.

## Results and rejection

The fit covers 1,351 rows in 72 economies, 1970–91 targets; the development
test covers 1,121 rows in 105 economies, 1995–2006 targets. Both models
share complete cases. Of the 1,704 possible development cells, 583 fail
at least one requirement; 530 lack a valid capital-service growth rate.
Missing categories overlap ([coverage.csv](results/coverage.csv)).
All losses are in annualized log percentage points. Lower is better.

|Model|MAE|RMSE|MAE gain vs matched|
|:--|--:|--:|--:|
|Zero growth|3.0330|4.1904|−0.5261|
|Recent continuation|2.6767|4.3947|−0.1698|
|Nine-year trend|2.7563|4.4516|−0.2494|
|Training mean|2.5294|3.7284|−0.0225|
|Matched OLS|2.5069|3.9658|0|
|Quadratic expansion|2.5348|4.0246|−0.0278|
|B1|2.4277|3.8145|+0.0792|
|B2|2.5232|3.9833|−0.0163|

* B1 improves on the best MAE comparator by 3.16%, but the fitted
  coefficient is **+1.029**, not negative (descriptive HAC SE 0.667,
  approximate 95% interval −0.358 to 2.416). The fitted sign is not
  convincing evidence of an opposite effect. RMSE also exceeds the
  training-mean forecast, even though the locked RMSE comparator is
  matched OLS. Against matched OLS the MAE advantage is 0.0195 in
  1995–2000 versus 0.1296 in 2001–06. **Reject** under the sign gate.
* B2 has coefficient **−0.091** (SE 0.246, interval −0.603 to 0.421),
  higher MAE and RMSE than matched OLS and losses in both subperiods.
  **Reject** on all six gates. Neither rejection tests the existence
  of the underlying economic phenomena.

Coefficient uncertainty aggregates score vectors by target year and
applies an unadjusted Bartlett HAC sandwich with three lags and
t(21) reference. The interval is an approximation from just 22
estimation years. Calendar-block bootstraps of matched minus candidate
absolute loss synchronize countries and preserve overlapping windows
within blocks. For B1 the central 95% percentile ranges are [0.0184,
0.1441] and [0.0228,0.1380] for three- and five-year blocks respectively.
These are conditional on one fitted vector; the 12 development years
have only four disjoint three-year windows. They do not correct for
search across the broader project, training uncertainty, structural
change, country entry or pre-sample revisions. They are descriptive,
not confirmation.

## Falsification checks performed after the rejection

* Of 1,351 training rows, just 95 across 23 economies have W>0. After
  projecting W on the matched controls, Suriname and Cyprus account
  for 51.53% of the squared residual exposure. Omitting any one training
  economy still leaves a positive B1 coefficient, range 0.611–1.516.
  Dropping one evaluation economy without refitting leaves a gain of
  0.0578–0.0832. Only 57 of 105 economies individually improve.
* Refit and score on each third target year separately (calendar
  year modulo 3). One phase reverses the B1 advantage: gains −0.0423,
  +0.0922 and +0.1549. This changes both fit rows and evaluation rows;
  it is not a pure standard-error correction.
* Huber fits with cutoff 1.345 times a median-based residual scale put
  **the robust matched benchmark alone at 2.3403**, below B1 OLS.
  With the same robust loss for both, B1 gains only 0.0396 and still
  has a positive coefficient. The matched-model choice matters.
* B2 changes sign under the removal of individual training countries
  and under a diagnostic Cook's distance restriction (less than 4/n).
  These are stress tests, not proposed exclusions.

See [paired scores](results/scores.csv), [gates](results/gates.csv),
[diagnostics](results/diagnostics.csv), [sensitivity](results/stress.csv)
and [training influence](results/training_influence.csv). The influence
file reports squared partial leverage, coefficient contributions
from the residualized exposure, maximum Cook's distance, and fixed
development losses after each training omission. The compressed lesson
is that **forecast improvement and the stated interpretation can
disagree**. A future study should use administrative transitions or
hours, predefine institutional-break cohorts and obtain a new source of
identification. Do not reverse the expected sign and reuse the reserve.

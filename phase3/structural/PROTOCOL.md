# B | Can growth composition distinguish durable productivity gains?

Internal analysis lock, 2026-12-15 UTC. This is an archived, revised-data
exercise, not a public preregistration and not a real-time forecast. The
full raw file existed before this protocol; this branch inspected the
workbook metadata and headings, not branch outcomes, before this lock.
No claim of a never-before-seen archive across the whole project.

### Pre-score harmonization amendment

An adjacent investigation (C01) uses this raw archive. Before any numeric
branch read, align the country hash and maximum development year with C01,
move the final evaluation back three years, and divide the revised score
windows into predeclared eras. See preliminary.md (abandoned, never scored).
The changes protect the common reserve and do not respond to results.
The rules below supersede the initial draft; thresholds remain unchanged.

## Data and deterministic split

Penn World Table 11.0, Dataverse NL file 554105, Data sheet, one row per
countrycode x year, SHA256
7b337e94f39dfe304bc459e433f8ce0624496c812707ae0c924888f5142b3ab3.
Reserve a country when the unsigned big-endian integer of the entire
SHA256(ASCII(countrycode)) digest modulo 5
equals 0. For development retain only other countries and years <= 2006.
No selection on subsequent coverage. No interpolation by analyst, no
outlier removal, no nonpositive levels. Keep unique consecutive calendar
positions required below (not adjacent available records). World aggregates
are not added. All comparisons use identical available rows within a panel.
One observation per economy-origin with equal weight.

Let t=origin (latest reference year, not publication date). Y=rgdpna, real
GDP; E=emp, persons engaged; P=Y/E; N=rnna, capital stock; S=rkna, capital
services. For any X, gX=(100/3) ln(X_t/X_{t-3}). Use
p=gP, e=gE, n=gN, s=gS, a=(100/9) ln(P_t/P_{t-9}), y=p+e. Annualized
log percentage points throughout. Require valid Y,E at t-9,t-3,t,t+3
and N,S at t-3,t, **on both** B1 and B2. The target z=(100/3)
ln(P_{t+3}/P_t) is the next three-year growth rate, not its change.
Terms with zero raw inputs inside a logarithm are missing.

* Development estimation: target years 1970–1991 inclusive. Freeze the
  pooled cross-country OLS coefficients. Assess on targets 1995–2006
  (origins 1992–2003). Do not use 1992–94 outcomes for training.
* Final estimation only for passing variants: targets 1970–2006 on
  nonreserved economies, then fixed coefficients. Assess 2010–2023
  target years (origins 2007–2020) separately in nonreserved (time) and
  reserved (time + geography) economies. 2007–2009 targets excluded.
  Reserved countries never fit coefficients; local feature history allowed.
  Only the independent validator may open these samples after screening.
* Estimation requires >=500 observations and full column rank. Each
  development or time test requires >=300 rows, >=30 economies; time +
  geography >=100 rows, >=10 economies. Require all stated test years
  represented. Failure means insufficient evidence, not substitution.

## Mechanisms and competitors

Each candidate is OLS with intercept, identical common design
X=(1,p,e,n,a,[p]+,[e]+,[p+e]+), [x]+=max(x,0), plus one channel.
Growth history controls for country-specific trends; n and e span
capital deepening. The output hinge addresses a generic recession kink.
No contemporaneous target inputs or year fixed effects.

* B1 W=min([p]+,[-e]+). Among productivity gains, the part erased if
  headcount had not contracted, bounded by that gain. Temporary selection,
  effort or denominator effects could reverse as staffing normalizes:
  beta_W < 0 conditional on X. An accounting exposure, not causal evidence.
* B2 K=s-n. More services growth for given stock growth can signal a
  shift toward productive assets whose returns diffuse slowly: beta_K > 0.
  With n controlled, this is exactly the incremental services test, not
  the discovery of an accounting identity or a pure technology effect.
* Compare to zero growth, continuation p, local trend a, pooled training
  mean of z, matched OLS X, and OLS X augmented by (p^2,e^2,p*e,n^2).
  No refits on evaluation rows. Also report own forecast with just the
  fitted channel term set to zero (ablation, not a separately fit model).
  Save a common ledger for nonreserved development including annual target
  year, origin, unit, actual, naive (p), matched and candidate.

## Decision rules

Primary score MAE, secondary RMSE. Report estimated effect, dispersion,
point and sensitivity contrasts; pooled score weights rows equally.
Development screen requires simultaneously the predicted training sign,
MAE at least 1% and 0.02 log pp lower than **each** of six comparators,
RMSE no higher than matched, and strictly positive matched MAE gains in
both 1995–2000 and 2001–2006. No preference between passing variants:
advance each. Failed channels stay rejected; do not open final data on
their behalf. Descriptive inference is not a substitute for these gates.

A final pass would require predicted sign, MAE gains >=2% and >=0.05 log
pp against all six in each test, RMSE <= matched, and positive matched
gains in 2010–2019 and 2020–2023 in each. Require a positive one-sided
97.5% lower limit (Bonferroni over two channels) for matched absolute
error advantage in both tests, and at block lengths 3 and 5. Use circular
moving blocks of whole target years (all countries together), sample
uniform starts with replacement, concatenate to required length then
truncate, recompute ratio of total gains to total rows; percentile
lower bound, 9,999 replicates, NumPy default_rng(314159 + block length)
reset per contrast. Few independent periods limit inference even if
gates pass. Require leave-one-country-out *evaluation* gain positive for
every omitted economy, not an observation-level significance shortcut.
Passing would support a narrow retrospective predictor only; no claim
of causation, new law or contemporaneous implementability.

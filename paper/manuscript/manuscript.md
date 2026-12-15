---
title: "Simple Macroeconomic Forecasting Rules: A Benchmark Study"
subtitle: "Evidence from real-time unemployment and international forecast tests"
author:
  - "Macroeconomic Rule Discovery research project"
  - "Project creator and lead: Alex Chen"
date: "December 15, 2026 | Version 0.2.0"
abstract: |
  We test four economically motivated ways to improve simple macroeconomic forecasts: an interaction between unemployment-insurance intake and lagged claims load, an age proxy for the housing construction backlog, an interaction between current-account deficits and reserve coverage, and an interaction between credit imbalances and debt-service burdens. We compare each candidate against close nested or matched alternatives and simple baselines, with chronologically separated forecasting, an ALFRED real-time replay, and holdouts by geography. Small improvements relative to some matched alternatives do not survive stronger comparisons, and none of the candidates meets the study's acceptance standard. In a labor-market follow-up, an unemployment duration-share specification beats three fitted benchmarks on 67 release-date forecasts but underperforms no change. The apparent 2021-onward gain is concentrated in the 2021 rebound. The result is a reproducible negative finding, not a new macroeconomic law.
geometry: margin=0.92in
fontsize: 10pt
colorlinks: true
linkcolor: MidnightBlue
urlcolor: MidnightBlue
numbersections: true
---

# Introduction

Simple macroeconomic rules are useful when their inputs have a clear economic interpretation, are available in time, and improve decisions relative to simpler alternatives. Taylor (1993) proposed a policy rule with round coefficients informed by prior model research, and compared its path with Federal Reserve policy in 1987–1992. Our work borrows the transparent structure, not the policy objective or apparent success. We forecast future outcomes. We do not optimize policy or identify causal effects.

The project followed a sequential, documented search. The U.S. revised-data exercises screened labor-market and residential-construction mechanisms. After seeing those national screens, a vintage replay and a geographical stress test were frozen before their own results. Parallel international exercises used current-account and reserve data, and paired IMF growth estimates with BIS credit and debt-service indicators. A pre-result, independent payroll-outcome trial tested transfer of the labor relationship to an employer-survey measure. No internal specification freeze was a public preregistration.

# Literature and economic framework

## Claims as a stock-flow system

Let an insured claims stock \(C\) have expected weekly entries \(aI\), where \(I\) is filings per week and \(a\) is the fraction that becomes a new continuing claim. At a constant weekly exit hazard \(q>0\),

\[
E_t C_{t+j+1}=(1-q) E_t C_{t+j}+aI,\qquad C^*=\frac{aI}{q}.
\]

Subtracting \(C^*\) and iterating proves

\[
E_t(C_{t+h}-C_t)=[1-(1-q)^h](C^*-C_t).
\]

An extra filing per week contributes \(a\sum_{j=0}^{h-1}(1-q)^j\) to expected stock at horizon \(h\); for \(h>1\), this effect is greater at a lower exit hazard. This is a conditional claims-stock result. An exit can be benefit exhaustion or stopped claiming, not necessarily reemployment. The level or change in continued claims relative to initial claims is not \(q\), nor is the claims stock the unemployment rate.

Corson and Nicholson (1988) already use a ratio of continued to initial claims. Gavin and Kliesen (2002) forecast labor market releases using either claims series; Barnichon and Nekarda (2013) forecast unemployment from labor flows; Macaluso (2026) decomposes continued claims into arrival and exit dynamics. Garimella, Jordà and Singh (2025) use claims and payrolls in state unemployment backcasts. We assess a narrower idea: whether a particular lagged, nonlinear term helps at a specified forecast horizon, not whether claims lead unemployment for the first time.

## Housing cohorts

At quarter-end let \(U\) be all homes under construction, \(O\) older homes still unfinished, and \(Y\) this quarter's starts still under construction. If \(S\) is all starts this quarter, \(0\leq Y\leq S\) and \(U=O+Y\). Thus

\[
[U-S]_+\leq O\leq U,\qquad [z]_+=\max(z,0).
\]

The lower bound is sharp in the bookkeeping model; independently estimated and seasonally adjusted survey figures do not guarantee the bound observation by observation. In a frictionless stock identity, (U-S) reduces to lagged stock less current completions, so it is not a newly measured cohort. Lee (1992) modeled starts, completions and construction inventories; Saunders and Tulip (2019) modeled completions using an error-correction relation with commencements. Our narrower comparison replaces the backlog proxy in the same adaptive conversion formula.

## Reserve coverage and external adjustment

A current-account deficit requires financing. A lower buffer may constrain the pace at which an economy can finance that deficit through reserves, making adjustment more likely. That is a conditional forecast hypothesis: credit access, official support, exchange-rate regimes, commodity prices and composition of reserves all matter. The current account and reserve cover are jointly determined. Three months of import cover is a conventional screening value, not a demonstrated discontinuity or universal target. Milesi-Ferretti and Razin (1998) already connect external reversals, deficits and reserve adequacy. The comparison tests predictive interaction, not the causal impact of reserve policy.

# Data, timing, and evaluation

FRED supplied U.S. claims (ICSA, CCSA), unemployment (UNRATE), and single-family housing series (HOUST1F, COMPU1USA, UNDCON1USA). The ALFRED replay uses historical observation-by-vintage intervals for both claims and unemployment. The geographic tests link state-program claims from DOL ETA 539 to BLS LAUS. Initial claims are assigned to the report week; continuing claims are assigned to the reflected week, seven days earlier in the observed file. State claims are not seasonally adjusted. Latest-revised LAUS unemployment is seasonally adjusted. World Development Indicators supplies annual current-account and reserves data for the international test.

The large panel does not create independent business cycles. Reported geographic uncertainty resamples calendar blocks synchronously across locations. State LAUS models use claims and jointly benchmark state estimates; revised values also use two-sided seasonal and model-based smoothing. Census-division models use CPS without including claims regressors, but still share national benchmarking, revisions and shocks. Those two exercises are geographic sensitivities, not real-time replications.

| Exercise | Main fit or test sample | Out-of-sample records | Unit |
|:--|:--|--:|:--|
| National claims, revised | 2000–2024 monthly origins; expanding | 300 | Unemployment percentage points |
| National claims, ALFRED | March 2010–December 2024; expanding | 175 | Unemployment percentage points |
| State claims and LAUS | Fit up to mid-2014 in 40 states; 2015–2024 in 10 withheld states | 1,200 | Unemployment percentage points |
| Census divisions | Fit up to mid-2014 in 6 divisions; 2015–2024 in 3 withheld divisions | 360 | Unemployment percentage points |
| Housing | 2000Q1–2025Q3 quarterly origins; expanding | 103 | Thousands of homes |
| External adjustment | Fit 1976–2004; target years 2005–2024 | 3,100 | Current account, percentage points of GDP |
| Payroll outcome replay | Mar 2010–Dec 2024; historical fit locked | 175 | 100 log-points of payroll decline |
| Credit-service and growth | Fit through 2010; 2011–2024 outcome years | 448 | Real GDP growth percentage points |

Six-month outcomes overlap. The unemployment loss comparisons use paired 12-month moving blocks for headline intervals, with alternative block lengths on revised national data. The missing vintage observations cause a few blocks to bridge calendar gaps. Housing uses 8-quarter blocks, with 4- and 12-quarter alternatives. The WDI and IMF/BIS studies use country and three-year block resampling as separate sensitivity checks, not a joint correction for all dependence. Mean absolute error (MAE) is primary; root mean square error (RMSE) penalizes occasional large mistakes. We do not apply a common hypothesis test across the heterogeneous studies. Individual intervals are exploratory and not adjusted for searching multiple hypotheses; they do not justify a discovery claim.

In the ALFRED replay, forecasts use the 15th of the following month. The target cutoff is the equivalent 15th six months later. Historical training data at the initial fit are from an April 2010 snapshot, not reconstructed past forecasts. Later origins contribute their archived features only once their targets become available. March 2013 is omitted because its September target was late; September 2013 lacks its current unemployment rate at cutoff. December 2017 is an ALFRED claims archive gap, not a claim that the contemporaneous DOL release was late. The intended horizons are reference-period changes, not full lead times from release.

# Candidate equations

## Claims-pressure interaction

Let \(m_t=u_t-u_{t-3}\) in percentage points. Let \(x_t\) be the log change in initial claims over the latest four-week mean relative to a preceding 13-week mean. Let \(p_t\) be the log change in the continuing-to-initial ratio for the preceding four weeks relative to the 13 weeks before those. The two newest four-week windows are separate; the longer reference windows overlap and share inputs. Clip \(x,p\) at \(\pm\log 2\). The candidate is

\[
\widehat{u_{t+6}-u_t}=\alpha+\rho m_t+\beta x_t+\gamma p_t+\delta x_tp_t.
\]

The closest baseline drops the interaction alone. An additive model using same-window log claims and the log continuing-to-initial ratio is merely a reparameterization, not a new indicator. The state and division tests use 52-week comparisons of the corresponding latest and earlier four-week means because raw state claims are not seasonally adjusted. Those coefficients and transformations are not interchangeable with the national fit.

## Mature pipeline

For quarterly starts \(S_t\), completions \(C_t\) and end-quarter stock \(U_t\), set \(M_t=[U_t-S_t]_+\), and

\[
T_t^{B}=B_t\frac{\sum_{j=0}^{3} C_{t-j}}{\sum_{j=1}^{4} B_{t-j}},
\qquad \widehat{C_{t+1}-C_t}=\alpha+\beta(T_t^B-C_t)+\gamma(S_t-C_t),
\]

where \(B=M\) for the candidate and \(B=U\) for the matched baseline. The estimated ratio is an adaptive throughput rate, not a completion probability. Starts and completions are sums of monthly annualized rates divided by 12. Use \(T=C\) if the denominator is zero.

## Reserve-cover squeeze

Let \(A_t\) be year-\(t\) current-account balance as a percentage of GDP, \(D_t=[-A_t]_+\), \(R_t=[1-\mathrm{cover}_t/3]_+\), and \(G_t=\mathrm{median}(A_{t-5},\dots,A_{t-1})-A_t\). Test

\[
\widehat{A_{t+1}-A_t}=\alpha+\beta G_t+\gamma D_t+\eta R_t+\delta D_tR_t.
\]

Use pooled Huber loss with transition at 3 percentage points, freeze coefficients after the training period, and require a practical improvement of at least 1% versus each comparator as well as credible and geographically consistent incremental performance.

## Credit-service crowding

Let \(B_t\) be the positive part of the BIS Q4 credit-to-GDP gap and \(V_t\) the positive part of Q4 private nonfinancial debt-service burden above its prior five-year Q4 median. Let \(L_t\) be median real GDP growth in the five preceding years. The fourth candidate estimates:

\[
\widehat{g}_{t+1}=a+bL_t+cg_t+dB_t+eV_t+fB_tV_t.
\]

Use pooled Huber loss, with \(f<0\) hypothesized. The matched additive baseline omits the product. The BIS already studies credit gaps and debt-service burdens jointly as early warnings for financial stress (Drehmann and Juselius, 2014); here the target is annual real growth and the interaction is the formal addition. Q4 values are not known on December 31, DSRs are modeled rather than directly observed, and the early observations are constructed historical values. Use the results as an ex-post forecast exercise, not a full real-time policy test.

# Results

| Unemployment study | No change | Matched additive | Interaction | 95% interval for gain vs additive |
|:--|--:|--:|--:|:--|
| U.S., revised series | 0.628 | 0.568 | 0.561 | [−0.038, +0.053] |
| U.S., real-time replay | 0.750 | 0.778 | 0.760 | [−0.069, +0.104] |
| Geographic holdout, states | 0.988 | 1.022 | 1.022 | [−0.00015, +0.00040] |
| Geographic holdout, divisions | 0.900 | 1.033 | 1.049 | [−0.037, +0.0005] |

All values except intervals are MAEs in unemployment percentage points; lower is better. Gain equals matched additive minus interaction loss. For geographic intervals the resampled quantity averages differences by month before inference. The national revised result gave a 1.37% gain over the matched baseline, but the interaction was slightly worse before the pandemic, and persistence beat it on full-period RMSE. In the 175-origin real-time replay, the interaction was better than matched additive by 0.018 pp but worse than no change by 0.009 pp. It also lost to no change during 2022–2024. On the exact same 175 historical origins, the revised-data interaction, additive, and no-change MAEs were 0.724, 0.736, and 0.738. This isolates matching coverage, not a causal estimate of a revision effect. The initial pre-2000 fitted interaction was positive nationally (11.059 on the dimensionless product), while the division training estimate was negative (−0.707), under its different seasonal transformation. The sign is not robust enough for a general mechanism claim.

![Out-of-sample MAE for the national and geographic unemployment exercises.](results/figures/labor_holdout_mae.png){width=95%}

The housing rule achieved MAE of 8.52 thousand homes versus 8.39 for the matched total-stock model, 8.47 for an AR/starts comparator, and 10.64 for persistence. The 8-quarter interval for its gain over total stock was [−0.41, +0.17] thousand homes. The fixed-coefficient sensitivity did not change the unfavorable comparison. This does not show that housing age is irrelevant; it shows this lower-bound proxy and conversion rule did not achieve incremental value.

The external-adjustment test fitted on 2,037 pre-2005 economy-years across 113 economies; the tenability test used 3,100 economy-year observations in 172 economies and reserved an independently designated group of 44 economy codes from fitting. The candidate's MAE was 3.5577 pp against 3.5649 for matched additive, 3.5690 for dynamic additive, and 3.6663 for no change. The 0.20% matched-benchmark improvement did not reach the 1% gate; the dynamic benchmark also had lower RMSE. The candidate lost to dynamic and no-change benchmarks in the separately held-out economy group. The fitted product coefficient was 0.0493, small on the outcome's scale. Missing complete histories affected the sample and generalization. A narrow positive average in two separate block resamplings does not repair the economic or geographic failure.

The IMF/BIS candidate fitted on 151 economy-years in 26 economies and tested on 448 economy-years across 32 economies. Its MAE was 2.250 pp against 2.152 for the matched additive model, 2.163 for signed dynamics, and 2.004 for the trailing-country-median baseline. It also lost in the 84 rows from six reserved economies. The fitted product coefficient was **+0.0266**, opposite the pre-specified negative sign; paired country and calendar blocks favored the matched additive model. The conclusion is a failed growth forecast, not a rejection of the BIS indicators' separate utility for banking-crisis warning.

| Conditional OLS coefficient | Estimate | HAC SE | 95% interval | Approx. p |
|:--|--:|--:|:--|--:|
| Housing mature gap | 0.0598 | 0.0464 | [−0.0311, 0.1507] | 0.197 |
| Labor signed interaction | 11.059 | 11.980 | [−12.422, 34.540] | 0.356 |

These Bartlett Newey-West intervals use 4 quarterly or 12 monthly lags and asymptotic normal inference. They describe the pre-test fit, not causal effects. ADF and KPSS checks were consistent with stationary transformed features over the initial samples, not proof of stationary levels or stable out-of-sample relationships. Maximum candidate VIFs were 1.02 (housing) and 1.73 (labor), but low VIF masked sparse support: May 1980 alone supplied 26% of the residualized labor interaction's training variation. Pre-specified training diagnostics also flagged nonlinear misspecification in housing and coefficient/RESET instability in labor after Holm adjustment (see the diagnostics appendix). Cointegration was not used: these forecast equations use rate changes and locally centered gaps, not a claim about stable long-run relations among integrated levels.

# Independent outcome test and robustness

For nonfarm payroll loss at a six-month horizon, the separate frozen ALFRED replay estimated on an April 2010 historical snapshot and used 175 subsequent forecast origins. Interaction MAE was 1.1982 (100 log-points) vs 1.2054 for its matched additive comparator and 0.8462 for mean/drift. The paired 12-month gain interval was approximately [−0.089, +0.117]. Claims could still rank weaker payroll episodes, but it failed to improve the stronger level-loss baseline. That test transfers the framework to a different survey measure, not to independent business cycles.

![Cumulative ALFRED absolute-error gains. Shaded origins overlap the COVID-19 period. Positive values favor the interaction.](results/figures/vintage_cumulative_error.png){width=95%}

The national interaction's advantage flips sign across six nonoverlapping semiannual offsets (three positive and three negative). Post-hoc real-time loss decomposition found April 2020 alone improved matched additive absolute loss by about 5.88 pp, while July 2020 alone deteriorated by about 6.40 pp, against cumulative net gain of 3.21 pp. We use this to describe fragility, not to exclude those months from the primary score.

# Labor-market follow-up: duration and participation {#sec:duration}

The national claims interaction improved slightly on its matched additive model but did not beat no change in the real-time replay. We therefore examined whether the composition of unemployment and observed labor-force transitions provided a more useful measure of persistence. Forecasting with stocks and flows is established (Barnichon and Nekarda, 2013); temporary layoffs and loss of recall are also established mechanisms (Gertler, Huckfeldt, and Trigari, 2026). Valletta (2013) used three-month synthetic-cohort duration comparisons. Our contribution here is a controlled forecasting comparison, not a new behavioral law.

## Development experiments

Let \(U_t\) and \(F_t\) denote unemployed persons and the civilian labor force. Define
\[
 u_t=100 U_t/F_t,\qquad y_t=u_{t+6}-u_t,\qquad
 m_t=u_t-u_{t-3},\qquad g_t=u_t-\frac{1}{36}\sum_{j=0}^{35}u_{t-j}.
\]
The outcome is measured in percentage points. All series are monthly. The internal screens used 151 U.S. training origins (December 1996 to June 2009) and 114 development origins (January 2010 to June 2019), with outcomes ending in December 2019. They use revised data and are not real-time evaluations.

**A. Temporary-layoff composition.** We added the three-month change in temporarily laid-off unemployed persons as a percentage of the labor force to the \(m_t,g_t\) regression. The coefficient was +1.444 (HAC standard error 1.124, \(p=0.199\)), opposite to the predicted negative sign. MAE was 0.3448 against 0.3235 for the matched aggregate model. Candidate-minus-benchmark MAE was +0.0213 pp (95% block interval \([+0.0049,+0.0385]\)).

**B. Duration carryover.** Let \(D_t\) and \(L_t\) be the counts unemployed for at least 15 and at least 27 weeks. We added \(G_t=\log(L_t/D_{t-3})-\log(D_t/U_{t-3})\) conditional on \(m_t\) and \(\log(D_t/U_{t-3})\). The coefficient was -0.158 (HAC standard error 1.196, \(p=0.895\)); the predicted sign was positive. MAE was 0.2837 against 0.2849 for the model without \(G_t\), only a 0.41% improvement. The difference was -0.00116 pp (95% block interval \([-0.00325,+0.00085]\)). These are ratios of unlinked counts, not measured individual survival probabilities.

**C. Participation flows.** A constant gross-flow forecast that tracked employment, unemployment, and nonparticipation reduced MAE to 0.2927 pp from 1.1451 for a restricted two-state comparator. The paired difference was -0.8524 pp (95% block interval \([-0.9554,-0.7537]\)). That comparator was strongly biased and is not a replication of Barnichon and Nekarda's two-state model. The three-state forecast lost to direct AR(6), whose MAE was 0.2819 pp (paired difference interval \([-0.0250,+0.0498]\)). These results did not justify promoting A, B, or C to a new holdout.

## Vintage evaluation of the current-share benchmark

**D. Current duration shares.** A contemporaneous-share comparator from the development exercise was chosen for a separate evaluation because its development MAE was 0.2743 pp versus 0.2819 for AR(6). This selection followed the development scores. Before running the later D comparison, the protocol fixed the regression, training snapshot, cutoff, benchmarks and pass criteria. With shares expressed as fractions, the fixed forecast is

\[
 \widehat{y}_{t}=-0.02529+0.93301m_t
       +2.54617\left(\frac{D_t}{U_t}\right)
       -4.10527\left(\frac{L_t}{U_t}\right).
\]

The 27+-week group is nested within the 15+-week group. Equivalently, the last two terms weight the 15--26 and 27+ groups by +2.54617 and -1.55910 relative to the shorter-duration group. These are conditional regression weights, not causal or structural parameters. Independently seasonally adjusted CPS series need not sum to their published totals. We use reported counts rather than constructing unpublished cells.

We fit all models on 271 origins using the ALFRED snapshot available January 15, 2020, through the last training endpoint in December 2019. Evaluation was planned for 77 origins from January 2020 through May 2026. Predictors were reconstructed as of the fifteenth of the following month; the target used the first archived date when both endpoint counts were available, minus the forecast-date rate for the base month. Sixty-seven common origins were scorable, ending in August 2025. An unavailable October 2025 target removed the April 2025 origin; release delays and a common 36-month history requirement removed nine later origins. The last scored endpoint was February 2026. No missing value was imputed, and coefficients were not refit during evaluation.

| Benchmark                           | Full MAE | Full RMSE | 2020 MAE | 2021 onward MAE |
|:------------------------------------|---------:|----------:|---------:|----------------:|
| No change | 0.981 | 1.936 | 3.688 | 0.391 |
| Historical drift | 0.985 | 1.930 | 3.671 | 0.399 |
| Three-month momentum | 1.362 | 3.748 | 6.096 | 0.329 |
| Momentum and 36-month gap | 1.346 | 3.704 | 5.979 | 0.335 |
| Direct AR(6) | 1.401 | 3.461 | 6.268 | 0.339 |
| **D: current shares and momentum** | **1.203** | **3.431** | **5.406** | **0.286** |

: Release-date unemployment forecast errors in percentage points. The full sample has 67 origins; 12 are in 2020 and 55 are in 2021 onward.

| Comparator | D minus comparator MAE | 95% paired interval | Relative MAE gain |
|:--|--:|--:|--:|
| No change | +0.2216 | [−0.2557, +0.9020] | −22.58% |
| Historical drift | +0.2181 | [−0.2482, +0.8993] | −22.14% |
| Momentum | −0.1590 | [−0.3771, −0.0149] | +11.67% |
| Momentum and gap | −0.1430 | [−0.3230, −0.0190] | +10.62% |
| Direct AR(6) | −0.1978 | [−0.4989, −0.0128] | +14.12% |

: Paired forecast comparisons on the 67 common origins. Negative absolute differences and positive relative gains favor D. Historical drift is descriptive, not an acceptance gate.

We report mean absolute error (MAE), root mean squared error (RMSE), and signed error; the repository includes all values and test code. For a paired comparison we resampled the candidate-minus-benchmark absolute-loss differences using 5,000 circular bootstrap draws of 12 consecutive observed origins. The intervals approximate dependence from overlapping horizons; they are not simultaneous intervals across models or evidence of independent business cycles. D was required to improve MAE by at least 5% and 0.02 pp, have a paired upper bound below zero, have no worse full-window RMSE, and have no worse 2021-onward MAE against each of four controls: no change, momentum, momentum plus gap, and AR(6). D passed against the three fitted controls but not against no change, and therefore failed overall.

The 26.8% lower MAE than no change on the 55 post-2020 origins is descriptive: the paired interval includes zero. A secondary split locates the advantage in the rebound. For 2021 origins, duration shares achieved 0.535 pp MAE versus 1.175 for no change; in the 43 origins during 2022 to August 2025, no change won, 0.172 versus 0.217 pp. We do not use that secondary split to alter the original acceptance decision. The archive comparison includes historical events that were already publicly known. No genuine prospective validation or exact Canadian transfer has been performed.

## Regression uncertainty and independent replication

For the development fits we use Bartlett Newey--West covariance with six lags and normal-reference 95% intervals. A and B use signed economic hypotheses as development screens; neither attained the required sign. For the frozen D training fit, the following table provides a post-fit diagnostic from the same training sample. The coefficients were not used as an extra test for acceptance. An independent implementation and a separate numerical audit reproduced the vintage equation, 402 model forecasts, 54 reported period metrics, paired intervals and the acceptance decisions. This verification checks the implementation, not whether the models will generalize. The phase-two study was AI assisted and has not undergone human peer review.


| Regressor | Estimate | HAC SE | 95% interval | Approx. p |
|:--|--:|--:|--:|--:|
| Intercept | -0.0253 | 0.2852 | [-0.5843, 0.5337] | 0.929 |
| Three-month momentum | 0.9330 | 0.2562 | [0.4308, 1.4352] | <0.001 |
| 15+ weeks share | 2.5462 | 2.0202 | [-1.4134, 6.5057] | 0.208 |
| 27+ weeks share | -4.1053 | 2.1424 | [-8.3043, 0.0938] | 0.055 |

: Coefficient diagnostics on the fixed 271-observation D training set.

# Review, implications, and limitations

Independent AI review rechecked the literature boundary, locked design files, data date alignment, and exact benchmark comparison. Findings include the December 2017 archive gap, possible coupling in state LAUS, overlap between feature windows, and the matched-origin sensitivity. It was an internal, independently tasked AI review, not external human peer review. Detailed logs and any remaining dissent should travel with the paper.

The tests favor a conservative implication: separate a meaningful mechanism from an improvement that can be measured. A positive stock-flow derivative does not establish a positive predictive term for broad unemployment, and a small average gain relative to an ablation is not sufficient when simple persistence is competitive. The proposed rules are not policy recommendations or proven causal relationships. Simultaneity, changes to benefit eligibility, claims processing and coverage, country-specific exchange-rate regimes, omitted national and global shocks, predictor collinearity, regime breaks, changing survey construction, and revision leakage remain plausible. There are far fewer independent episodes than state-month or country-year observations. Cross-country annual release timing is not reconstructed. Findings are associations conditional on the stated models and sources.

# Conclusion

No candidate passes the scientific acceptance standard. The paper contributes explicitly specified, interpretable forecasts, comparisons that isolate the proposed innovation, and reproducible evidence about where those comparisons fail. The study is a negative-results and methods contribution, not the announcement of a Taylor-scale discovery.

# References

1. Barnichon, R., and C. J. Nekarda. 2013. [The Ins and Outs of Forecasting Unemployment](https://www.federalreserve.gov/pubs/feds/2013/201319/201319abs.html). Federal Reserve Board FEDS 2013-19.
1. Corson, W., and W. Nicholson. 1988. [An Examination of Declining UI Claims During the 1980s](https://oui.doleta.gov/dmstree/op/op88/op_03-88.pdf). U.S. Department of Labor, Research Report OP 03-88. See printed p. 73.
1. Garimella, K., Ò. Jordà, and S. R. Singh. 2025. [A New Labor Market Stress Indicator](https://www.frbsf.org/wp-content/uploads/wp2025-31.pdf). Federal Reserve Bank of San Francisco Working Paper 2025-31.
1. Drehmann, M., and M. Juselius. 2014. [Evaluating early warning indicators of banking crises: Satisfying policy requirements](https://www.bis.org/publications/working-paper-421-evaluating-early-warning-indicators-banking-crises-satisfying-policy-requirements). International Journal of Forecasting 30(3), 759–780.
1. Gavin, W. T., and K. L. Kliesen. 2002. [Unemployment Insurance Claims and Economic Activity](https://fraser.stlouisfed.org/files/docs/publications/frbslreview/rev_stls_2002_v84_no3.pdf#page=22). Federal Reserve Bank of St. Louis Review 84(3).
1. Lee, T.-H. 1992. [Stock-Flow Relationships in US Housing Construction](https://faculty.ucr.edu/~taelee/paper/1992_Oxford_Bulletin_of_Economics_and_Statistics.pdf). Oxford Bulletin of Economics and Statistics 54.
1. Macaluso, C. 2026. [What Unemployment Insurance Claims Can and Cannot Tell Us](https://www.richmondfed.org/publications/research/economic_brief/2026/eb_26-24). Federal Reserve Bank of Richmond.
1. Milesi-Ferretti, G. M., and A. Razin. 1998. [Current Account Reversals and Currency Crises: Empirical Regularities](https://www.imf.org/external/pubs/ft/wp/wp9889.pdf). IMF Working Paper 98/89.
1. Saunders, T., and P. Tulip. 2019. [A Model of the Australian Housing Market, Appendix B: Completions](https://www.rba.gov.au/publications/rdp/2019/2019-01/appendix-b.html). Reserve Bank of Australia RDP 2019-01.
1. Taylor, J. B. 1993. [Discretion versus policy rules in practice](https://web.stanford.edu/~johntayl/Papers/Discretion.PDF). Carnegie-Rochester Conference Series on Public Policy 39, 195–214.
1. U.S. Bureau of Labor Statistics. [Local Area Unemployment Statistics: Calculation](https://www.bls.gov/opub/hom/lau/calculation.htm); [LAUS questions, including census divisions](https://www.bls.gov/lau/laufaq.htm#Q19).
1. U.S. Census Bureau. [Survey of Construction: Definitions](https://www.census.gov/construction/soc/definitions.html); [Starts to completions durations](https://www.census.gov/construction/nrc/data/time.html).
1. IMF. [World Economic Outlook database](https://www.imf.org/en/Publications/WEO/weo-database), October 2026. Real GDP growth, `NGDP_RPCH`.
1. BIS. [Credit-to-GDP gaps](https://data.bis.org/topics/CREDIT_GAPS); [Debt service ratios](https://data.bis.org/topics/DSR).
1. World Bank. World Development Indicators: [Current account balance](https://data.worldbank.org/indicator/BN.CAB.XOKA.GD.ZS); [total reserves in months of imports](https://data.worldbank.org/indicator/FI.RES.TOTL.MO).

1. Gertler, M., C. Huckfeldt, and A. Trigari. 2026. [Temporary Layoffs, Loss-of-Recall, and Cyclical Unemployment Dynamics](https://doi.org/10.1257/aer.20220749). American Economic Review 116(3), 862–896.
1. Valletta, R. G. 2013. [House Lock and Structural Unemployment](https://www.frbsf.org/wp-content/uploads/wp12-25bk.pdf). Federal Reserve Bank of San Francisco Working Paper 2012-25.
1. U.S. Bureau of Labor Statistics. [Table A-12: Unemployed Persons by Duration of Unemployment](https://www.bls.gov/news.release/empsit.t12.htm); [CPS Labor Force Status Flows](https://www.bls.gov/cps/cps_flows.htm).
1. Federal Reserve Bank of St. Louis. [ArchivaL Federal Reserve Economic Data (ALFRED)](https://alfred.stlouisfed.org/), series UNEMPLOY, CLF16OV, UEMP15OV and UEMP27OV.

# Technical appendix

## Sample exclusions and forecast scoring

Data retrieval records source and checksums. Complete observations are required; missing target or predictor dates are not bridged. Each protocol specifies which time and geographical observations are in estimation and validation. Full precision estimates, metrics, and all candidate codes accompany the repository. Earlier and later model versions are not overwritten to create a more favorable test. The state exercise used 12,689 discovery rows and 1,200 held-out rows in ten states; estimated losses are correlated over time and across states. No country observation was imputed to fill a missing WDI series.

## Implementation and disclosure

Six independent GPT-6.3 Astra agents, each at **Max** reasoning effort, worked on literature, data, theory and diagnostics, independent candidate generation and modeling, validation, and adversarial review. The coordinator combined the analyses, ran the U.S. comparisons, verified the files and drafted the paper. This disclosure describes the tools used, not authorship. Alex Chen conceived and led the project; the paper is credited to the project. The labor-market follow-up used the same role separation across six independently tasked GPT-6.3 Astra Max subagents. This release has not undergone human peer review.

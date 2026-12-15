---
title: "What Does a Federal Reserve Press Conference Reverse?"
subtitle: "A shared-price diagnostic for the policy-rate path | Macroeconomic Rule Discovery, Phase IV"
author:
  - "Macroeconomic Rule Discovery research project"
  - "Project creator and lead: Alex Chen"
date: "December 15, 2026 | Version 0.4.0"
abstract: |
  A negative correlation between market responses to a Federal Reserve statement and the subsequent press conference does not distinguish a policy-path revision from same-direction correction or the mechanical reuse of an intermediate price. First we reproduce the published rate-factor evidence. We then formulate a covariance difference in common maturities and units that cancels symmetric shared-endpoint error under stated conditions. On 23 scheduled U.S. policy meetings in 2022–24 the contrast is +2.33 squared basis points, with a 95 percent jackknife reference interval of −7.83 to +12.49. The 2025–26 time-transfer coefficient is +0.73 on 16 meetings and is also imprecise. The data do not distinguish the mechanisms. A sharp sensitivity analysis shows how little outcome-correlated quote error could account for either point estimate. This is a replication and identification result, not a new causal policy rule.
fontsize: 11pt
geometry: margin=1in
colorlinks: true
linkcolor: MidnightBlue
urlcolor: MidnightBlue
---

# The scientific question

A central bank's first statement sets a policy decision and signals the likely path. The subsequent press conference can help markets interpret that decision, report broader information, or clarify reactions to contingencies. A press conference can also appear to reverse the statement because the first return and the second enter with opposite signs at a common price measurement. Economists use those reactions to identify monetary shocks. Separating policy news from a measurement artifact matters to event-study estimates of the effects of monetary tightening and to decisions about whether to summarize a meeting by a single shock.

Phase III of this project screened numerous interpretable forecasts. Phase IV begins with an economic disagreement and tests a necessary restriction instead. This paper is not a re-estimation of the central-bank private-information versus public-news-response literature. Bauer and Swanson (2023) examine that problem; Jarociński and Karadi (2026) already model the two channels jointly. The question here is narrower: **can common-endpoint error plus a correction along the same maturity direction explain a negative statement–presser correlation, or do the prices show directional repricing that survives the noise challenge?**

Acosta et al. (2026 revision) document that the covariance of summary surprises changes across eras, while describing the press conference as a distinct source of signals. Narain and Sangani (2026, with a timing corrigendum) document changing market effects, particularly for equities and Treasury rates. Byun et al. (2026) emphasize the idea that statements provide a coarse signal which press conferences refine. These findings can coexist; a sign reversal does not tell us which mechanism dominated. The design uses a shared-quote implication before asking whether the data are informative enough to separate mechanisms.

# Published evidence and feasibility

We rebuilt the Acosta et al. Table 1 surprise measures on their sample period and matched the published end of December 2024 before estimating the factors. The supplied methodology standardizes each event type separately, extracts the first principal component from MP1, MP2 and ED2–ED4 (minutes omit MP1), and scales it by the slope of daily one-year Treasury yield changes on that component. The OLS intercept is used in estimation but not in the surprise series. Pearson correlations use only matched statement and press-conference dates; the standard deviations generally use each full eligible window sample, so they need not use the same meetings. Using April 27, 2011, the literal first press conference, as the start date for the first press-conference-era rows matches all 26 printed values to their precision. Using the start of April instead shifts the pre-liftoff minutes standard deviation to 0.91 bp instead of 0.92; it does not change the pairwise result. We report the sensitivity rather than hiding the date convention. The supplied live factor series also matched all 835 reproduced numeric factor values to floating-point precision using the bundled daily-yield file.

| Subsample from the published table | Matched meetings | Published correlation | Reproduced correlation |
|:--|--:|--:|--:|
| First press conference through December 2024 | 81 | −0.14 | −0.13770 |
| April 2011 through January 2022 | 58 | +0.23 | +0.22714 |
| March 2022 through December 2024 | 23 | −0.27 | −0.26796 |
| 2015–2019 | 24 | +0.44 | +0.43930 |

PCA factors computed for the two windows use separate weights and normalizers. Their correlation is not a direct scalar comparison of the same maturity exposure. If their loadings are \(w_S\) and \(w_P\), common independent quote error contributes \(-w_S^{\mathsf T}\Sigma_1 w_P\); with unequal loadings even the sign of this term need not be negative. The study does not decompose the published factor correlation. To test a mechanism, we use the same two futures maturities in the same units, on matched meetings. The maturities are not the PCA surprise.

### Related Fed study: scope of the cross-check

Byun et al.'s Figure 2 plots Federal Reserve press-conference futures-rate changes against statement changes, separating the Bernanke–Yellen period from Powell's. Slopes digitized from the printed regression lines are approximately +0.144 and +0.015. Using their overlapping chair dates and the analogous public USMPD distant contract, the slopes are +0.149 (28 meetings) and −0.056 (54 meetings); our 90% HC3 reference intervals include zero in both periods. June 15, 2022 is a sign-reversal example in both data treatments; the public workbook gives +6.5 and −22.5 bp. This is **not an exact replication** of that figure. The original accessible-materials archive contains rendered graphics and corresponding descriptions, no original CME market observations or executable market-data code. Their short trade-price window is not the USMPD's longer press-conference window and price median. The original study also analyzes transcript content, which this check does not replicate.

The other candidate questions considered fiscal slack versus the timing of purchases, labor hoarding versus declining post-pandemic reallocation, and sticky-invoicing predictions for export value versus volume. We did not open new outcome tests in those domains. They share an identification problem, but the Fed window question permits an observable, sharp restriction on accessible common-price data and a close published replication. Its strongest limitations can be described without fitting alternative regressions until one succeeds.

# Economic mechanisms and testable restrictions

Let \(S=(S_2,S_4)\) and \(P=(P_2,P_4)\) be the short- and longer-horizon contract changes in the statement and presser windows, in basis points. \(K=\operatorname{Cov}(S,P)\) is the two-by-two cross-window covariance matrix, where rows index statement maturities and columns press-conference maturities.

## One statistical price reused in both windows

In a simplified model, true movements are \(s,p\), and the first, shared, and final endpoint error vectors are \(e_0,e_1,e_2\):
\[
 S=s+e_1-e_0,\qquad P=p+e_2-e_1.
\]
If endpoint errors are serially uncorrelated and orthogonal to the true movements, \(K=\operatorname{Cov}(s,p)-\operatorname{Var}(e_1)\). In particular, the intermediate error enters each diagonal covariance with a negative sign. Correlated intermediate errors across contracts also change the off-diagonals, but their covariance matrix is symmetric. This is the multivariate analogue of the negative-covariance mechanism underlying Roll (1984)'s bid–ask model, not an estimate of a bid–ask spread. The pure version with independent efficient increments imposes that \(K\) is symmetric negative semidefinite. We do not turn the eigen-directions of the sample matrix into post-hoc statistical tests.

## One direction versus a rotation

Suppose press-conference repricing is along the same near/far policy-rate vector as the statement: \(s=a u\), \(p=a v\), with scalar innovations \(u,v\). With negative \(\operatorname{Cov}(u,v)\) this model produces a genuine correction. But its cross-window covariance is also symmetric. The same restriction holds if \(p=k s+\eta\) for a constant scalar \(k\) and noise \(\eta\) orthogonal to \(s\). If the press conference loads instead on another direction \(b\), the asymmetry is
\[
 A=K_{24}-K_{42}
   =(a_2b_4-a_4b_2)\operatorname{Cov}(u,v).
\]
When \(a_2>0\), \(b_2>0\), \(b_4/b_2>a_4/a_2\), and the latent moves oppose each other on average, \(A<0\). We do not select observed negative statement–presser days to impose that premise.

A nonzero \(A\) would contradict the shared-error and proportional model **jointly under its assumptions**, not identify a press-conference effect. For example, if one statement move \(Z\) is incorporated gradually, with fraction \(\lambda_i\) reflected by the common endpoint in contract \(i\), then even with no true presser news:
\[
 A=b_2b_4(\lambda_2-\lambda_4)\operatorname{Var}(Z).
\]
Because the middle price is itself averaged or measured over a window, it need not be orthogonal to the true rate movement. Even a single efficient jump can be allocated to different legs if one contract's sampled median is dominated by pre-jump prices and the other by post-jump prices. This is consistent with exact total-event closure. An unequal same-maturity correction \(p=D s+\eta\) for diagonal \(D\) also produces asymmetry. Conversely two genuine types of news can be uncorrelated, or their joint covariance may be symmetric even though their directions differ. Zero asymmetry is not evidence of zero information. Similar signed cross-direction constructions appear in lead–lag statistics (Bennett, Cucuringu and Reinert, 2022); neither the statistic nor the measurement error concern is itself a novelty claim.

## Sensitivity without orthogonality of the shared error

In the middle-endpoint-only case set \(T=S+P=s+p\). Direct expansion, without independence, gives
\[
 A_{\rm obs}-A_{\rm true}=
   \operatorname{Cov}(e_{1,2},T_4)-\operatorname{Cov}(e_{1,4},T_2).
\]
If centered joint RMS error is at most \(\delta\) bp, Cauchy–Schwarz implies a sharp interval
\[
 A_{\rm true}\in A_{\rm obs}\ \pm\ \delta\sqrt{\operatorname{Var}(T_2)+\operatorname{Var}(T_4)}.
\]
With a consistent \(n-1\) divisor for finite samples, the endpoint is attained by choosing the centered error proportional to \((T_4-\bar T_4,-T_2+\bar T_2)\), with a negative proportionality for the other endpoint. The reported tipping value is the **smallest admissible RMS error** in this restricted model that can set the true contrast to zero. It is not an estimate of noise or a guaranteed realistic error process. If ordinary endpoint errors also matter, or if prices are asynchronous, this restricted bound does not cover all of those channels. Seven Lean declarations check the algebra used in these arguments, not the economic or statistical assumptions.

# Data, windows and inference

The pinned December 10, 2026 USMPD release provides event timestamps and realized percentage-point changes derived from LSEG Tick History. Changes for eligible 2022–26 SOFR contracts are multiplied by 100 to give bp. We use ED2 and ED4, corresponding to the third and fifth active quarterly SOFR contracts, not constant-maturity spot rates. The labels refer to Eurodollar rates before January 2022. This is historical event analysis, not a contemporaneous prediction experiment.

The standard scheduled release and press conference begin at 14:00 and 14:30 Eastern. The statement window is −10/+20 minutes and the press conference window −10/+60 from its start. According to the August 2026 online appendix, each endpoint usually takes a median over a ten-minute interval: 13:45–13:55, 14:15–14:25, and 15:25–15:35 Eastern. Sparse observations can require looking beyond the stated interval for three distinct consecutive prices. The shared object is a median, not necessarily a particular trade. Rapid repricing, contract-dependent sparse sampling, and private data limits matter even when the total-session change exactly equals the sum of the two legs. No raw quotes or tick-quality counts are in the public event workbook.

We use scheduled meetings only, join by unique local date, check a 30-minute gap and complete data for both maturities in all three event sheets. Closure is a sample-wide validity check, not a reason to drop unusual events. The March 2022–December 2024 sample follows the published liftoff split. A disjoint 2025–26 window is a time-transfer comparison, not a prospectively sequestered sample. A separate 2019–21 Eurodollar sample is descriptive only; the instrument switch and macro regime prevent treating it as a before-and-after causal design.

The locked protocol required agreement across a delete-one jackknife reference interval and percentile intervals from circular blocks of three and five consecutive meetings, exclusion of zero in the same direction, sign stability to leaving out any meeting or calendar year, and at least 20 usable observations. Blocks are sensitivity checks; three historical calendar years do not justify assuming independent shocks. Estimates and sensitivity tests are not policy advice or forecasts. No results-based selection of meetings or additional inference families followed the negative result.

# Empirical results

| Scheduled paired sample | Meetings | Near corr. | Far corr. | \(A\), bp squared | 95% jackknife reference interval |
|:--|--:|--:|--:|--:|:--|
| SOFR, March 2022–December 2024 | 23 | −0.310 | −0.048 | +2.332 | [−7.828, +12.493] |
| SOFR, 2025–December 2026 snapshot | 16 | +0.410 | +0.227 | +0.733 | [−3.368, +4.835] |
| Eurodollar, 2019–2021 | 23 | +0.299 | +0.198 | +0.057 | Descriptive only |

The historical three- and five-meeting block intervals are \([-5.923,11.819]\) and \([-5.405,11.333]\). The time-transfer intervals are \([-2.867,4.601]\) and \([-2.958,4.395]\). Dropping one historical meeting can flip the sign; dropping a year can flip the sign in either SOFR sample. The largest single centered product contributes about 20% of the absolute total in the historical panel. The historical point estimate is positive, not the sign predicted for a more back-loaded reversal conditional on a negative common innovation covariance, and the sampling uncertainty is wide. Neither panel qualifies.

Both SOFR panels achieved closure on every eligible contract within 0.02 bp; in fact, their maximum discrepancies are within \(9\times 10^{-14}\) bp. One Eurodollar ED4 row has a 0.50 bp gap; it remains in its descriptive panel. Strong closure is consistent with the common window construction, not independent validation of accurate measurement. The return-to-return correlations changed sign in the newer pair of SOFR panels, so one should not use the negative 2022–24 point estimate as a generic feature of FOMC press conferences.

The sharp shared-error tipping values are **0.159 bp** joint RMS in 2022–24 and **0.064 bp** in 2025–26. In the restricted model alone, such an error correlated with the combined move could erase the respective point estimates. We do not observe such errors. Nor does this show that the observed negative correlations were artifacts. The joint conclusion is a failure to distinguish a stable path rotation from measurement and alternative economic mechanisms, not acceptance of any null hypothesis.

![Same-maturity raw correlations and cross-maturity asymmetry. The later sample is disjoint by date, but too small to meet the support requirement. The intervals are alternative uncertainty calculations on the same meetings.](manuscript/figures/phase4.png){width=99%}

# Verification and next discriminating evidence

An independent base-R workbook parser and analysis reproduced the sample counts, covariance contrast, deletion diagnostics and reference intervals. The maximum numerical difference across the deterministic main diagnostics was \(4.80\times10^{-14}\) in source units. Independent random-number seeds yielded block-bootstrap endpoints differing by at most 0.304 squared bp; every interval included zero in both implementations. The published archive records both series of calculations and explicit tolerances. The Lean checks and R replay increase confidence in the computations; neither turns imprecise evidence into a discovery.

New evidence should separate quote measurement from genuine changes in expectations. Retain time-stamped bid and ask observations from at least two sources at both endpoints and report staleness and the number of distinct prices. Preserve a non-overlapping alternative window and a no-news control clock. A clear difference between independent-price and shared-median estimates would speak to measurement; a stable asymmetric estimate with independently measured boundaries and presser sentence timestamps would strengthen a directional-economic interpretation. Where interpreted causally, a timing shift or validated independently tagged news variation would still need an exclusion argument. A text correspondence alone does not supply it.

The public ECB EA-MPD provides a concrete external feasibility check. Before July 2022 the statement and conference used separate price windows; from July 21 the nominal windows share the 14:30–14:40 Frankfurt endpoint. For all three two-, five- and ten-year OIS tenors, 101 earlier and 27 later meetings have both windows; restricting to 2019 onward gives 28 and 27. No ECB outcome contrast was run in this release. The change also shifted the local schedule relative to U.S. releases and coincided with the ECB's first hike of the cycle and its Transmission Protection Instrument announcement. This is not a clean treatment of the shared price window.

A prospective protocol can log the same two-contract outcomes with dates and source hashes, keep them closed until reaching a predeclared support threshold, and include meetings without strong surprises. The threshold should be powered from dependence-aware precision rather than a desired sign. Changes in scheduling, instrument conventions or quote sources require a new protocol, not silent pooling. This release does not claim a future causal validation or a globally novel law.

# Provenance and references

Alex Chen is project creator and lead. Six independently tasked GPT-6.3 Astra Max research agents contributed literature comparisons, data integrity, replication, independent R validation, an ECB feasibility audit and adversarial reasoning. The coordinator froze the test, built the Python implementation, compiled the Lean checks, and integrated the paper. No external human review occurred. The repository publishes study-written code and aggregate results; original data and author packages remain at their providers. The locks are local timestamps rather than public preregistrations.

1. Acosta, M., A. Ajello, M. D. Bauer, F. Loria, and S. Miranda-Agrippino. [Financial Market Effects of FOMC Communication](https://doi.org/10.24148/wp2025-30), FRBSF WP 2025-30, August 2026 revision. [Data and code](https://www.frbsf.org/research-and-insights/data-and-indicators/us-monetary-policy-event-study-database/); [Online Appendix](https://www.michaeldbauer.com/files/fed-mps_online_appendix.pdf).
2. Byun, R., B. Fees, M. M. Jacobson, and T. B. Walker. [The Fed's Fine-Tune: Coarse Statements and Predictive Pressers](https://doi.org/10.17016/FEDS.2026.029), May 2026.
3. Narain, N., and K. Sangani. [The Market Impact of Fed Communications: The Role of the Press Conference](https://www.ijcb.org/journal/v22n1/market-impact-fed-communications-role-press-conference), IJCB 22(1), 2026. [Corrigendum](https://www.ijcb.org/sites/default/files/journalv22n1/ijcb-v22n1-corrigendum.pdf).
4. Roll, R. (1984). [A Simple Implicit Measure of the Effective Bid–Ask Spread in an Efficient Market](https://doi.org/10.1111/j.1540-6261.1984.tb03897.x), *Journal of Finance* 39, 1127–1139.
5. Bennett, S., M. Cucuringu, and G. Reinert (2022). [Lead–lag detection and network clustering for multivariate time series](https://arxiv.org/abs/2201.08283), section 2.
6. Bauer, M. D., and E. T. Swanson (2023). [An Alternative Explanation for the Fed Information Effect](https://doi.org/10.1257/aer.20201220), *American Economic Review*.
7. Jarociński, M., and P. Karadi (2026). [Monetary Policy Surprises with Imperfect Information](https://op.europa.eu/en/publication-detail/-/publication/d716c71d-c14e-11f1-988f-01aa75ed71a1/language-en), ECB Working Paper 3292.

# Originality audit: which claims survive comparison with prior work?

**Object:** [Simple Macroeconomic Forecasting Rules: A Benchmark Study, v0.2.0](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/blob/ba8fc4830d88b2b956edf9c77605ab93212e6db0/paper/manuscript/manuscript.md), including the [labor follow-up](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/tree/ba8fc4830d88b2b956edf9c77605ab93212e6db0/followup).

**Review date:** 15 December 2026. **Status:** independently assigned AI literature and equation review, not external human peer review. [Search record and limitations](SEARCH_LOG.md).

## Decision

The paper's restraint is warranted. **None of its eight candidates establishes a new economic relationship.** The most defensible contribution is a set of explicit, reproducible comparisons, including unsuccessful ones. The particular transforms, timing and test samples may differ from earlier studies. No priority claim for those exact combinations follows from this search.

The closest overlaps are more specific than a shared topic. Lee already used both gaps in the housing equation. A BIS study already included credit growth and debt service together in a future GDP regression. Ochsen already estimated the unemployment rate's relationship with two of three duration shares. These are reasons to narrow the claims, not allegations of copying. None of these studies is an exact replication of the project's forecast exercise.

| Candidate | What predates this study | What this study actually tests | Classification |
|---|---|---|---|
| Claims pressure | Stock-flow accounting, continuing/initial ratio, release forecasts | Added predictive value of one staggered product | Interaction variant |
| Housing | Two-gap stock-flow error correction | Whether a lower-bound proxy beats total stock under the same conversion formula | Proxy substitution |
| Reserve cover | Deficit and reserves in reversal models; import-cover convention | Product of two one-sided terms for a continuous annual change | Nonlinear specification |
| Credit and debt service | Joint crisis indicators and growth regressions | Product of positive credit and debt-service deviations | Nonlinear specification |
| A. Temporary layoffs | Recall composition and distinct unemployment dynamics | Different slopes for changes in two components | Composition contrast |
| B. Duration carryover | Lagged duration counts and continuation measures | Incremental value of a second log ratio | Reparameterized regression |
| C. Participation | Three-state labor flows and rate projections | Fixed transition probabilities against restricted controls | Simplified forecasting benchmark |
| D. Current duration | Two duration shares in unemployment regressions; vintage duration forecasting | A fixed U.S. six-month prediction evaluated with archived releases | Selected benchmark, not a new law |

The classification is separate from the numerical replication and statistical tests. A new specification can fail, and a known method can make useful predictions. Here even the study's own acceptance criteria rule out promoting the proposals. No current result licenses a causal or policy interpretation.

### The Taylor comparison

[Taylor (1993), equation (1) and Figure 1](https://web.stanford.edu/~johntayl/Onlinepaperscombinedbyyear/1993/Discretion_versus_Policy_Rules_in_Practice.pdf#page=8) gives a policy prescription, $r=p+0.5y+0.5(p-2)+2$, and compares its path with the federal funds rate. The simple coefficients reflect prior policy research and round-number choices. Forecasting an outcome conditional on observed states does not prescribe an instrument setting. The published introduction is correct to borrow interpretability alone.

## I. Original four proposals

### 1. Claims pressure

**Prior equations.** [Corson and Nicholson (1988), printed p. 73](https://oui.doleta.gov/dmstree/op/op88/op_03-88.pdf#page=90) measured continuing claims per initial claim in a coverage study. [Gavin and Kliesen (2002), equation (2) and Table 3](https://fraser.stlouisfed.org/files/docs/publications/frbslreview/rev_stls_2002_v84_no3.pdf#page=22) added a weekly claims measure to a constant and twelve monthly lags of a labor outcome, testing initial and continuing claims separately. Their weekly variable compares partial-month releases with a previous-month average in logs. They studied unemployment, payrolls and hours.

[Price (2023), equation (1)](https://www.brendanmichaelprice.com/research/working/Price-ContinuedClaims-20230111.pdf#page=2) accounts for the previous stock, new and reopened filings, denials, exhaustions and other withdrawals. [Macaluso (July 2026), Figure 1](https://www.richmondfed.org/publications/research/economic_brief/2026/eb_26-24) separates arrivals from exits through fixed-rate counterfactuals. These precede the project's stylized constant-arrival, constant-exit recurrence. The recurrence describes an insured stock, not the population unemployment rate. More persistence at a lower exit hazard does not identify the lagged change in a claims ratio as that hazard, or determine a signed product coefficient.

**Difference.** The national model adds $x_tp_t$ to momentum and two clipped log changes, using adjacent four-week signals relative to thirteen-week histories. The comparison asks whether the fitted slope on one feature varies with the other. It is not the discovery of either input or of a new transition probability.

**Transfers.** [Garimella, Jordà and Singh (2025), equations (1)–(2)](https://www.frbsf.org/wp-content/uploads/wp2025-31.pdf#page=8) formed $(IC+CC)/(IC+CC+NFP)$ with smoothed state claims and payrolls, then fitted a state unemployment measure. This is reconstruction, not the project's six-month forecast with year-over-year state transformations. [BLS LAUS methods, state models](https://www.bls.gov/opub/hom/lau/calculation.htm) also document the use of UI claims as an auxiliary regressor. Geography changes the setting, not the novelty of the mechanism or the number of independent national cycles. Moving to payrolls changes the target, but claims-based payroll forecasts already appear in Gavin and Kliesen.

### 2. Mature housing pipeline

[Lee (1992), pp. 421–422](https://faculty.ucr.edu/~taelee/paper/1992_Oxford_Bulletin_of_Economics_and_Statistics.pdf) uses $z_t=S_t-C_t$ and $w_t=C_t-\kappa U_t$ to predict changes in completions, with additional lagged differences. In the project's notation, the earlier equation has the form

$$
\Delta C_{t+1}=a+b(S_t-C_t)+c(C_t-\kappa U_t)+\text{lagged changes}+\epsilon_{t+1}.
$$

For total stock $B=U$, a fixed conversion rate $\kappa$ and no extra lagged changes, the two terms in the project's model equal these gaps up to coefficient relabeling and a sign reversal. **The actual models are not identical**: the project uses a trailing ratio of four-quarter totals, then substitutes $M_t=[U_t-S_t]_+$ for the stock both inside and outside that ratio. Under Lee's stock identity, $M_t=[U_{t-1}-C_t]_+$. It is not separately observed vintage information. Lee also notes that constructed and reported stock series can differ; [Census](https://www.census.gov/construction/pdf/nrc_relationships.pdf) explains complications including abandoned construction. [Saunders and Tulip (2019), Appendix B.2](https://www.rba.gov.au/publications/rdp/2019/2019-01/appendix-b.html) likewise map commencements to completions by error correction in Australia.

**Decision.** Compare the adaptive proxy with total stock. Do not claim the two-gap structure, accounting identity or measured cohort age as discoveries. An unfavorable proxy comparison does not show that true construction age cannot predict completions.

### 3. Reserve-cover squeeze

[Milesi-Ferretti and Razin (1998), pp. 15–18](https://www.imf.org/external/pubs/ft/wp/wp9889.pdf#page=15) model the probability of a multiyear reversal by probit, with lagged deficit and foreign reserves relative to imports among the predictors. [Bugamelli and Paternò (September 2005 draft)](https://www.bde.es/f/webbde/Agenda/Eventos/05/Nov/Fic/MatteoBugamelli17.pdf) investigate how remittances modify the relationship between reserves and reversal risk. That interaction has a different partner and outcome. [IMF (2011), Assessing Reserve Adequacy](https://www.imf.org/external/np/pp/eng/2011/021411b.pdf) already discusses three months of imports as a rule of thumb and its limitations.

The project forecasts the **size** of next year's current-account change, not a crisis indicator. Its extra term is $\delta[-A]_+[1-\text{cover}/3]_+$. For deficits with coverage below three months this adds a coverage-dependent slope on the deficit; at and above three months the term vanishes. It imposes a continuous kink, not a discontinuity estimated from data. The three-month convention, the deficit channel and the logic of limited buffers all predate the study. The product, median-gap control and pooled robust fit define a testable specification rather than a discovered threshold.

### 4. Credit-service crowding

Two distinct prior comparisons matter.

1. [Drehmann and Juselius (2013), BIS WP 421, §4.3 and Graph 7](https://www.bis.org/publications/working-paper-421-evaluating-early-warning-indicators-banking-crises-satisfying-policy-requirements.pdf) combine crisis-warning indicators including the credit-to-GDP gap and debt-service ratio (DSR). Their conjunction takes the minimum of two binary threshold signals. It is not a continuous interaction in a growth regression.
2. [Kharroubi and Kohlscheen (2017), equation (1)](https://www.bis.org/publications/consumption-led-expansions_1.pdf#page=8) already include both private credit-to-GDP growth and the DSR in forecasting-horizon regressions for subsequent GDP growth over one to five years. Their additive model also includes prior GDP growth, house-price growth, years of consumption-led expansion and country and year effects. [Drehmann, Juselius and Korinek (2023), BIS WP 1098, equations (5)–(7)](https://www.bis.org/publications/working-paper-1098-long-term-debt-propagation-and-real-reversals.pdf#page=13) link new borrowing, debt service and subsequent real activity.

Thus switching from crisis prediction to output growth is insufficient to establish originality. The project's distinguishing feature is multiplying a positive Q4 **gap**, not credit growth, by the positive excess DSR over a five-year median in a one-year pooled forecast. The paper reports a positive product coefficient against a negative prediction. This rejects promotion of that specification under its own screen, not all debt-service mechanisms.

## II. Labor-market follow-up

### A. Temporary layoffs

[Hall and Kudlyak (February 2022 revision), §4 and footnote 2](https://www.frbsf.org/wp-content/uploads/wp2021-17.pdf#page=10) divide temporary-layoff and jobless counts by the labor force and distinguish the two rates. [Gertler, Huckfeldt and Trigari (2026), AER abstract](https://doi.org/10.1257/aer.20220749) analyze the risk that workers expecting recall lose that option. An initial recall expectation need not make future aggregate unemployment fall.

Let $v$ denote the temporary-layoff rate. Holding the gap control fixed, $b\Delta_3u+d\Delta_3v=b\Delta_3(u-v)+(b+d)\Delta_3v$. The added coefficient is the **difference** between slopes for temporary and residual momentum. It is not a direct estimate of the probability of recall or even the total slope on temporary layoffs. The project tests the forecast value of this contrast, not a new category of unemployment.

### B. Duration carryover

[Valletta (April 2013 revision), appendix, pp. 30–31, fourth continuation ratio](https://www.frbsf.org/wp-content/uploads/wp12-25bk.pdf#page=34) compares the 27–39 week group at $t$ with the 13–26 week group at $t-3$. The study uses nested tails rather than those finite bins. In the study's notation, $D$ and $L$ are counts at 15+ and 27+ weeks and $U$ is the unemployment count. Define $A=\log(D_t/U_{t-3})$ and $B=\log(L_t/D_{t-3})$. Then

$$
cA+dG=(c-d)A+dB,\qquad G=B-A=\log(L_t/D_t)-\log(D_{t-3}/U_{t-3}).
$$

With positive counts, identical rows and unrestricted linear regression, the two representations span the same predictors. Dropping $G$ tests the extra information in $B$ conditional on $A$ and momentum. It does not test whether the subtraction creates information. Grouped stocks do not follow the same individuals across dates, and three months is not a fixed match to these weekly cutoffs. This is a lagged-composition test, not a newly measured survival probability.

### C. Participation flows

Barnichon and Nekarda ([2012 Brookings version](https://www.brookings.edu/articles/the-ins-and-outs-of-forecasting-unemployment-using-labor-force-flows-to-forecast-the-labor-market/); [2013 FEDS version, equations (10)–(13)](https://www.federalreserve.gov/pubs/feds/2013/201319/index.html)) already model employment, unemployment and nonparticipation. They derive the unemployment rate from projected stocks and forecast six transition probabilities with a VAR at longer horizons. Their simpler constant-rate alternative is not equivalent to deleting nonparticipants from reported gross flows.

The project propagates a row vector via $x_tP_t^6$ with fixed monthly row-normalized transitions. Its restriction removes nonparticipation and renormalizes the remaining rows. Its secondary comparison replaces the current mix of entrants from nonparticipation with the preceding 36-month pooled mix, preserving the current total exit rate from nonparticipation. The three-state result against the restricted model is evidence about those choices, not a replication or defeat of the published model. The study reports that the direct AR(6) comparator had lower MAE.

### D. Current duration shares

**Closest direct prior specification.** [Ochsen (2008), University of Rostock WP 88, §§4.2–4.3, pp. 15–16](https://www.econstor.eu/bitstream/10419/39724/1/610649833.pdf#page=18) relates log unemployment to **two of three duration shares** plus institutional and macroeconomic controls and fixed effects, interpreting slopes relative to the omitted group. The sample covers 16 OECD countries over 1975–1995, with duration thresholds at three months and one year. This is a contemporaneous level model, not a six-month prediction. Section 4 also explains how the long-term share can rise as the unemployment rate falls after a shock.

**Closest prior forecasting inputs.** [Ahn (2015), dissertation chapter 3, §§3.2.2–3.2.3 and footnote 14](https://escholarship.org/content/qt4vn986sx/qt4vn986sx.pdf#page=173) uses real-time ALFRED duration counts, including 15–26 and 27+ weeks, and estimates duration-specific exit probabilities from CPS microdata. Several competing VAR and factor models use exit information. This does not establish that Ahn estimated the project's two-share OLS equation. [Ahn and Hamilton (2018 revision), §1](https://econweb.ucsd.edu/~jhamilton/AH1.pdf#page=5) model the grouped duration distribution with unobserved heterogeneity. [Chodorow-Reich and Coglianese (2021)](https://www.johncoglianese.com/publication/duration-simulation/duration-simulation.pdf) project the duration distribution **conditional on** an auxiliary unemployment forecast, the opposite prediction direction.

**Exact scope of the algebra.** The printed weights imply

$$
2.54617D/U-4.10527L/U=2.54617(D-L)/U-1.55910L/U.
$$

This is an exact change of coordinates for the published inputs, not an exact identity with a separately published 15–26 week series. The [BLS employment release dated 4 December 2026, Table A-12 and seasonal-adjustment note](https://www.bls.gov/news.release/archives/empsit_12042026.htm) illustrates the distinction. For November the seasonally adjusted counts in thousands give $3{,}083-1{,}921=1{,}162$ versus the displayed 15–26 week count of $1{,}161$. Rounding alone could account for that difference. Separately, BLS notes that total unemployment and the duration components are aggregated differently. The exact comparison group in the reparameterization is the residual $U-D$. This illustration is **outside the evaluation period** and does not change the project's forecasts.

**Decision.** D combines familiar ingredients in a specific design: U.S. three-month momentum, two current count ratios, a six-month change, a January 2020 training snapshot, and a common sample of 67 archived origins. It was a comparator chosen after development scoring. The historic replay is the contribution to report, including its loss to no change; it cannot establish first use of unemployment composition or general predictive superiority.

## Citation corrections and limits

| Reference in the release | Check and recommended treatment |
|---|---|
| Garimella, **K.**, Jordà and Singh (2025) | **Incorrect initial** in both manuscript and typeset source. [The SF Fed](https://www.frbsf.org/research-and-insights/publications/working-papers/2025/12/a-new-labor-market-stress-indicator/) gives **Rohit Garimella**, as does the repository's BibTeX entry. Use R. |
| Drehmann and Juselius (2014) | **Version mismatch.** The link points to [BIS WP 421, 13 August 2013](https://www.bis.org/publications/working-paper-421-evaluating-early-warning-indicators-banking-crises-satisfying-policy-requirements), not the [2014 journal article, 30(3), 759–780](https://doi.org/10.1016/j.ijforecast.2013.10.002). Cite the version used for equation locations. |
| Other apparent year differences | The [FEDS 2013 record](https://www.federalreserve.gov/pubs/feds/2013/201319/201319abs.html) and 2012 Brookings paper represent versions of the same work. Valletta's WP 2012-25 bears an April 2013 revision date. The [AER record](https://doi.org/10.1257/aer.20220749) supports the March 2026 issue despite the digits in its DOI. These are not substantive discrepancies. |
| Missing context | In the paper itself, cite Ochsen and Ahn alongside D, and Kharroubi and Kohlscheen alongside the credit exercise. Ahn already appears in the project's supplementary prior-art note. Cite Lee's specific two-gap formulation, not just its topic. These suggestions do not modify the archived study. |

An exact match to a whole research protocol is not the test of economic originality. The search was English-led, non-exhaustive and performed with knowledge of the hypotheses. This review checks the cited mechanisms and selected bibliographic details, not every entry or dataset in the repository. It cannot certify absence of earlier variants.

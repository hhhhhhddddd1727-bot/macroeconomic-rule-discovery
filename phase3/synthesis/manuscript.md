---
title: "Interpretable Macroeconomic Forecasts Under Benchmark and Identification Stress"
subtitle: "Phase III of the Macroeconomic Rule Discovery project"
author:
  - "Macroeconomic Rule Discovery research project"
  - "Project creator and lead: Alex Chen"
date: "December 15, 2026 | Version 0.3.0"
abstract: |
  We screen economically interpretable forecasting restrictions across monetary, structural, external and fiscal domains. We carry forward the prior study's negative results by locking candidate-specific signs, economically relevant comparators and reserve samples before scoring. The main methodological result is that some apparent improvements can be explained by a change of nuisance-parameter coordinates, by refitting controls, or by concentration across countries and episodes. Only a fiscal stock-flow predictor reached the reserved evaluation; it lost to robust autoregression in both panels despite beating zero. No candidate met the scientific acceptance criteria.
fontsize: 11pt
geometry: margin=1.00in
colorlinks: true
linkcolor: MidnightBlue
urlcolor: MidnightBlue
---

# Introduction

A macroeconomic rule earns confidence by surviving strong opportunities to fail. Taylor's (1993) original contribution is a transparent representation of policy behavior, not a universal standard of forecasting. We borrow the discipline of giving a relationship a simple equation and a plausible mechanism. For this study, the primary question is whether a narrowly stated relationship improves a specified forecast on appropriately separate data. The answer is not inferred from regression fit alone.

The [earlier study and independent audit](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/releases/tag/audit-v0.2.0) established scoped mathematical and numerical reproducibility, but none of its proposed forecasts cleared the acceptance gate. We pursued new outcomes instead of adjusting rejected specifications. The development sample determines whether a proposal is eligible for a reserved test. A failed proposal does not receive another attempt on reserve data. Local locks are recorded with dates and hashes; none constitutes external preregistration. An independent validation layer pre-specified synchronized calendar blocks and explicit controls for the number of candidates promoted. An insufficient number of nearly independent periods limits confirmation regardless of observation count.

# Data, design and benchmarks

The historical sources include primary BLS, FHFA and Freddie Mac releases distributed through FRED; Penn World Table 11.0 (PWT); the World Bank's World Development Indicators (WDI); the New York Fed reference-rate API, the IMF World Economic Outlook, and the U.S. Energy Information Administration (EIA). Source registries specify release or retrieval dates, series, units, venue/calendar rules, and missing-data policies. Payload hashes are recorded separately from archive hashes. Provider files are not redistributed. The panel studies use revised observations, not reconstructed release vintages. Where market observations have known release schedules, the information clock is stated and any subsequent revisions remain a limitation.

The primary screen uses mean absolute error (MAE) against multiple benchmarks on identical available rows. Benchmarks include persistence, averages, and relevant simple parametric models. A matched ablation holds the information set roughly fixed and removes the new component. A stronger benchmark can independently veto a positive matched-model gain. Candidate-specific gates also require signs or other economically meaningful restrictions, and use regime stability or inference where pre-specified. Exact windows, weights and estimators differ by question; no cross-domain pooling of loss levels is performed.

# First discovery cycle

## Mortgage costs and tenant-rent inflation

We tested whether housing purchase affordability predicts future rent inflation beyond lagged rent, general inflation and a mortgage payment index. For annual mortgage quote \(i_t\) in percent, the 30-year monthly payment per hypothetical dollar is
\[
 F(i_t)=\frac{i_t/1200}{1-(1+i_t/1200)^{-360}}.
\]
Let \(g_t\) be lagged house-price growth relative to lagged rent growth and \(d_t\) be lagged payment growth. With \(x_+=\max(x,0)\), A1 adds \((g_t+d_t)_+-(g_t)_+-(d_t)_+\) and A2 separately adds \(\min((g_t)_+,(d_t)_+)\) to a matched model that already includes the separate positive parts. The four-quarter outcome is the log change in primary-residence rent. Quarterly origin features were release-lagged by a conservatively chosen reference-date mask, not actual historical vintage reconstruction. The practical macro benchmark used recent rent growth, inflation and payment growth.

In 72 U.S. development origins, the macro benchmark achieved 0.4882 log pp MAE. A1 achieved 0.6040, A2 0.5874, and the matched model 0.6038. A2's 2.72% gain against the matched model did not protect it from a 20.3% error increase against the stronger benchmark. Its apparent improvement also concentrated in rows where the interaction was inactive. Both frozen gates failed. The more recent U.S. evaluation was not scored. A1 tests the offset when the two changes have opposite signs, rather than independent confirmation of simultaneous pressure.

## Productivity, employment composition and capital

For real output \(Y\), persons engaged \(E\), capital stock \(N\) and capital services \(S\), let \(p\) and \(e\) denote annualized three-year log growth of output per worker and employment. An apparent productivity gain can coincide with falling employment. The B1 design adds
\[
 W(p,e)=\min(p_+,(-e)_+)
\]
to a model already containing \(p_+,e_+,(p+e)_+\), levels and trend controls. B2 adds the growth of capital services minus capital stock at fixed stock growth. It tests an incremental capital-services term, not a new decomposition of productivity.

On 1,121 common development origins across 105 economies, B1 achieved 2.4277 annualized log pp MAE versus 2.5069 for the strongest candidate comparator. Its 3.16% gain nevertheless failed the directional gate: \(+1.029\), not the predicted negative coefficient. B2 scored 2.5232 and its sign was also opposite to the prediction. A stronger post-screen robust fit achieved lower errors than the original least-squares fit, but did not fix B1's sign. Gains were concentrated: 101 rows from 20 incomplete-history economies accounted for about 76% of the pooled gain. In a post-hoc check motivated by the largest contributors, 20 transition economies contributed about 97% of net improvement; outside that group the gain was about 0.0026 log pp. This is a reason to distrust extrapolation, not an independent test or a license to change the locked protocol.

The coordinator separately tested C01. Let \(K_t\) be past annualized growth of real capital stock per worker and \(D_t=(-K_t)_+\). The forecast for three-year annualized labor productivity contains productivity history, employment growth, a PPP income gap, \(K_t\), and optionally \(D_t\). On 789 development origins, the country-balanced MAE was 2.7922 for the candidate, against 2.7884 for the same model without the extra hinge. The hinge sign was opposite to the directional hypothesis. No reserve outcomes were scored. The PWT branches harmonized geographic exclusions before B1/B2 numeric analysis and did not score recent held-out outcomes.

## External shocks and price or expenditure composition

Theory track T1 tested whether an adverse terms-of-trade movement predicts a larger fall in future fixed-investment growth relative to consumption when past investment intensity was high. Although its fitted interaction was negative, its development MAE was 12.3585 pp against 11.9706 for the matched model and 10.0482 for a fixed training median. Results were based on 290 country-years in a short historical window and were sensitive to the crisis phase; reserve data were not read by the model.

The coordinator's C02 tested a related-but-distinct accounting-price question. Let \(Y_t=\pi^{CPI}_t-\pi^{GDPD}_t\), \(E_t\) be the bounded annual change in local currency per USD, and let \(M_t\) and \(X_t\) be lagged import and export shares. We predict \(Y_{t+1}\) using controls and the constrained interaction \(E_t(M_t-X_t)\). We compare against import-only slope, unrestricted import and export slopes, macro controls, and no price wedge. The latter is not price-level persistence; it means equal CPI and GDP-deflator inflation in the forecast year.

Country-balanced Huber fits preserve the original target and use the same rows for every competitor. On 1,374 development origins in 107 economies, the candidate's MAE was 3.7649 pp versus 3.7572 for control-only and 3.7581 for no wedge. The candidate's net coefficient was positive but the forecast did not improve against either required control. WDI exchange rates are not trade-weighted market rates; broad imports and exports are imperfect price-index weights. No causation or participant-level behavioral response is identified.

![First-cycle errors relative to the strongest eligible comparison. Negative values favor the new candidate but do not override sign or robustness restrictions.](synthesis/figures/cycle1_benchmark_gap.png){width=95%}

# Second discovery cycle

## Overnight secured funding versus effective federal funds

A3 and A4 switch from quarterly housing to the daily premium \(S=\mathrm{SOFR}-\mathrm{EFFR}\), in basis points, over two reference-date observations. The clock is 16:00 Eastern on the next common business date after the origin, approximately one business date before the target is observed in the market. The information mask uses reported values through the origin and the normal revision window. It is not a certified first-release archive. The New York Fed benchmark rates are volume-weighted medians of related or partially nested market segments, so their differences are not weighted-average decompositions or independent votes.

Let a lower-case variable denote a deviation from the previous 20-observation median. A3 adds \(\operatorname{median}(0,s,u)\) where \(u\) is the tri-party repo minus EFFR deviation. A4 adds the product \(w v\), where \(w\) is the SOFR minus BGCR deviation and \(v\) is the deviation in \(100[1-\mathrm{BGCRvolume}/\mathrm{SOFRvolume}]\). These are identifiable as predictive regressors, not interventions in dollar funding. Strong baselines include persistence, a five-day median, and direct robust fitted models with calendar features. The fitted designs expand through the latest available label; all require the same eligible daily rows.

On 996 origins from 2020 through 2023, persistence scored 0.8765 bp MAE; A3 had 1.0998 bp and A4 1.1020 bp, against 1.1013 bp for matched controls. A3's incremental slope was negative throughout. A4's slope was mostly positive, but its forecast still lost to persistence. Both fail the frozen gates (Holm-adjusted screen p-values 1). Two observations with missing provider dispersion were identified during input eligibility; no new criteria were selected from forecast scores. The 2024–2025 reserve, which contains a SOFR calculation-method change, was not scored. An adversarial reconstruction found A3 lost against matched controls on its active rows; its small aggregate matched gain arose on inactive rows. Published volume rounding and actual holidays also limit the interpretation of very small day-to-day effects.

Reference-rate notice: The SOFR, EFFR, TGCR and BGCR reference-rate data are subject to the [Terms of Use posted at newyorkfed.org](https://www.newyorkfed.org/privacy/termsofuse). The New York Fed is not responsible for publication of those data by the Macroeconomic Rule Discovery research project, does not sanction or endorse any particular republication, and has no liability for your use.

## Same-sign fiscal stock-flow adjustments

For IMF WEO nominal fiscal-year GDP in domestic currency \(G_t\), gross debt as a percent of GDP \(d_t\), and overall balance \(b_t\) with net lending positive, define
\[
 S_t=d_t-d_{t-1}\frac{G_{t-1}}{G_t}+b_t,\qquad
 m_t=\operatorname{median}(0,S_t,S_{t-1}),\qquad
 \widehat S_{t+1}=\gamma m_t .
\]
The fiscal residual \(S_t\) is debt growth not explained by reported borrowing after expressing both quantities at current-year scale. It is not a measure of misconduct or debt sustainability: valuations, asset transactions, recording adjustments and coverage changes can all enter it. The same-sign median rule retains the smaller magnitude of two agreeing observations and otherwise predicts zero. For nonzero \(m_t\), absolute loss is \(|m_t|\,|S_{t+1}/m_t-\gamma|\). A through-origin least-absolute-deviations estimate is therefore a weighted median of the ratios \(S_{t+1}/m_t\); zero-signal rows contribute a constant to the objective. The Lean suite verifies the accounting rearrangement, the absolute-loss identity and the bound on shrinkage without authenticating the WEO inputs. This is accounting plus a forecasting hypothesis, not empirical verification by theorem prover.

In development, the rule estimated \(\gamma=0.87389\) and scored 4.96412 GDP percentage points MAE on 1,147 rows across 133 economies, against 5.02204 for the unscaled same-sign rule, 5.42384 for zero, and 5.32554 for fitted LAD. The 1.15% improvement against the best comparator barely cleared the fixed 1% development bar. The 583-row training fit is not uniformly robust: Equatorial Guinea supplied 51.98% of the absolute predictor weight. Independently published historical fiscal tables of a different coverage showed much smaller deficits in two years of that country's series; this warrants reconciliation, but is not enough to declare the WEO numbers incorrect. No country was removed or corrected in the locked analysis.

### Reserved evaluations

Only B3 advanced to reserved testing. Before scoring, the coefficient was refit to \(0.85537\) using 1,827 eligible pre-holdout observations. The 2014–2024 time panel and its joint geographic subset were evaluated against the same seven comparators on common rows. The geographic test uses the same years as the time test and is not an independent set of global shocks. The benchmark called LAD is a fitted autoregression estimated by least absolute deviations. Values below are GDP percentage points of MAE.

| Panel | Rows | Economies | B3 | Zero | Unscaled | LAD |
|:--|--:|--:|--:|--:|--:|--:|
| Time | 1,519 | 139 | 4.3342 | 5.1933 | 4.3521 | **4.2241** |
| Time and geography | 578 | 53 | 3.6230 | 4.3313 | 3.6413 | **3.4903** |

B3 failed both original confirmation gates. Its MAE was 2.61% and 3.80% higher than LAD. It did beat zero in every holdout year in both panels, but the unscaled filter already captured about 98% and 97% of that gain. The fitted shrinkage added only 0.0180 and 0.0183 GDP pp versus the unscaled version. B3 lost to LAD even on active rows; dropping any single country or any single year did not reverse the aggregate comparison. Under the IMF's last-actual coverage flag, excluding 34 and 3 rows respectively, B3 still lost to LAD. The flag does not imply that the values were available at the historical forecast dates. In a separate development-only audit, 444 of 2,214 residuals changed by more than 0.02 GDP pp between the October 2025 and October 2026 WEO snapshots. April 2026 versus October 2026 changed 118 of those residuals by that amount. All compared snapshots postdate the audited 1980–2012 observations; this is a revision check, not a real-time forecast experiment.

For the time panel, the two-year synchronized block interval for LAD-minus-B3 MAE was \([-0.2434,0.0091]\) and the three-year interval was \([-0.2190,-0.0028]\). For the joint panel the corresponding intervals were \([-0.2891,0.0213]\) and \([-0.2863,0.0123]\). These are paired circular-block bootstrap quantiles at 0.05/3 and 1−0.05/3, not simultaneous confidence statements. The robustness overlay could not certify the result even if point estimates had favored B3: eleven years provide only three complete nonoverlapping three-year blocks, short of the frozen minimum of six. We report a reproducible rejection, not a claim that LAD dominates in every future population. Calendar release history, cross-country dependence and outlier-driven fit remain material limitations.

![Reserved fiscal performance on common rows. Lower mean absolute error is better. B3 improves substantially on zero but not on fitted LAD.](synthesis/figures/fiscal_holdouts.png){width=95%}

## Gasoline-price regional diffusion

The primary T2 protocol asked whether a price movement common to four of five U.S. petroleum districts helps forecast the next national retail gasoline price change. It required two wholesale gasoline spot prices. Only 207 of the minimum 400 required initial training rows were available; a later common design had rank 32 rather than 34, because absolute-valued wholesale-minus-retail terms were exactly redundant on the relevant fit sample. No primary model was accepted or given a reserve run. National gasoline prices incorporate regional weights, so the estimand was incremental dynamics, not an arbitrage or geographic accounting identity.

A separate, locally locked T2W sensitivity replaced wholesale gasoline prices with available upstream WTI and removed the redundant terms. It was not a repair that could validate T2. Across 781 contiguous weekly development origins, its MAE was 3.4049 cents per gallon versus 3.3990 for matched controls and 3.3759 for a simpler regional model. Its coefficient was positive on about 60% of fits, short of two thirds. A 52-week basic paired interval for candidate-minus-matched loss spanned zero. The EIA methodology break and later reserved observations were not used to salvage the result.

# When an interpretable regressor does not identify a mechanism

Let \(W^{\ast}=W(e,p)\). For all real \(p,e\),
\[
 W(p,e)+W^{\ast}=p_++e_+-(p+e)_+.
\]
Consequently, when the three positive-part terms already appear as controls, the full B1 forecast can be written with the mirror rule, the coefficient \(-\beta_W\), and shifted control slopes. The fit and predictions remain identical. The sign in the fixed, preannounced parameterization is still a legitimate rejection criterion; it is not an invariant economic mechanism. To claim employment selection rather than a mirrored hiring relation would require an external instrument, a restriction with economic support, or independent micro evidence.

Likewise \( (-K)_+=K_+-K \) when linear \(K\) is already available, and a net trade term restricts two separately meaningful interacting slopes to equal magnitudes and opposite signs. The Lean suite verifies these and the capital-services reparameterization. Nine declarations compiled with warnings treated as errors and no admitted proofs or study-added axioms. The A3, B3 and T2 proposals share a signed-agreement primitive, \(m(x,y)=\operatorname{median}(0,x,y)=[\min(x,y)]_+-[\min(-x,-y)]_+\), sometimes applied to order statistics rather than individual markets. Different applications do not make that mathematical function a new discovery. These identities clarify what our specifications can distinguish; they provide no evidence that a mechanism is empirically important.

# Independent verification and interpretation

An independent R implementation, separate from the Python code, reconstructs the prespecified development forecasts of several candidates from original retained provider snapshots. It reports matching keys, numerical tolerances, and known algorithmic differences. For A1/A2, 576 forecasts agree to about \(2.30\times10^{-13}\) judged in their forecast units. For C02, 9,618 forecasts agree within \(6.61\times10^{-8}\) pp with a separate numerical optimizer. These are comparisons of forecast cells, not additional independent economic observations. Across the principal models, independent comparisons covered 58,270 numerical forecasts (41,494 development and 16,776 reserved). The separate T2W sensitivity added 5,467 matched forecasts. For B3, the independent R and Python implementations agreed for all 16,776 reserved forecasts within \(6.68\times10^{-13}\) GDP pp. Agreement establishes computational reproducibility within the protocol, not predictive success.

The scientific red team separates the direct contribution of a fitted term from the changes to other terms induced by re-estimation. A2's improvement relative to the matched model was about 93% concentrated in inactive observations. For B1, setting the original extra term to zero produced MAE 2.6019, while setting the mirror term to zero produced 2.4706 despite identical full fits. Neither choice isolates a structural intervention. The scientific interpretation depends on design, not just the existence of a fitted association.

The cross-country analyses share provider histories, aggregate shocks, and sometimes predictors. A calendar-block stress keeps countries synchronized rather than sampling country observations as independent. Three-year targets overlap in adjacent origins. Revised histories and selectively available international data do not establish a deployable real-time forecasting rule. Independent verification means separate implementations and assignments by AI agents; it is not external human peer review.

# Prior art and the claim to originality

Established work covers growth accumulation and catch-up, exchange-rate pass-through and trade exposure, balance-sheet effects on funding, and investment's response to terms of trade. Specific functional restrictions tested here are distinguishable from many existing specifications, but algebraic equivalence, sparse eras and benchmark failures do not support priority for a new mechanism. References and candidate-specific searches are listed in the supporting records. The signed-agreement operator is an existing mathematical construction called minmod ([Huynh, 1991, section 2](https://ntrs.nasa.gov/api/citations/19910011517/downloads/19910011517.pdf)). Weighted-median LAD is standard ([Koenker, 2005, equation 1.5](https://assets.cambridge.org/97805216/08275/excerpt/9780521608275_excerpt.pdf)). In fiscal economics, von Hagen and Wolff (2006) studied stock-flow-adjustment persistence, Weber (2012) uses the accounting identity, and Jaramillo et al. (2016) explicitly consider using historical averages to project such adjustments. The study tests a tightly specified scaled two-observation rule with common benchmarks and separate evaluation, not the invention of persistence, the estimator, or the transformation. Our searches found no exact duplicate of the screened restriction; they do not establish worldwide priority.

# Conclusion and backlog

None of the twelve registered specifications validated as a new macroeconomic rule. B3 cleared exploration, but the incremental benefit over its unscaled form was small and it lost to the stronger fitted comparator in both reserved panels. Its improvement over zero is a benchmark-dependent result, not evidence of a new general law. Failed candidates and unopened reserves are part of the deliverable.

Prospective follow-up should fix publication-date input snapshots and benchmark fallbacks, use genuinely later economic episodes, and test a measurable effect that competing mechanisms cannot produce by mere reparameterization. Candidate-specific opportunities and practical data requirements are listed in the backlog. No holdout is unlocked merely because a statistically favorable result appeared in discovery.

# Selected references

1. Taylor, J. B. (1993). [Discretion versus policy rules in practice](https://web.stanford.edu/~johntayl/Papers/Discretion.PDF).
2. Kumar, S., and R. R. Russell (2002). [Technological change, technological catch-up, and capital deepening](https://www.aeaweb.org/articles?id=10.1257%2F00028280260136381).
3. Feenstra, R. C., R. Inklaar, and M. P. Timmer (2015). The next generation of the Penn World Table. [Groningen Growth and Development Centre, PWT 11.0](https://www.rug.nl/ggdc/productivity/pwt/).
4. Forbes, K., I. Hjortsoe, and T. Nenova (2017). [Explaining differences in exchange rate pass-through](https://www.bankofengland.co.uk/-/media/boe/files/external-mpc-discussion-paper/2017/explaining-differences-in-exchange-rate-pass-through.pdf). Bank of England Discussion Paper 50.
5. [Global value chains and the transmission of exchange rate shocks to consumer prices](https://publications.banque-france.fr/en/global-value-chains-and-transmission-exchange-rate-shocks-consumer-prices). Banque de France Working Paper 797.
6. [World Development Indicators](https://databank.worldbank.org/source/world-development-indicators). World Bank. Individual variables and provenance are in the data directory.
7. [Reference-rate publication and revision procedures](https://www.newyorkfed.org/markets/reference-rates/additional-information-about-reference-rates). Federal Reserve Bank of New York.

8. von Hagen, J., and G. B. Wolff (2006). [What do deficits tell us about debt? Empirical evidence on creative accounting with fiscal rules in the EU](https://doi.org/10.1016/j.jbankfin.2006.05.011).
9. Weber, A. (2012). [Stock-flow adjustments and fiscal transparency: A cross-country comparison](https://www.imf.org/external/pubs/ft/wp/2012/wp1239.pdf). IMF Working Paper 12/39.
10. Jaramillo, L., C. Mulas-Granados, and E. Kimani (2016). [The blind side of public debt spikes](https://www.imf.org/-/media/websites/imf/imported-full-text-pdf/external/pubs/ft/wp/2016/_wp16202.pdf). IMF Working Paper 16/202.
11. [World Economic Outlook: Frequently Asked Questions](https://data.imf.org/en/Datasets/WEO/Frequently-Asked-Questions). International Monetary Fund.
12. [Weekly retail gasoline and diesel prices](https://www.eia.gov/dnav/pet/pet_pri_gnd_dcus_nus_w.htm). U.S. Energy Information Administration.

# Research contributions and disclosure

Alex Chen conceived and led the research project. The research project is credited for the manuscript. Six separately tasked GPT-6.3 Astra Max agents independently worked on theory and originality, data engineering, monetary discovery, structural discovery, econometrics and validation, and adversarial review. A lead AI coordinator ran two additional development screens and the focused Lean checks, then integrated and typeset the results. The logs and code record the actual executed work. No human review, causal identification or formal external preregistration is claimed.

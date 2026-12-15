# What could be new about these forecasting rules?

*Literature review and originality assessment · 15 December 2026*

The strongest research question is whether **a rise in new unemployment claims matters more when the preceding ratio of continuing to new claims has risen**. Compare two otherwise identical forecasts. Give one the separate signals for new claims and earlier pressure, and let the other change the weight on new claims according to the earlier signal. Only their difference in forecast error can establish whether that extra term earns its place. The other candidates ask parallel questions about unfinished homes and countries’ reserve buffers.

## What the Taylor analogy does and does not mean

[Taylor (1993), equation 1 and figure 1][Taylor1993] proposed a benchmark for where the U.S. federal funds rate **should** be. With inflation π measured over the previous four quarters and y the percentage deviation of real GDP from trend, it is

    i = 2 + π + 0.5(π − 2) + 0.5y.

At two percent inflation and zero output gap, the prescription is four percent. Holding output fixed, a one-point rise in inflation raises the nominal recommendation by 1.5 points, hence the implied real rate by half a point. [Taylor’s retrospective (1998), p. 12][Taylor1998] describes drawing on earlier policy-rule simulations across models, including his own. He chose simple equal response weights rather than estimating the equation by regression. The original article then compared the rule with actual policy in 1987–92. That comparison was neither a future forecast test nor proof of an optimal law.

The rules here borrow the form: a few measurable gaps, transparent signs, a number that can be checked later. They **predict outcomes**, not optimal decisions. Their fitted weights and forecast comparisons answer a different question from Taylor’s.

## Labor: does prior pressure amplify a new shock?

Neither the ratio nor the flow idea is new. [Corson and Nicholson (1988), p. 73][Corson1988] used continued claims per initial claim to study insurance coverage. [Connecticut’s labor department (2017), graphs 2–3][Connecticut2017] compared the two series using four-week averages. [Montgomery and coauthors (1998)][Montgomery1998] examined cyclical asymmetry in U.S. unemployment forecasts incorporating initial claims. [Gavin and Kliesen (2002), equation 2][Gavin2002] compared initial and continuing claims as separate predictors of monthly labor outcomes. [Braxton (2013)][Braxton2013] set a changing benchmark for initial claims using other labor flows. [Barnichon and Nekarda (2013)][Barnichon2013] used inflow and outflow rates, initial claims and vacancies to forecast unemployment. [McCracken and Cole (2025)][McCracken2025] compared claims thresholds for next-month payroll growth, a different target.

The specific question here is whether adding **x × p** to unemployment momentum, x and p improves a forecast of the six-month change in the unemployment rate. In the national version, x compares the latest four weeks’ mean initial claims with the preceding thirteen weeks. The pressure variable p compares the continued-to-initial ratio in the preceding four-week block with the ratio in the thirteen weeks before that block. Both are capped log changes. The two recent four-week blocks do not overlap; their comparison histories do. The geographic version substitutes same-season comparisons 52 weeks earlier for unadjusted state claims. That is a distinct sensitivity test, not a verbatim replication.

If the interaction coefficient is d and the coefficient on x is b, the fitted slope on x is b + d·p inside the caps. For two economies with p = +0.2 and −0.2, the predicted responses to a 0.1 increase in x differ by 0.04d percentage points, holding momentum fixed. A positive d is the proposed direction, not a result. The product is signed: two declines also give a positive product. It is not an indicator for two unusually high levels.

**Why timing matters.** With simultaneous raw levels, I × (C/I) is just C. In a linear regression, log I and log(C/I) span the same predictors as log I and log C if observations and transformations coincide. Separating recent windows and testing the product against both main effects makes a different claim. But a fall in the denominator alone can raise C/I. [Macaluso (2026)][Macaluso2026] explains that people leave benefit rolls for reasons other than finding work. The ratio is a proxy, not an observed spell length or a measured exit hazard.

**How independent are state tests?** [Fieldhouse and coauthors (2024)][Fieldhouse2024] and [Garimella, Jordà and Singh (2025), equations 1–2][Garimella2025] combine claims and other series to reconstruct historical state unemployment. That is not forecasting a subsequent six-month change. State unemployment estimates themselves [use insurance claims as inputs][BLSLAUSInputs]. The [nine census division models exclude those regressors][BLSFAQ], but [BLS benchmarks their survey estimates to national totals and revises past estimates using later observations][BLSLAUS]. Geographic checks reduce one concern without creating independent national cycles or real-time evidence. For ETA 539, [the data dictionary][DOLMap] and [reporting handbook][DOL2017] distinguish the reporting week for initial claims from the earlier reflected week for insured unemployment.

## Housing: does an older pipeline predict completions better?

Construction delays have long been modeled. [Kydland, Rupert and Sustek (2012)][Kydland2012] study how time to build changes residential investment dynamics. [Saunders and Tulip (2019), Appendix B.2][Saunders2019] use equations linking Australian approvals, starts and completions. The [Central Bank of Ireland (2026)][Ireland2026] compares forecasts of housing completions with and without an additional survey indicator. The U.S. [Census Bureau measures time between construction stages][CensusTime].

The proposed refinement replaces the total single-family units under construction U with M = max(U − S, 0), subtracting **one quarter’s actual flow of starts** S from the quarter-end stock. Its contribution is the comparison with total U under the same trailing conversion formula and against a direct lagged-completions/starts model. This is not a direct observation of the age distribution. Suppose 100 units start this quarter and 20 of them also finish. Subtracting 100 from unfinished units removes 20 more than the remaining new cohort. Even without abandonment, M can understate genuinely older units. [Project abandonment][CensusRelationships] and [separate adjustments and revisions][CensusSOC] add further reasons to call it a proxy.

## External accounts: do deficits close faster with little reserve cover?

[Milesi-Ferretti and Razin (1998)][Milesi1998] already used current-account balances and reserve cover measured in months of imports to study sharp reversals. [Edwards (2004)][Edwards2004] included lagged deficits and net international reserves relative to GDP in a reversal-probability equation. [Liesenfeld, Moura and Richard (2009)][Liesenfeld2009] modeled persistence and country differences in reversal risk. The [IMF (2011)][IMF2011] treats three months of prospective imports as a familiar convention, not an empirically universal boundary.

This test predicts the **signed change** in the current-account balance as a share of GDP next year, not a binary crisis. Let A be [the current balance as a percent of GDP][WBCA], D = max(−A, 0), M = [reported months of reserve cover][WBRes] and R = max(1 − M/3, 0). The proposed term D·R is zero for surpluses and for cover of at least three months. A 6%-of-GDP deficit with two months’ cover gives D·R = 2; that is an input, not the forecast. The matched baseline already includes the deficit, the reserve shortfall and the gap from the prior five-year median. Gross WDI reserves include monetary gold, and the import denominator uses reported imports rather than projected needs. Imports also enter the current account. A common shock to imports can therefore affect both series without demonstrating a causal effect of reserve depletion.

## Defensible originality statement

The sources reviewed establish the underlying ingredients and related forecasting approaches. We did not locate a source that used the exact timing, transformations, interaction or stock substitution, target and matched forecast comparisons specified here. That statement describes the search, not priority. The contribution to evaluate is the transparent comparison with a simpler model, including any failures. A smaller historical error would support a conditional forecasting claim in the tested samples. It would not prove causality, universal validity, novelty, or a policy recommendation.

See [search scope and limitations](search_log.md) and [annotated bibliography](sources.md). The [BibTeX file](references.bib) uses the same source keys.

[Taylor1993]: https://web.stanford.edu/~johntayl/Papers/Discretion.PDF
[Taylor1998]: https://web.stanford.edu/~johntayl/Onlinepaperscombinedbyyear/1998/Applying_Academic_Research_on_Monetary_Policy_Rules-An_Exercise_in_Translational_Economics-The_Harry_%20G.Johnson_Lecture.pdf#page=14
[Corson1988]: https://oui.doleta.gov/dmstree/op/op88/op_03-88.pdf#page=90
[Connecticut2017]: https://www1.ctdol.state.ct.us/lmi/pubs/ConditionsandOutlook2016to2018.pdf#page=7
[Montgomery1998]: https://doi.org/10.1080/01621459.1998.10473696
[Gavin2002]: https://fraser.stlouisfed.org/files/docs/publications/frbslreview/rev_stls_2002_v84_no3.pdf#page=22
[Braxton2013]: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2307705
[Barnichon2013]: https://www.federalreserve.gov/pubs/feds/2013/201319/index.html
[Fieldhouse2024]: https://www.brookings.edu/wp-content/uploads/2024/11/16937-BPEA-BPEA-SP24_WEB-Fieldhouse-et-al.pdf
[Garimella2025]: https://www.frbsf.org/wp-content/uploads/wp2025-31.pdf#page=8
[McCracken2025]: https://www.stlouisfed.org/on-the-economy/2025/mar/are-continued-jobless-claims-useful-gauge-labor-market-conditions
[Macaluso2026]: https://www.richmondfed.org/publications/research/economic_brief/2026/eb_26-24
[Kydland2012]: https://www.nber.org/papers/w18432
[Saunders2019]: https://www.rba.gov.au/publications/rdp/2019/2019-01/appendix-b.html
[Ireland2026]: https://www.centralbank.ie/publication/quarterly-bulletins/quarterly-bulletin-q1-2026
[Milesi1998]: https://www.nber.org/system/files/working_papers/w6620/w6620.pdf
[Edwards2004]: https://www.imf.org/external/pubs/ft/staffp/2003/00-00/e.pdf
[Liesenfeld2009]: https://www.econstor.eu/bitstream/10419/27739/1/60768688X.PDF
[IMF2011]: https://www.imf.org/external/np/pp/eng/2011/021411b.pdf
[BLSLAUS]: https://www.bls.gov/opub/hom/lau/calculation.htm
[BLSFAQ]: https://www.bls.gov/lau/laufaq.htm#Q19
[BLSLAUSInputs]: https://www.bls.gov/lau/laumthd.htm
[DOL2017]: https://www.dol.gov/sites/dolgov/files/ETA/handbooks/2017/ETHand401_5th.pdf#page=41
[DOLMap]: https://oui.doleta.gov/dmstree/handbooks/402/402_4/4024c6/4024c6.pdf#page=41
[CensusTime]: https://www.census.gov/construction/nrc/data/time.html
[CensusRelationships]: https://www.census.gov/construction/pdf/nrc_relationships.pdf
[CensusSOC]: https://www.census.gov/construction/soc/methodology.html
[WBCA]: https://databank.worldbank.org/metadataglossary/world-development-indicators/series/BN.CAB.XOKA.GD.ZS
[WBRes]: https://databank.worldbank.org/metadataglossary/world-development-indicators/series/FI.RES.TOTL.MO

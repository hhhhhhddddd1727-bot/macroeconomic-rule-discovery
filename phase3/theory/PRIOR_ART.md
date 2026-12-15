# Phase III | Prior art and competing explanations

**Question.** Which part of each proposal is already familiar, and what could the new comparison actually establish? The distinct unit of evidence is the *forecast restriction against a named comparator*, not the invention of a macroeconomic mechanism. This is a targeted AI literature assessment, not external human review. See the [search record](SEARCH_LOG.md) for its limits. The assessment deliberately does not use terminal scores.

## How the earlier negative results changed the questions

The v0.2.0 [registry](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/blob/v0.2.0/experiments/hypotheses.csv), [follow-up](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/tree/v0.2.0/followup) and [audit](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/tree/audit-v0.2.0/verification/v0.2.0) were reviewed before framing this branch.

* H1 lost to matched pipeline information. An attractive decomposition can be redundant once the underlying stock or price components enter separately.
* H2–H6 span revised claims data, release vintages, states, divisions and payrolls. Small retrospective gains did not establish operational or spatial transfer. A revised annual archive is not an as-of data feed.
* H7–H8 did not justify the reserve and credit interactions. Re-estimation can shift forecasts even on observations where a new interaction is zero. T1 reports active and inactive comparisons separately.
* The temporary layoff, carryover, transition and duration tests A–D warn against reading weak-benchmark wins, reversed signs or a post-crisis subsample as a discovery. No duration-share equation was tuned here. A positive result on a different outcome would not retroactively repair those failures.

## A1–A2: tenure substitution and rent inflation

[Dias & Duarte (2019), IFDP 1248](https://doi.org/10.17016/IFDP.2019.1248) report higher rents, less vacancy and lower homeownership following tightening. [De Stefani (2025), IMF WP/25/90](https://www.imf.org/-/media/files/publications/wp/2025/english/wpiea2025090-print-pdf.pdf) studies mortgage underwriting constraints using property-level information, not a national index hinge. [Lansing, Oliveira & Shapiro (2022)](https://www.frbsf.org/research-and-insights/publications/economic-letter/2022/02/will-rising-rents-push-up-future-inflation/) already use house prices and asking rents to predict CPI rent inflation. [Liu & Pepper (2023)](https://www.frbsf.org/research-and-insights/publications/economic-letter/can-monetary-policy-tame-rent-inflation/) estimate eventual **lower** PCE rent inflation after tightening. Different targets, shocks and horizons allow short- and medium-run channels to differ.

Write x⁺=max(x,0), g for home-price growth relative to tenant rent, f for fixed-payment factor growth. A1 tests (g+f)⁺−g⁺−f⁺ on top of separate positive parts. This is nonpositive and measures offsetting moves only. A2 instead tests min(g⁺,f⁺), the smaller simultaneous positive pressure. Neither construction identifies credit rationing: index growth is not the down payment, qualifying-income threshold, market rent or full user cost of ownership. When tightening also depresses aggregate demand, more prospective renters need not produce higher measured rent inflation.

## A3–A4: overnight funding

[David-Pur, Galil, Rosenboim & Shapir (2023), discussion paper 23-10](https://www.bgu.ac.il/media/2dslzrld/2310.pdf) already study SOFR–EFFR, including month-end effects and market interventions. The [New York Fed's reference-rate methodology](https://www.newyorkfed.org/markets/reference-rates/additional-information-about-reference-rates) gives TGCR ⊂ BGCR ⊂ SOFR for the underlying transaction sets. All three are rounded, volume-weighted medians. A common shift in two of these rates is not corroboration by independent markets, and a difference of medians is not the price on the residual volume.

A3 examines the signed common component of deviations of two secured–unsecured spreads from their own trailing medians. It uses the established minmod operator (see B3). A4 adds the product of an unusual SOFR–BGCR spread and an unusual non-BGCR share of published SOFR volume. It is not a measure of untreated bilateral turnover. The [November 25, 2024 methodology change](https://www.newyorkfed.org/markets/opolicy/operating_policy_241125) altered inclusion and trimming in the delivery-versus-payment segment but not TGCR or BGCR. Calendar effects, transactions entering the sample and policy intervention are confounds. A claim of persistent liquidity stress requires more than the price of a nested basket tomorrow.

## B1–B2 and C01: employment, capital and output per worker

* **B1.** [Gordon & Sayed (2022), NBER WP 30267](https://www.nber.org/system/files/working_papers/w30267/w30267.pdf) link unusually large layoffs to weaker subsequent productivity growth during rehiring. [Lazear, Shaw & Stanton (2013), NBER WP 19328, abstract](https://www.nber.org/papers/w19328) point to effort rather than just workforce selection in one firm. National output per worker does not identify either channel; hours per worker and measurement error at the shared endpoint can matter.
* **B2.** The [OECD productivity methods note, pp. 5 and 8](https://www.oecd.org/content/dam/oecd/en/data/methods/OECD-Productivity-Statistics-Methodological-note.pdf) already decomposes capital-input growth into stock and composition. [PWT 9.1 methodology](https://www.rug.nl/ggdc/docs/pwt91_whatsnew.pdf) explains the distinction between services RKNA and stock RNNA, useful historical background for the 11.0 variables. PWT net stock need not be the OECD's productive-stock index. With stock growth n in the regressors, adding s−n instead of services growth s changes no linear predictions: αn+β(s−n)=(α−β)n+βs. The test is incremental predictive information in measured services, not pure identification of quality.
* **C01.** Capital dilution under changing employment or population is established; see the demographic mechanism in [Ashraf, Lester & Weil (2008), discussion of output per worker](https://pmc.ncbi.nlm.nih.gov/articles/PMC3860117/). The disputed restriction is an *additional* slope when capital per worker shrinks, conditional on the ordinary deepening slope and growth history. Concavity does not imply a kink at zero, and temporary declines in measured capital per worker could reverse as investment catches up.

**An exact interpretation check for B1.** For recent worker-productivity growth p and employment growth e, let W(p,e)=min(p⁺,(−e)⁺). If p and e agree in sign both W terms are zero. For opposite signs only one W is nonzero, equal to the smaller absolute change. Therefore

$$
W(p,e)+W(e,p)=p^+ + e^+ -(p+e)^+.
$$

The right side is already spanned by the B1 control vector. Substituting W(e,p) for W(p,e) leaves fitted predictions invariant after adjusting existing coefficients and negating the new coefficient. The extra regressor tests *asymmetry* between opposing quadrants, not the existence of a standalone staffing effect. A1's statistic is the negative of this symmetric sum on different variables.

## B3: repeated fiscal reconciliation gaps

See the [focused review](B3_ORIGINALITY.md). Historical averages, nonzero country locations, zero baselines, minmod and weighted median estimation all have precedents. A repeat-sign component could reflect either stable country-specific fiscal accounting or genuine dynamics. The closest contribution is a transparent test of one constrained forecast, not evidence of a universal debt law.

## C02 and T1: exchange rates, prices and expenditure

[Motyovszki (2023), European Commission DP 190](https://economy-finance.ec.europa.eu/system/files/2023-07/dp190_en.pdf) distinguishes import-price effects on consumer prices from changes in value-added prices. [Bank of England External MPC Unit DP 50 (2017)](https://www.bankofengland.co.uk/-/media/boe/files/external-mpc-discussion-paper/2017/explaining-differences-in-exchange-rate-pass-through.pdf) studies variation in exchange-rate pass-through. [Di Pace, Juvenal & Petrella (2020), IMF WP/20/280](https://www.imf.org/-/media/files/publications/wp/2020/english/wpiea2020280-print-pdf.pdf) find that import and export price innovations need not be symmetric.

* **C02** imposes equal-and-opposite slope weights for depreciation interacted with import and export exposures. That is a testable restriction, not a price-index identity. With balanced trade the extra signal is necessarily zero, though import content, invoicing currency and the sector mix could still move the consumer–GDP-deflator wedge sharply.
* **T1** asks whether a deteriorating merchandise price ratio has a larger lagged association with the growth of investment relative to household spending if recent investment intensity was already high. [Monterroso & Vilán (2025), FEDS Notes](https://doi.org/10.17016/2380-7172.3837) find that investment responds more strongly than consumption to **volatility** in commodity terms of trade. This is related evidence, not T1's level-shock result. A fall in an aggregate trade-price ratio can represent weak export prices or expensive imported goods; the latter may hit households first. A high nominal investment share need not measure cancellable orders. These are reasons not to generalize its estimated coefficient.

## T2: spatial pass-through

See [the gasoline report](gasoline/README.md). Regional gasoline transmission and spatial forecasting predate this project. T2 applies minmod to two regional order statistics. A strict data failure is different from finding no economic effect; a separately labeled WTI check cannot retroactively make the original test eligible.

## Classification

The common transformations are not separate discoveries merely because applied to unrelated series. A defensible contribution is the reproducible confrontation of each specific restriction with a stronger, information-matched baseline and inconvenient failure conditions. An exact predecessor may still exist under different notation or outside the search. No priority, policy efficacy or causal identification follows from the review.

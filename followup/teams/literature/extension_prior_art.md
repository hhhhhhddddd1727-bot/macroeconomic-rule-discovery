# Unemployment forecasting after v0.1.1: a prior-art and falsification note

**Scope:** Literature and feasibility only. No new holdout results inspected or reported. This note is separate from the public release. It is neither preregistration nor evidence that either model has passed a test.

## A low-dimensional alternative to claims: the duration carryover gap

Ask whether unusually many people appear in the longest reported unemployment spells relative to the pool that could have reached that point. Use monthly, seasonally adjusted U.S. household-survey counts: U = all unemployed, D = unemployed at least 15 weeks, L = unemployed at least 27 weeks, F = civilian labor force. Define u = 100U/F using the published counts, not the separately rounded headline series.

    m = u(t) − u(t−3)
    A = log[D(t) / U(t−3)]
    B = log[L(t) / D(t−3)]
    G = B − A = log[L(t)/D(t)] − log[D(t−3)/U(t−3)]
    forecast of u(t+6) − u(t) = a + b m + c A + d G

The sign conjecture is d > 0: at similar headline momentum and broad carryover, more concentration in the long tail could indicate persistent difficulty finding work. The reverse is plausible. In a recovery, a smaller inflow of newly unemployed people can raise the long-term share while unemployment falls. The direction must survive data, not follow from definitions.

**What is actually tested.** Since c A + d G = (c−d)A + d B, this is exactly the same unrestricted linear fit as using A and B. Dropping G therefore asks whether B adds information after m and A. The subtraction is an interpretation, not a new source of predictive power. A simple contemporaneous composition benchmark also matters. If the latter uses raw shares rather than logs, differences in accuracy jointly reflect functional form and timing. The historical six-month change is measured between reference months; the forecast cannot be made until month t is released.

**Synthetic cohorts, not matched people.** If durations were recorded in exact quarters, continuous survivors from one quarter ago could explain today's one-quarter tail, and continuous survivors from the old group could explain today's two-quarter tail. The actual thresholds are 15 and 27 weeks, not 13 and 26. Three calendar months can span differing numbers of survey weeks. Current and lagged observations are not linked individuals. Search histories, re-entry, independent seasonal adjustment and sampling error also matter. Neither ratio estimates an identified probability; do not force it into [0,1]. Under perfect timing and identical persistence across groups, the gap would be zero in that stylized accounting model. This supplies an intuition, not proof of the forecast.

**Frozen discovery criterion.** Use the separate discovery protocol, not this memo, for fitting and dates. A nonpositive d or a relative mean absolute error gain below 1% against the model that omits G fails the internal screen. Separately disclose the comparisons with no change, drift, an AR benchmark, aggregate slack and raw duration shares. A screen win alone would not establish practical superiority. Adjacent six-month changes overlap. Blocks aligned over time preserve part of that dependence, not a large number of independent recessions. A chosen winner needs a new, genuinely withheld evaluation; this protocol is not changed by the literature search.

## Closest prior work

1. **Closest to the timing.** Robert G. Valletta, [House Lock and Structural Unemployment](https://www.frbsf.org/wp-content/uploads/wp12-25bk.pdf#page=33), Federal Reserve Bank of San Francisco WP 2012-25, revised April 2013, appendix pp. 30–31. Equation A1 formalizes continuation using grouped-duration stocks. His fourth interval compares 27–39 weeks now with 13–26 weeks three months earlier. He uses disjoint bins to estimate expected completed duration. The proposed screen instead compares nested tails for a future unemployment-rate change. Three-month aging is not a new concept.
2. **Closest to data and forecast objective.** Hie Joo Ahn, [Heterogeneity and Unemployment Dynamics](https://escholarship.org/content/qt4vn986sx/qt4vn986sx.pdf), UC San Diego, 2015 dissertation, ch. 3, §§3.2.2–3.2.3 and footnote 14. The forecasting exercise uses vintage data for multiple duration categories and CPS microdata for exit rates, comparing richer autoregressive and factor models. The idea of forecasting unemployment from duration categories is established.
3. **Earlier forecast comparison.** Hoyt Bleakley, Ann E. Ferris and Jeffrey C. Fuhrer, [New Data on Worker Flows During Business Cycles](https://www.bostonfed.org/-/media/Documents/neer/neer499c.pdf#page=20), New England Economic Review, July/August 1999, pp. 67–68, figure 13 and footnote 22. A dynamic forecast augments Okun's law with duration and the share of exits going to nonparticipation. Unlike the proposed ratios, those measures use destination-specific flows.
4. **Heterogeneous exits.** Andreas Hornstein, [Accounting for Unemployment: The Long and Short of It](https://fraser.stlouisfed.org/files/docs/historical/frbrich/wp/frbrich_wp12-7.pdf), Richmond Fed WP 12-07, uses four duration bins to assess homogeneous versus heterogeneous exits. Katarína Borovičková and Claudia Macaluso, [The Ins and Outs of Long-Term Unemployment](https://www.richmondfed.org/publications/research/economic_brief/2026/eb_26-25), Richmond Fed Economic Brief 26-25, compare actual outflows by spell length and distinguish selection from duration dependence. Neither identification is available from a simple tail ratio.
5. **Why not just use flow rates or JOLTS?** [Barnichon and Nekarda](https://www.federalreserve.gov/pubs/feds/2013/201319/index.html), FEDS 2013-19, already forecast U.S. unemployment using two- and three-state labor transitions and leading indicators. [Chicago Fed CHURN](https://www.chicagofed.org/publications/chicago-fed-letter/2025/506) uses JOLTS hiring and layoff rates among its inputs. Neither flow data nor combining hires and separations is in itself a novelty claim.

## Companion mechanism: expected recall

An alternative augments aggregate momentum and a trailing unemployment gap with Δ₃v, where v is the share of the labor force unemployed on temporary layoff. If m = Δ₃v + Δ₃(u−v), then b m + d Δ₃v = (b+d)Δ₃v + b Δ₃(u−v). The parameter d is a **difference in slopes**. A negative d need not imply that the total coefficient on temporary-layoff momentum is negative. A difference of less than zero predicts weaker subsequent unemployment changes when temporary layoffs explain more of the same aggregate increase.

- [BLS definitions](https://www.bls.gov/cps/definitions.htm) distinguish expected recall from active search. A temporary-layoff count is a stock, not the number of workers dismissed during a month.
- Robert E. Hall and Marianna Kudlyak, [The Unemployed with Jobs and without Jobs](https://www.frbsf.org/wp-content/uploads/wp2021-17.pdf), distinguish expected recall from jobless unemployment and examine their different dynamics.
- Mark Gertler, Christopher Huckfeldt and Antonella Trigari, [Temporary Layoffs, Loss-of-Recall, and Cyclical Unemployment Dynamics](https://doi.org/10.1257/aer.20220749), American Economic Review 116(3), 2026, emphasize that expected recall can fail in downturns. This is a reason the negative sign need not hold.
- Gabriel Chodorow-Reich and John Coglianese, [Projecting Unemployment Durations](https://www.nber.org/papers/w27566), NBER WP 27566, estimate individual transition hazards by unemployment reason, including temporary and permanent layoff. Their duration projections use an auxiliary unemployment-rate forecast; the proposed short equation instead targets the aggregate change itself.

## Feasibility and measurement

- [BLS Table A-12](https://www.bls.gov/news.release/empsit.t12.htm) reports the duration groups and warns that independent seasonal adjustment can prevent exact reconciliation with A-1 totals. The [1994 CPS revision, Table 8](https://www.bls.gov/cps/revisions1994.pdf) changed duration collection. The [2011 change to the upper reporting limit](https://www.bls.gov/cps/duration.htm) did not change the published duration-bin distribution.
- Vintage series: [UEMP15OV](https://alfred.stlouisfed.org/series?seid=UEMP15OV), [UEMP27OV](https://alfred.stlouisfed.org/series?seid=UEMP27OV), [UNEMPLOY](https://alfred.stlouisfed.org/series?seid=UNEMPLOY), [CLF16OV](https://alfred.stlouisfed.org/series?seid=CLF16OV). Archival release-date menus exist for both duration series from the 1960s. That does not guarantee every requested historic observation appears in each vintage. Audit cutoffs, denominator vintages and actual release availability before claiming real-time tests. A latest-revision backtest is not a vintage replay.
- Calendar alignment, survey definitions, active search, recall status, age coverage and seasonal adjustment need separate checks before any geographic transfer. A ratio with different duration boundaries is an adaptation, not an exact replication.

## Search limits and permissible claim

Targeted searches combined forecasting unemployment with flows, duration distributions, continuation probabilities, synthetic cohorts, 15/27-week thresholds, JOLTS hiring and layoffs, temporary layoff, recall, and nonparticipation. Sources included central banks, BLS, NBER, research articles and a university thesis. This was not a systematic review, a search of all unpublished forecasts, or proof of global priority.

The testable contribution is narrow: **does the prespecified aggregate tail ratio add meaningful predictive accuracy to a small matched regression for a six-month change, and does that survive genuinely new evaluation?** Neither labor-market flows, the three-month aging principle, nor recall differences are new. No exact match for the joint operational specification was identified in the sources reviewed. That conclusion may change with further research.

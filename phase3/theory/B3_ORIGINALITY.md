# Fiscal stock-flow adjustments: what is new, and what would the forecast mean?

**Assessment before considering the terminal scores.** The proposed relation is a transparent **application** of a familiar sign-concordance filter and a familiar estimator to a familiar fiscal residual. I found no exact empirical predecessor in the sources examined for the complete two-lag, zero-anchored, pooled LAD specification. This is a bounded search result, not a priority claim. The accounting identity, persistence hypothesis, nonlinear operator, robust estimator and idea of forecasting adjustments from their own history all have clear precedents. Evidence of a useful new *application* would require credible predictive improvements over these alternatives; it would not establish a fiscal law. This is internal AI review, not external peer review.

## 1. What the residual measures

With gross debt D, overall net lending B (positive for a surplus) and nominal fiscal-year GDP G, the residual is

$$
S_t = 100(D_t-D_{t-1}+B_t)/G_t
= d_t - d_{t-1}(G_{t-1}/G_t) + b_t .
$$

Here lower-case d and b are ratios in percent. The plus sign follows from the balance convention. Subtracting lagged debt *ratios* without converting denominators would mechanically load nominal growth on the residual.

- [Weber (2012), IMF WP/12/39, §II, equation 1](https://www.imf.org/external/pubs/ft/wp/2012/wp1239.pdf) gives this accounting construction with the deficit sign instead of net lending. The paper documents persistent adjustments and distinguishes transactions in financial assets, revaluations, timing and other contributors. Persistence is thus a prior hypothesis, not the finding at stake.
- [IMF WEO FAQ, fiscal-year GDP and revisions](https://data.imf.org/Datasets/WEO/Frequently-Asked-Questions) explains why fiscal ratios use fiscal-year GDP rather than necessarily calendar-year GDP. Even actual observations may subsequently be revised. The three input series must be comparable by vintage, currency unit, year and government coverage; the formal identity does not verify that they are.
- [IMF Fiscal Monitor (October 2024), online annexes, p. 16 n. 2](https://www.imf.org/-/media/files/publications/fiscal-monitor/2024/october/english/onlineannexes.pdf) removes exchange-rate valuation effects from its unidentified-debt measure. B3 does **not** remove them. Unidentified debt in that narrower sense, hidden borrowing and fiscal misconduct are not the target. Sovereign debt sustainability additionally requires future primary balances, interest, growth, liquidity and institutions.

## 2. Closest empirical work

| Evidence | Overlap | What this comparison does not establish |
|---|---|---|
| [Jaramillo, Mulas-Granados & Kimani (2016), IMF WP/16/202, pp. 18–20, figs. 12–14](https://www.imf.org/-/media/websites/imf/imported-full-text-pdf/external/pubs/ft/wp/2016/_wp16202.pdf) | Documents forecast errors and illustrates using historical average SFAs in European debt trajectories. This is a close applied precursor to using national histories. | A historical-average scenario is not the B3 one-step median rule or a head-to-head evaluation of it. |
| [IMF (2023), Selected Issues 2023/058, Mali, scenario analysis](https://www.imf.org/-/media/files/publications/selected-issues-papers/2023/english/sipea2023058.pdf) | Compares a zero-SFA baseline with historical-average and adverse scenarios. Zero is an economically consequential benchmark, not automatically a straw man. | A country-specific stress scenario does not demonstrate cross-country forecast performance. |
| [Buettner, Strifler & Kangasrääsiö (2026), §§5–6 and appendices, Journal of Economics and Statistics 246, 587–634](https://doi.org/10.1515/jbnst-2026-0001) | Examines country means, autocorrelation and one-lag vector dynamics. Means differ from zero for some countries; autocorrelation evidence for SFAs is generally limited. | Stable national locations and heterogeneous fiscal institutions can reward a short-memory signal even absent true time dependence. European evidence need not transfer to the world panel. |

A practical next comparison is the expanding **country-specific** median and mean based on information available at the origin, with no ex-post full-panel centering. The three-year controls in B3 are not the same thing. Require a country-centered or blocked, within-economy time-order placebo to distinguish known fiscal heterogeneity from new information in the sequence. Any such diagnostic outside the locked list is additional evidence only, not a replacement success gate.

## 3. Exact method precedents

The unscaled signal is the median of three forecasts: zero, last observation, and next-to-last observation. It is also exactly the classical *minmod* operator:

$$
m_t=\operatorname{med}(0,S_t,S_{t-1})=
\tfrac12 (\operatorname{sgn}S_t+\operatorname{sgn}S_{t-1})\min(|S_t|,|S_{t-1}|).
$$

[Huynh (1991), NASA TM-103789, §2, definition and equation 2.4](https://ntrs.nasa.gov/api/citations/19910011517/downloads/19910011517.pdf) states this identity in interpolation. [Stock & Watson (2004), *Journal of Forecasting*, simple combinations](https://www.princeton.edu/~mwatson/papers/Stock_Watson_JoForc_2004.pdf) use forecast medians in macroeconomics. Neither source is an SFA forecast. In this project A3 and T2 also apply this statistic, to different inputs. Those are not independent replications of B3.

For each nonzero m, absolute loss equals |m| times the distance from γ to the ratio of the target to m. Zero-m rows contribute constants. Minimizing their sum yields a weighted median with positive weights |m|. This is precisely through-origin least absolute deviations; compare [Koenker (2005), *Quantile Regression*, §1, equation 1.5 and discussion](https://assets.cambridge.org/97805216/08275/excerpt/9780521608275_excerpt.pdf) on the weighted ratio form after centering. B3 takes the lower weighted median in a tie. The fit is not constrained to shrink: only an observed slope in (0,1] satisfies the directional screen. Zero corresponds to γ=0; the unscaled median to γ=1. Consequently the fitted rule cannot have greater *training* absolute loss than either one; subsequent evaluation is indispensable.

## 4. Diagnostic algebra and falsification

For γ ≥ 0 write a=γ|m| and u=sign(m)S at the next target. The absolute-error improvement against zero is

$$
|S|-|S-\gamma m|=2\min(a,\max(0,u))-a.
$$

This follows by splitting u below zero, inside [0,a] and above a, with m=0 giving zero directly. Inactive rows add no gain; the model requests an improvement of at most a regardless of how large the target ultimately becomes. A right sign can still lose if the actual move is smaller than half the prediction. Counts of concordant signs cannot replace paired losses. On a fixed evaluation row the absolute improvement from scaling versus the unscaled median is at most |1−γ||m|, by the reverse triangle inequality. A small departure from unity must clear an economically meaningful hurdle, not just beat zero.

**Why a prediction could work without a dynamic mechanism.** Consider a mathematical counterexample, not historical data. Every economy has a fixed type c=+1 or −1. Independently by year conditional on c, S=c with probability 0.9 and S=−c otherwise. There is no serial dependence conditional on type. The unscaled rule outputs c with probability 0.81, −c with probability 0.01 and zero with probability 0.18. Expected absolute loss is 0.81×0.2 + 0.01×1.8 + 0.18×1 = 0.36 versus 1 for zero. Merely learning a fixed national tendency is enough. A forecast knowing that type would do even better (0.2). This counterexample concerns the comparison with zero, not proof that the scaled rule beats all listed controls.

**Why a prediction could fail without disproving persistence.** A one-off reporting error ε in debt D(t), with other components fixed, enters S(t) as +100ε/G(t) and S(t+1) as −100ε/G(t+1). Adjacent residuals share a noisy stock with opposite signs. Cash-versus-accrual timing, GDP and debt-stock revisions, exchange-rate swings and perimeter reclassification can generate similar sign changes. Conversely, repeated reporting conventions can create apparent recurrence. Even a strong temporal result cannot distinguish these channels from borrowing policy without additional data.

## 5. Next admissible test

Use point-in-time WEO vintages and local fiscal calendars. Record each input's country-specific actual/estimate flags and verify concordant fiscal periods, units, sector perimeter and exchange-rate treatment. Reconstruct each origin using only the archived release then available; separately score first joint actuals and a fixed later revision, identifying the contribution of revisions. Compare the frozen rule with contemporaneous implied WEO residual forecasts as well as country-location baselines. Preserve the original scores, failures and test years. Additional macro cycles are more informative than counting more countries exposed to one worldwide shock. No such vintage or prospective validation is claimed by this memo.

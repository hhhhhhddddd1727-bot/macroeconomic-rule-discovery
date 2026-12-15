# Initial estimation and model diagnostics

These are supplemental checks of the two national specifications, conducted after the forecast screen. They did not change the rules. They use the archived revised series, not first-release observations. The initial estimation windows contain 100 housing origins (1975Q1–1999Q4) and 379 labor origins (January 1968–July 1999). The last fitted target in each case ends at the first evaluation origin, 2000Q1 or January 2000. Neither fit uses a forward change starting in 2000.

## Coefficients and uncertainty

We re-estimated both equations and their matched controls by OLS. The table reports [Newey–West](https://www.nber.org/papers/t0055) standard errors with Bartlett weights, four quarterly or twelve monthly lags, and the finite-sample multiplier $n/(n-k)$ on the covariance matrix. Intervals use the asymptotic normal reference distribution. Six-month unemployment changes from adjacent origins share five monthly increments. Labor residual autocorrelation at lag one is 0.752, compared with −0.172 for housing. Neither series supports treating all observations as independent. HAC inference is approximate and can be unreliable with coefficient instability or concentrated leverage.

| Forecast | Predictor | Estimate | HAC SE | 95% interval | Two-sided p |
|:--|:--|--:|--:|:--|--:|
| Housing | Intercept | −1.7556 | 0.8359 | [−3.3939, −0.1173] | .036 |
| Housing | Maturity gap | 0.0598 | 0.0464 | [−0.0311, 0.1506] | .197 |
| Housing | Starts less completions | 0.3933 | 0.0373 | [0.3202, 0.4665] | <.001 |
| Labor | Intercept | 0.0085 | 0.0598 | [−0.1087, 0.1257] | .887 |
| Labor | Three-month change in unemployment | 0.4708 | 0.1553 | [0.1664, 0.7751] | .002 |
| Labor | Intake signal $x$ | 3.9714 | 0.7492 | [2.5031, 5.4398] | <.001 |
| Labor | Lagged claims ratio $p$ | 1.9768 | 1.2194 | [−0.4132, 4.3667] | .105 |
| Labor | Product $xp$ | 11.0589 | 11.9804 | [−12.4222, 34.5400] | .356 |

The housing equation explains 59.5% of in-sample variation versus 61.0% for total stock. The labor equation explains 31.1% versus 30.6% without the product. These are in-sample $R^2$ values, not forecast scores. The focal p-values are pointwise, not selection-adjusted. In both specifications the focal interval includes zero at half, one and two years of HAC bandwidth. Dropping the final row so every outcome ends strictly before 2000 leaves the housing gap coefficient at 0.0601 (SE 0.0466, $n=99$) and the labor product at 11.1763 (SE 11.9745, $n=378$).

**Units.** Holding the starts gap fixed, a maturity gap larger by 10,000 homes corresponds to 598 additional completions in the predicted change (95% coefficient interval rescaled to [−311, 1,506] homes). In labor, put $g=\log(1.05)$ and hold unemployment momentum fixed. Moving the initial ratio from 1 to 1.05 raises the predicted six-month change by 0.194 percentage points at $p=0$ and 0.220 points at $p=g$. The extra response is $b_{xp}g^2=0.026$ points, interval [−0.030, 0.082]. This compares two fitted slopes, not outcomes under a policy intervention. Only four training months have both ratios up at least 5%; none reach 10% jointly. The initial 10% example would therefore extrapolate beyond that joint threshold. These intervals quantify coefficient uncertainty, not prediction error for one future observation.

## Support, persistence and stability

The transformed targets and regressors are more compatible with stationary variation than with random walks in these samples. The constant-only [augmented Dickey–Fuller](https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.adfuller.html) tests reject a unit root for each transformed series (largest p = .00362; lag length chosen by BIC up to eight quarters or twelve months). The constant-only [KPSS](https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.kpss.html) tests do not reject level stationarity (p at or above the 0.10 table limit, using four or twelve lags). These tests are not proof of stationarity or of a stable conditional relationship. Filtering and overlap affect both tests.

The two housing gaps in the candidate have correlation 0.122; the intake and lagged-ratio signals have correlation −0.408. Maximum variance inflation factors in the two candidate specifications are 1.015 and 1.729. The small values obscure a different weakness. Let $v$ be the focal regressor after removing its OLS projection on the other regressors and the intercept. Contributions $v_t^2/\sum_s v_s^2$ reveal where its unique variation occurs. In housing, 1978Q1 accounts for 19.5%, and the largest five quarters for 40.3%. For the claims product, May 1980 accounts for 26.1%, and the largest five months for 47.4%. These percentages measure concentration of predictor variation, not how much of the estimated slope or forecast error a date explains.

Three checks per equation use the same HAC covariance specification as the main estimates. The 1984 split is motivated by [Stock and Watson's business-cycle periodization](https://www.nber.org/papers/w9127); it is a fixed historical comparison by forecast origin, not a searched break date. RESET adds squared and cubed standardized fitted values. The curvature test adds both standardized housing-gap squares and their product, or the two linear signals' squares in labor, which already contains the product. The last column adjusts the six auxiliary tests jointly by Holm's method. These exploratory checks do not adjust for the wider research process.

| Equation | Joint null of zero additional coefficients | HAC Wald χ² | df | p | Holm p |
|:--|:--|--:|--:|--:|--:|
| Housing | Fitted-value powers | 3.04 | 2 | .219 | .656 |
| Housing | Intercept and slope shifts from 1984Q1 | 0.12 | 3 | .989 | 1.000 |
| Housing | Gap squares and product | 45.64 | 3 | <.001 | <.001 |
| Labor | Fitted-value powers | 8.90 | 2 | .012 | .047 |
| Labor | Intercept and slope shifts from January 1984 | 17.78 | 5 | .003 | .016 |
| Labor | $x^2$ and $p^2$ | 0.13 | 2 | .937 | 1.000 |

The tests raise two distinct concerns. Housing shows curvature in the underlying gaps that fitted-value powers alone miss. Labor shows a shift in the joint projection and a RESET rejection, but adding $x^2$ and $p^2$ alone does not resolve the form of that misspecification. A joint shift does not identify a break in the product coefficient in particular, nor establish its timing or cause. Small samples, unusually influential dates and dependent errors warrant caution. No alternative specification was selected for the historical evaluation from these checks.


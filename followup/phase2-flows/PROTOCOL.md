# Candidate C | Does retaining nonparticipants improve a frozen six-month unemployment forecast?

Local internal discovery specification, fixed before inspecting forecast scores. This is NOT a novel flow law, an independent confirmation, a reconstructed real-time exercise, or a replication of every feature of Barnichon and Nekarda (2012). No Canadian outcomes, no U.S. observations after December 2019, no tuning or model replacement after scoring.

## Calendar and information
US BLS CPS monthly, seasonally adjusted, thousands of persons via FRED. u(t)=100 UNEMPLOY(t)/CLF16OV(t), not rounded headline UNRATE. Forecast y(t)=u(t+6)−u(t) in percentage points. The origin t means after the release of both the month-t stocks and the t−1 to t flows; it is not the last day of t and actual historical release delays are not reconstructed. Revised observations can incorporate later seasonal adjustments. Stocks January 1994–December 2019. Only January 2007–June 2019 flows needed: first 36 months for the ablation below; no flow equations fitted on the training sample. Fixed direct OLS comparators use December 1996–June 2009 origins inclusive, ending with December 2009 outcome (151 rows). Skip July–December 2009 origins. Common internal scoring origins January 2010–June 2019 inclusive (114 rows), outcomes July 2010–December 2019. Require complete, unique monthly rows with positive stocks and nonnegative flows, no filling.

## Transition rules
Use rows of prior state and columns of current state in order E (employed), U (unemployed), N (not in labor force). The nine codes below are numeric stems in LNSxxx00000, not consecutive row-major IDs.

              to E     to U     to N
    from E     170      174      178
    from U     171      175      179
    from N     172      176      180

1. EU: extract upper-left 2×2 flows from month t and divide EACH row by its two-element row sum. This conditions on remaining in the labor force. It omits all N transitions, not just departures. Set x=(F−U,U)/F using current F=CLF16OV and U=UNEMPLOY.
2. EUN: divide each row of all nine t flows by its three-element row sum. Set x=(F−U,U,N)/(F+N) using N=LNS15000000 at t. E is residual to make the observed origin unemployment ratio identical across methods. No assumption that gross flows alone sum to independently published margins. Survey universe entries and departures and population growth are omitted; this is conditional on a closed universe.
3. Prespecified diagnostic counterfactual EUN-mix36: same as EUN but freeze only the *destination mix* of people leaving N at their past 36-month pooled share H=sum(NU)/sum(NE+NU), using t−36 through t−1. Preserve the observed N exit probability q=P_NE+P_NU exactly, set P_NE=q(1−H) and P_NU=qH and leave all seven other cells unchanged. This asks whether the current destination split helps relative to a lagged mix at identical total N entry into the labor force. Expected lower MAE for the observed mix. It is not a substitute primary candidate.

Each matrix P must be finite, nonnegative and row-stochastic. Propagate observed x at t to xP^6 at t+6 with unchanged month-t probabilities for all six transitions. Forecast change = 100(final U share)/(final E+U share) − u(t). No continuous-time correction, clipping, smoothing or regression calibration of plug-ins.

## Aggregate comparisons
All direct OLS forecasts include an intercept and use no post-2009 training outcomes. (a) No change: zero. (b) Historical drift: training mean y. (c) Direct AR: y regressed on the six most recent monthly changes in u including month t. (d) Detrended momentum: y regressed on u(t) minus its trailing 36-month mean including t, plus u(t)−u(t−3).

## Evaluation
Primary contrast EUN minus EU absolute error (negative favors EUN), secondary EUN minus EUN-mix36 and aggregate comparisons. Summarize MAE, RMSE, mean signed error actual minus forecast, paired MAE differences, relative MAE gains and win shares. A simple screen is >=1% relative MAE improvement vs EU, with uncertainty assessed by paired 95% intervals. Call this statistically supported only when both bootstrap and HAC upper limits are below zero. A separate practical hurdle is lower MAE than each of no-change, direct AR and detrended momentum. Report every result regardless of direction. Do not select among test outcomes.
Use the same 5,000 paired draws of 12-consecutive-month circular blocks truncated to 114 observations (NumPy default_rng seed 1352026), percentile 95% intervals. Also HAC Bartlett lag 6 normal-reference 95% intervals without degrees-of-freedom adjustment for mean absolute error differentials. These approximations condition on fitted rules, are not adjusted across exercises and cover one unusual recovery-heavy sample. Report descriptive robustness over 2010–2014 and 2015–June 2019 origins without new pass/fail criteria. No claim of real-time feasibility, causality or priority.

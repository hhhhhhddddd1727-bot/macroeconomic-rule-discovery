# Reserve-cover squeeze: frozen exploratory protocol (ALT)

Drafted on 15 Dec 2026 before looking at results. Hash stored before evaluating. This is an internal, local specification freeze, not external preregistration. Separate from other candidates. No alternative thresholds or sample searches.

**Question.** Does a given external deficit close faster when reserves are below a conventional three months of import cover? This is a forecasting hypothesis, not a policy prescription and not an identified effect. Gross reserves may not be freely usable and deficit financing can continue despite a shortage.

**Data.** World Development Indicators BN.CAB.XOKA.GD.ZS (current-account balance, percent of GDP) and FI.RES.TOTL.MO (total reserves, months of imports), annual 1970–2024. Universe = all World Bank non-aggregate economies with complete, consecutive observations needed by the models. No population screen, imputation, winsorization or positive-balance exclusions. A negative reported cover is invalid; zero is valid. Last available/revised observations, not vintage data. Forecast next annual observation given completed year t, not a claim that data were actually released by December t.

**Models.** Outcome y = A(t+1) − A(t) percentage points, A the signed current-account balance. G = median(A(t−5)...A(t−1)) − A(t); D = max(−A(t),0); R = max(1 − cover(t)/3,0); P = D·R. Candidate = intercept + G + D + R + P with fitted coefficients, hypothesized positive coefficient on P. Two measured series; interaction is the proposed refinement. Comparators:
1. No change y=0.
2. Additive ablation: intercept + G + D + R (the direct test of P).
3. Dynamic additive benchmark: intercept + G + D + R + A(t) + A(t)−A(t−1) + log(1+cover(t)).

All estimated using pooled Huber loss on percentage-point residuals (transition at absolute residual 3); no country dummies, regularization or hyperparameter searches. Same test rows per model. All rows equally weighted. Simultaneously address time and geography: reserve one fifth of economies by int(sha256(uppercase ISO3),16) mod 5 == 0 before any fitting. Fit on all remaining economies' 1976–2004 target years, lock coefficients, score never-trained economies as well as training geographies in 2005–2024. No rolling refits or adaptation.

**Primary decision.** Score full 2005–2024 pooled mean absolute error (MAE). Accept as a research lead only if P coefficient is positive; candidate improves MAE by at least 1% vs *each* comparator; paired 95% bootstrap lower bound on MAE saved vs additive ablation > 0 under both economy resampling and three-year circular time blocks across all economies (10,000 replicates each, seed 51215); and improvement vs ablation is positive in 2005–2014, 2015–2024 and the country holdout. Otherwise report failure or insufficient evidence. Intervals are conditional on the fixed training fit and exploratory, not multiple-testing corrected. Report RMSE and equal-economy mean MAE differences, positive fraction by country and year, holdout country codes and performance on binding subset P>0 as diagnostics only. No post-hoc replacement tests.

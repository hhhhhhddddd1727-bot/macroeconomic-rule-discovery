# Falsification checks, not revised acceptance gates

Reviewer: independently tasked AI agent, not an external referee. This note
records design intent before running these diagnostics; it is not a claim of
blind or external registration. At this point I knew the C01 development
outcome and the old audit, had seen short A1/A2/B1/B2 formulas from the
investigators but not their scores. No new holdout authorizations are made.
The main protocols alone determine advancement. I do not use any new
holdout rows to tune these challenges.

1. **Copied-channel test for country panels.** Use only already-scored rows.
   Reconstruct a prediction with the new term set to its reference value,
   holding fitted nuisance slopes fixed (not a refit). At each origin, sort
   countries by ISO code and replace that term's fitted contribution by
   one from another country at the same origin, keeping the outcome,
   original controls and their coefficients fixed. Use 999 fixed-seed
   random single cycles without self-donors (seed 361025). Report the
   distribution of mean absolute error and the fraction as good as or
   better than the real mapping. This preserves the calendar and the
   unweighted cross-sectional marginal of the contribution, **not** its
   relationship with own covariates or unequal unit weights. A firm
   own-country channel ought to do better than using another economy's
   signal. Conversely, beating arbitrary donor assignments does not prove
   a channel: the counterfactual may be algebraically infeasible. No
   permutation p-value or causal interpretation; countries are not
   exchangeable. The randomization generates wrong matches of actual
   contributions, never synthetic historical observations.
2. **Paired decomposition.** Per row and in total, compute matched MAE minus
   candidate MAE = (matched minus neutral) + (neutral minus candidate).
   Count active rows and separate gains on zero-exposure rows. Positive
   means lower absolute loss for the model to the right. Neutral has the
   other coefficients of the full model, so only the latter comparison
   holds remaining slopes fixed. For US time series, replace a copied
   country term with its prior four-quarter value on a common sample;
   never wrap a later observation into the past.
3. **Dependence and support.** Record calendar origin range, complete-
   calendar coverage by country, weighted and pooled rankings, disjoint
   origin phases by horizon, and a contiguous horizon-length deletion
   envelope. These are influence summaries, not selection rules or
   confidence intervals. In C01 reconstruct country, year, outcome and
   term from the pinned workbook retaining 1989–2006 *only* in the
   development geography; treat 1998–2003 origins independently of the
   score file and demand identical eligible keys. The 1989 start recovers
   the nine-year momentum denominator. Do not inspect reserved outcomes.
4. **Mechanism rivals.** Conditional on separate positive parts, the A1
   combined affordability hinge is the negative of a sign-cancellation
   term up to matched regressors. B1's capped retrenchment term is the
   difference between positive productivity growth and positive output
   growth when employment contracts. Assess claims using these identities,
   not fit alone. Ask if the economic sign survives the actual loss
   benchmark, rather than a contrast against a weak linear-only model.
5. **Integrity and timing.** Fail closed on duplicate origins, no donors,
   missing eligible rows, changed pinned input, or nonfinite scores.
   Distinguish time-index alignment, publication eligibility and
   numerical file availability. A dated hash proves a specific file
   identity only if the digest can itself be authenticated.

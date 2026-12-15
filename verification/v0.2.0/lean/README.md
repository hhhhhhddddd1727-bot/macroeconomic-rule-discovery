# Formal verification of the mathematical claims

**Target:** Macroeconomic Rule Discovery v0.2.0, commit `ba8fc4830d88b2b956edf9c77605ab93212e6db0`. **Audit date:** 2026-12-15. This is machine-checked mathematics prepared by an independently assigned AI reviewer, not human peer review.

**Result.** Lean accepted the conditional claims-stock proposition, the sharp housing bound, the duration-share transformation and the other results inventoried below. The conclusions depend on stated assumptions. In particular, a result about a continuing-claims pool is not a result about unemployment. The printed D scores imply rejection under the published rule even allowing for displayed rounding. These proofs do not validate the data, confidence intervals or economic originality.

## Replay

[Verify.lean](Verify.lean) contains the definitions, proofs and a dependency query for every theorem. [compiler.log](compiler.log) is the transcript from [verify.py](verify.py). To run it from this directory with Lean's elan toolchain manager, Git and Python 3:

```sh
MATHLIB_NO_CACHE_ON_UPDATE=1 lake update
lake exe cache get $(awk '$1=="import" {print $2}' Verify.lean)
lake env python3 verify.py
```

If the optional cache is unavailable, build the imported modules from source with Lake instead. The initial setup needs network access and disk space. The proof check itself uses no observations, API keys, compiled audit artifacts or data downloads. The checker returns nonzero for a bad compiler exit code, a missing or duplicate dependency record or a non-whitelisted axiom. Run `lake env lean -DwarningAsError=true -j2 Verify.lean` for just the compiler.

The recorded run used the official [Lean 4.25.2 Linux release](https://github.com/leanprover/lean4/releases/tag/v4.25.2) and [mathlib v4.25.2](https://github.com/leanprover-community/mathlib4/tree/c98ae54af00eaefe79c51b2b278361ca94e59bfb), with the mathlib release sources, manifest-pinned dependencies and upstream compiled module cache staged directly on the Lean import path. The local cache fetcher skipped its optional ProofWidgets JavaScript download; no theorem, imported proof or compiler was edited. The conventional Lake setup above is for reproduction; it is not a claim that the audit ran a second clean Lake installation.

## Scope and correspondence

Names refer to the `Audit` namespace. The source is organized in the following order. Real-number formulas model exact mathematical operations, not NumPy rounding or a proof of equivalence to the production implementation.

| Source and claim | Machine-checked content | Qualification |
|---|---|---|
| Manuscript, claims pool; mathematical supplement, proposition 2 | `fixed_point_iff`, `centered`, `horizon_change`, `adjustment_fraction`, `converges_to_equilibrium`; `repeated_filing_change` and `extra_filing` establish the finite geometric response at every horizon. | The recurrence is a hypothesis on a sequence of conditional means. A known starting stock, sustained change in weekly intake, constant conversion and exit probabilities are required. No stochastic process or identification from claims records is asserted. |
| Supplement, derivatives | `change_is_polynomial`, `filing_derivative`, `mixed_derivative_negative`, `log_mixed_partial` and `log_mixed_positive` check actual real derivatives, not just finite differences. The local coordinates are intake times exp(x) and hazard times exp(−z). | For h>1, a>0, 0<q≤1, the response falls as the exit hazard rises. A positive log-coordinate cross derivative also needs positive intake. Interpreting a two-sided perturbation as a probability calls for an interior hazard. No Taylor remainder or empirical sign restriction is established. |
| Housing, proposition 1 and throughput | `cohort_iff` constructs a feasible young stock Y=U−O for **every** O in [max(U−S,0), U]. `sharp_endpoints`, `lower_attained_iff`, `measured_residual`, `frictionless`, `completions_by_cohort`, `more_old_higher_completions`, `housing_expansion` and `housing_slope` check the accounting and conditional effects. | Old and young stocks are nonnegative; young stock cannot exceed starts; total stock is their sum. Same-quarter exits are possible. Older projects being closer to completion is a hypothesis, not a theorem. The slope γ−βr holds only on the active branch with the conversion rate held fixed. Zero backlog uses the prescribed fallback instead. |
| Claims signals, reserve and credit candidates | `equilibrium_ratio_change`, `raw_log_ratio`, `raw_product`, `additive_coordinates`, `shared_weeks`, `nested_interaction`, `conditional_slope`, `fitted_cross_difference`, `simultaneous_decreases`, `reserves_active`, `credit_active` and Huber-loss identities. | Log decomposition uses strictly positive values and the same comparison windows. The product coefficient is a contrast holding main terms fixed, not a measured gain over a refitted model. The reserve threshold is imposed, not inferred. |
| Phase 2A/B/D | `composition_removes_other`, `synthetic_gap`, `synthetic_gap_reparam`, `disjoint_shares`, `grouped_shares`, `displayed_D`, `stored_D`. | The displayed 27+ disjoint-group coefficient is −1.55910. Summing the exact decimal strings in the main replay JSON gives −1.559097948248335. A partition interpretation requires positive total unemployment and genuinely nested counts. Grouped ratios across dates are not survival probabilities. |
| Phase 2C protocol | `normalize_row`, `one_step`, `all_horizons`, `labor_mass_after_six`, `common_origin_rate` and `mix36_row` cover row normalization, xPʰ, mass, nonnegativity, common starting ratio, and the frozen split preserving exits. | Applies to any finite state space, including EU and EUN. Requires positive row sums, valid transition probabilities, and positive final E+U for the final rate. Fixed transitions and a closed population are assumptions. |
| Scoring and estimation | `paired_mae`, `bias_bound`, `mae_bound`, `split_mean`, `signed_error_variance`, `concentration_adds_to_one`, `orthogonal_sse`, `ols_minimal`, `contrast_variance`, `normal_interval_covers_zero`, `bartlett_weight`, `adjacent_six_month_increments`, payroll and circular-index identities. | OLS optimality is conditional on the normal equations and concerns in-sample squared loss. The contrast identity requires the covariance term for centered inputs. These statements do not prove HAC consistency, p-values, bootstrap coverage or independent business cycles. Empirical means are interpreted only on nonempty sets. |
| Decisions | `printed_gate_fitted`, `printed_gate_no_change`, `gate_robust_fitted`, `gate_robust_veto`, `split_signs`, `reserve_gate_robust_veto`, `remaining_comparison_checks`. | Conditional checks on the reported numbers, not a data import. D passes the numerical checks against three fitted benchmarks but fails against no change. That veto is robust to half a last printed digit. Arithmetic on the 12, 12 and 43 origins locates the post-2020 advantage in 2021. Other comparisons are selected necessary inequalities, not a formalization of every protocol or a certification of reported scores. |

## Boundaries and counterexamples

* **Strict amplification needs the supplement's conditions.** At zero conversion, or at one week, the two responses tie. If “q>0” alone is read literally, q=2 and q=3 at h=3 reverse the asserted order. These are mathematical witnesses outside the probability model. The supplement correctly specifies both probabilities in (0,1]; its proposition survives. See `zero_conversion_tie`, `one_week_tie`, `unrestricted_positive_q_reverses`.
* **A bound needs accounting.** Dropping nonnegativity of O allows U=1, S=2, Y=2, O=−1; no physical interpretation is intended. Throughput 6/4 exceeds one. Neither observation is a historical data point.
* **Clipping is nonlinear.** With k=log 2, clipping 2k−k yields k, while clipping each term and subtracting yields zero. The uncapped identity cannot be carried over mechanically.
* **Ratios need denominators.** A row-stochastic matrix that sends everyone to N makes the six-step labor-force denominator zero. This is a theoretical edge case, not a finding about observed flows. Likewise, nested counts at two dates do not ensure cross-date ratios ≤1. Lean's total division operation is not authority to interpret undefined empirical ratios.

## Assurance limits

Each of the 100 theorem declarations is queried with `#print axioms`; the count includes supporting lemmas, counterexamples and numerical inequalities, not 100 independent discoveries. Three declarations have no axiom dependencies. The other 97 use only Lean's standard logical foundations: propositional extensionality (`propext`), choice (`Classical.choice`) and quotient soundness (`Quot.sound`). This is **not** an axiom-free construction of the real numbers. No ad hoc mathematical axioms, admitted goals or native-evaluation proof shortcuts are present. The trust boundary includes Lean, mathlib and the match between the written model and these formal statements.

Earlier development compilations exposed term-rewriting and simplification errors and an unsupported pretty-print option; all were corrected before the recorded check. No unresolved compiler error was counted as a pass. The largest unverified step is empirical: whether an observed signal tracks an economic mechanism in new data. No algebraic proof can decide that.

### Primary text and protocol references at the audited commit

* [Paper source](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/blob/ba8fc4830d88b2b956edf9c77605ab93212e6db0/paper/manuscript/manuscript.md) and [mathematical supplement](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/blob/ba8fc4830d88b2b956edf9c77605ab93212e6db0/src/extensions/math/mechanisms.md).
* [Flow protocol](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/blob/ba8fc4830d88b2b956edf9c77605ab93212e6db0/followup/phase2-flows/PROTOCOL.md), [frozen D protocol](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/blob/ba8fc4830d88b2b956edf9c77605ab93212e6db0/followup/phase2/D_VALIDATION_FROZEN.md) and [D replay results](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/blob/ba8fc4830d88b2b956edf9c77605ab93212e6db0/followup/phase2/results/vintage_d_replay.json).

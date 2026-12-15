import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.LinearAlgebra.Matrix.DotProduct
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Algebra.Order.Chebyshev
import Mathlib.Algebra.Ring.GeomSum
import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.GCongr
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
Macroeconomic Rule Discovery, v0.2.0, ba8fc4830d88b2b956edf9c77605ab93212e6db0.
All economic inputs in these theorems are real numbers, not binary floats.
Printed coefficients and loss summaries used below are decimal constants, not
a claim that they were estimated correctly. See README.md for scope and replay.
-/

set_option autoImplicit false
open Finset

noncomputable section
namespace Audit

/-! ## 1. Expected claims stock, conditional on the postulated recurrence
C j represents the conditional mean at t+j, with C 0 known at t. -/

def Flow (C : ℕ → ℝ) (a I q : ℝ) : Prop :=
  ∀ j, C (j+1) = (1-q) * C j + a * I

def response (a q : ℝ) (h : ℕ) : ℝ :=
  a * ∑ j ∈ range h, (1-q)^j

theorem fixed_point_iff (x a I q : ℝ) (hq : q ≠ 0) :
    x = (1-q)*x + a*I ↔ x = a*I/q := by
  rw [eq_div_iff hq]
  constructor <;> intro H <;> linarith

theorem centered (C : ℕ → ℝ) (a I q : ℝ) (hq : q ≠ 0) (hc : Flow C a I q) (h : ℕ) :
    C h - a*I/q = (1-q)^h * (C 0 - a*I/q) := by
  have fix := (fixed_point_iff (a*I/q) a I q hq).mpr rfl
  induction h with
  | zero => simp
  | succ n ih =>
    rw [hc n, pow_succ', mul_assoc, ← ih]
    linarith

theorem horizon_change (C : ℕ → ℝ) (a I q : ℝ) (hq : 0 < q) (hc : Flow C a I q) (h : ℕ) :
    C h - C 0 = (1-(1-q)^h) * (a*I/q - C 0) := by
  linarith [centered C a I q hq.ne' hc h]

theorem adjustment_fraction (q : ℝ) (hq : 0 < q) (hu : q ≤ 1) (h : ℕ) :
    0 ≤ 1-(1-q)^h ∧ 1-(1-q)^h ≤ 1 := by
  have hz : 0 ≤ 1-q := by linarith
  exact ⟨sub_nonneg.mpr (pow_le_one₀ hz (by linarith)), sub_le_self _ (pow_nonneg hz h)⟩

/-- Compare two paths at every horizon, holding q, a and the initial stock fixed.
The perturbation d is repeated every week, not a one-off impulse. -/
theorem repeated_filing_change (C B : ℕ → ℝ) (a I q d : ℝ)
    (hc : Flow C a I q) (hb : Flow B a (I+d) q) (hi : B 0 = C 0) (h : ℕ) :
    B h - C h = d * response a q h := by
  unfold response
  induction h with
  | zero => simp [hi]
  | succ n ih =>
    rw [hb n, hc n, geom_sum_succ]
    linear_combination (1-q) * ih

theorem extra_filing (C B : ℕ → ℝ) (a I q : ℝ)
    (hc : Flow C a I q) (hb : Flow B a (I+1) q) (hi : B 0 = C 0) (h : ℕ) :
    B h - C h = a * ∑ j ∈ range h, (1-q)^j := by
  simpa [response] using repeated_filing_change C B a I q 1 hc hb hi h

theorem response_formula (a q : ℝ) (hq : q ≠ 0) (h : ℕ) :
    response a q h = a*(1-(1-q)^h)/q := by
  unfold response
  rw [eq_div_iff hq, mul_assoc, ← geom_sum_mul_neg (1-q) h, sub_sub_cancel]

theorem positive_response (a q : ℝ) (ha : 0 < a) (hu : q ≤ 1) (h : ℕ) (hh : 0 < h) :
    0 < response a q h := by
  apply mul_pos ha
  apply sum_pos' (fun j _ => pow_nonneg (sub_nonneg.mpr hu) j)
  exact ⟨0, mem_range.mpr hh, by simp⟩

theorem lower_hazard (a low high : ℝ) (ha : 0 < a) (hl : low < high) (hu : high ≤ 1)
    (h : ℕ) (hh : 1 < h) : response a high h < response a low h := by
  apply mul_lt_mul_of_pos_left _ ha
  apply sum_lt_sum
  · intro j _
    exact pow_le_pow_left₀ (sub_nonneg.mpr hu) (by linarith) j
  · exact ⟨1, mem_range.mpr hh, by simp only [pow_one]; linarith⟩

theorem zero_conversion_tie (low high : ℝ) (h : ℕ) :
    response 0 high h = response 0 low h := by simp [response]

theorem one_week_tie (a low high : ℝ) :
    response a high 1 = response a low 1 := by simp [response]

theorem unrestricted_positive_q_reverses :
    response 1 2 3 < response 1 3 3 := by
  norm_num [response, sum_range_succ]

/-! ## 2. Housing: a sharp identified set under explicit accounting restrictions -/

def mature (U S : ℝ) : ℝ := max (U-S) 0

def possible (U S O : ℝ) : Prop :=
  0 ≤ O ∧ ∃ Y : ℝ, 0 ≤ Y ∧ Y ≤ S ∧ U = O + Y

theorem cohort_iff (U S O : ℝ) :
    possible U S O ↔ mature U S ≤ O ∧ O ≤ U := by
  unfold possible mature
  rw [max_le_iff]
  constructor
  · rintro ⟨ho, y, hy, hs, hu⟩
    exact ⟨⟨by linarith, ho⟩, by linarith⟩
  · rintro ⟨⟨hs, ho⟩, hu⟩
    exact ⟨ho, U-O, by linarith, by linarith, by ring⟩

theorem sharp_endpoints (U S : ℝ) (hu : 0 ≤ U) (hs : 0 ≤ S) :
    possible U S (mature U S) ∧ possible U S U := by
  have h : mature U S ≤ U := max_le (sub_le_self U hs) hu
  exact ⟨(cohort_iff ..).mpr ⟨le_rfl, h⟩, (cohort_iff ..).mpr ⟨h, le_rfl⟩⟩

theorem negative_old_count_breaks_bound :
    ∃ U S O Y : ℝ, 0 ≤ U ∧ 0 ≤ Y ∧ Y ≤ S ∧ U = O+Y ∧ O < mature U S := by
  exact ⟨1, 2, -1, 2, by norm_num [mature]⟩

theorem frictionless (U S prev C : ℝ) (hf : U = prev + S - C) :
    U-S = prev-C ∧ mature U S = max (prev-C) 0 := by
  have h : U-S = prev-C := by linarith
  exact ⟨h, by rw [mature, h]⟩

def throughput (B completions backlog current : ℝ) : ℝ :=
  if backlog = 0 then current else B * completions / backlog

theorem throughput_zero (B completions current : ℝ) :
    throughput B completions 0 current - current = 0 := by simp [throughput]

theorem throughput_scale (B k c b t : ℝ) (hk : 0 < k) :
    throughput (k*B) c (k*b) t = throughput B c b t := by
  by_cases hb : b = 0
  · simp [hb, throughput]
  · simp only [throughput, if_neg (mul_ne_zero hk.ne' hb), if_neg hb]
    field_simp

theorem throughput_need_not_be_probability :
    1 < throughput 1 6 4 1 := by norm_num [throughput]

theorem aggregation_saar (a b c : ℝ) :
    (a+b+c)/12 = ((a+b+c)/3)/4 := by ring

/-! ## 3. Additional propositions in src/extensions/math/mechanisms.md -/

theorem lower_attained_iff (U S O Y : ℝ) (he : U = O+Y) :
    mature U S = O ↔ Y = min U S := by
  by_cases h : U ≤ S
  · rw [mature, max_eq_right (sub_nonpos.mpr h), min_eq_left h]
    constructor <;> intro H <;> linarith
  · have hs : S ≤ U := le_of_not_ge h
    rw [mature, max_eq_left (sub_nonneg.mpr hs), min_eq_right hs]
    constructor <;> intro H <;> linarith

theorem completions_by_cohort (U O Y old young J : ℝ) (he : U = O+Y) :
    old*O + young*Y + J = young*U + (old-young)*O + J := by rw [he]; ring

theorem more_old_higher_completions (U O₁ O₂ old young J : ℝ)
    (hf : young < old) (ho : O₁ < O₂) :
    young*U + (old-young)*O₁ + J < young*U + (old-young)*O₂ + J := by
  linarith [mul_lt_mul_of_pos_left ho (sub_pos.mpr hf)]

theorem measured_residual (U S prev C e : ℝ) (h : e = U-prev-S+C) :
    mature U S = max (prev-C+e) 0 := by rw [mature, show U-S = prev-C+e by linarith]

def houseFit (α β γ r U S C : ℝ) : ℝ :=
  α + β*(r*mature U S - C) + γ*(S-C)

theorem housing_expansion (α β γ r U S C : ℝ) (h : S ≤ U) :
    houseFit α β γ r U S C = α + β*r*U + (γ-β*r)*S - (β+γ)*C := by
  rw [houseFit, mature, max_eq_left (sub_nonneg.mpr h)]
  ring

theorem housing_slope (α β γ r U S T C : ℝ) (hs : S ≤ U) (ht : T ≤ U) :
    houseFit α β γ r U T C - houseFit α β γ r U S C = (γ-β*r)*(T-S) := by
  rw [housing_expansion _ _ _ _ _ _ _ hs, housing_expansion _ _ _ _ _ _ _ ht]
  ring

theorem equilibrium_ratio (a I q : ℝ) (hi : I ≠ 0) : a*I/q/I = a/q := by
  rw [div_right_comm, mul_div_cancel_right₀ _ hi]

theorem equilibrium_ratio_change (a I J q r : ℝ)
    (ha : 0 < a) (hi : 0 < I) (hj : 0 < J) (hq : 0 < q) (hr : 0 < r) :
    Real.log ((a*I/q/I)/(a*J/r/J)) = Real.log (r/q) := by
  rw [equilibrium_ratio _ _ _ hi.ne', equilibrium_ratio _ _ _ hj.ne']
  congr 1
  field_simp

open Filter Topology

theorem converges_to_equilibrium (C : ℕ → ℝ) (a I q : ℝ)
    (hq : 0 < q) (hu : q ≤ 1) (hc : Flow C a I q) :
    Tendsto C atTop (𝓝 (a*I/q)) := by
  have hz := tendsto_pow_atTop_nhds_zero_of_lt_one (sub_nonneg.mpr hu)
    (show 1-q < 1 by linarith)
  have ht := (hz.mul_const (C 0 - a*I/q)).add_const (a*I/q)
  rw [zero_mul, zero_add] at ht
  apply ht.congr
  exact (fun n => (eq_sub_iff_add_eq.mp (centered C a I q hq.ne' hc n).symm))

def stockChange (initial a I q : ℝ) (h : ℕ) : ℝ :=
  ((1-q)^h - 1)*initial + I * response a q h

theorem change_is_polynomial (C : ℕ → ℝ) (a I q : ℝ) (hc : Flow C a I q) (h : ℕ) :
    C h - C 0 = stockChange (C 0) a I q h := by
  unfold stockChange response
  induction h with
  | zero => simp
  | succ n ih =>
    rw [hc n, pow_succ, geom_sum_succ]
    linear_combination (1-q) * ih

theorem filing_derivative (initial a I q : ℝ) (h : ℕ) :
    HasDerivAt (fun x => stockChange initial a x q h) (response a q h) I := by
  simpa [stockChange] using (((hasDerivAt_id' I).mul_const (response a q h)).const_add
    (((1-q)^h - 1)*initial))

/-- Range includes j=0, whose summand is zero; Nat subtraction is truncated. -/
def slopeSum (q : ℝ) (h : ℕ) : ℝ :=
  ∑ j ∈ range h, (j:ℝ)*(1-q)^(j-1)

theorem slope_starts_at_one (q : ℝ) (h : ℕ) :
    slopeSum q h = ∑ j ∈ (range h).erase 0, (j:ℝ)*(1-q)^(j-1) := by
  by_cases hh : 0 ∈ range h
  · simp [slopeSum, sum_erase_eq_sub hh]
  · rw [erase_eq_of_notMem hh, slopeSum]

theorem slope_sum_positive (q : ℝ) (hu : q ≤ 1) (h : ℕ) (hh : 1 < h) :
    0 < slopeSum q h := by
  apply sum_pos'
  · intro j _
    exact mul_nonneg (Nat.cast_nonneg j) (pow_nonneg (sub_nonneg.mpr hu) _)
  · exact ⟨1, mem_range.mpr hh, by simp⟩

theorem response_derivative (a q : ℝ) (h : ℕ) :
    HasDerivAt (fun z => response a z h) (-a * slopeSum q h) q := by
  have hd := HasDerivAt.fun_sum (u := range h)
    (A := fun j (z:ℝ) => (1-z)^j)
    (A' := fun j => (j:ℝ)*(1-q)^(j-1)*(-1))
    (fun j _ => ((hasDerivAt_id' q).const_sub 1).fun_pow j)
  apply (hd.const_mul a).congr_deriv
  simp [slopeSum, sum_neg_distrib]

theorem mixed_derivative (initial a I q : ℝ) (h : ℕ) :
    deriv (fun z => deriv (fun x => stockChange initial a x z h) I) q =
    -a * slopeSum q h := by
  have hf : (fun z => deriv (fun x => stockChange initial a x z h) I) =
      fun z => response a z h := funext (fun z => (filing_derivative initial a I z h).deriv)
  rw [hf, (response_derivative a q h).deriv]

theorem mixed_derivative_negative (initial a I q : ℝ) (h : ℕ)
    (ha : 0 < a) (hu : q ≤ 1) (hh : 1 < h) :
    deriv (fun z => deriv (fun x => stockChange initial a x z h) I) q < 0 := by
  rw [mixed_derivative]
  exact mul_neg_of_neg_of_pos (neg_neg_of_pos ha) (slope_sum_positive q hu h hh)

/-- Local coordinates: I=I₀ exp(x), q=q₀ exp(-z). -/
def logChange (initial a I q : ℝ) (h : ℕ) (x z : ℝ) : ℝ :=
  stockChange initial a (I*Real.exp x) (q*Real.exp (-z)) h

theorem log_mixed_partial (initial a I q : ℝ) (h : ℕ) :
    deriv (fun z => deriv (fun x => logChange initial a I q h x z) 0) 0 =
      a*I*q*slopeSum q h := by
  have hf : (fun z => deriv (fun x => logChange initial a I q h x z) 0) =
      fun z => response a (q*Real.exp (-z)) h * I := by
    funext z
    have hd := (filing_derivative initial a (I*Real.exp 0) (q*Real.exp (-z)) h).comp 0
      ((Real.hasDerivAt_exp 0).const_mul I)
    simpa [logChange, Function.comp_def] using hd.deriv
  rw [hf]
  have hz := (((hasDerivAt_id' (0:ℝ)).neg.exp).const_mul q)
  have hm := ((response_derivative a (q*Real.exp (-0)) h).comp 0 hz).mul_const I
  simp only [Pi.neg_apply, Function.comp_def] at hm
  rw [hm.deriv]
  simp only [neg_zero, Real.exp_zero, mul_one]
  ring

theorem log_mixed_positive (initial a I q : ℝ) (h : ℕ)
    (ha : 0 < a) (hi : 0 < I) (hq : 0 < q) (hu : q ≤ 1) (hh : 1 < h) :
    0 < deriv (fun z => deriv (fun x => logChange initial a I q h x z) 0) 0 := by
  rw [log_mixed_partial]
  exact mul_pos (mul_pos (mul_pos ha hi) hq) (slope_sum_positive q hu h hh)

/-! ## 4. Raw log identities, interaction terms, positive parts and Huber loss -/

/-- L and R are any two matched comparison means; this is NOT a same-date
identity between the empirical current intake and four-week-lagged ratio. -/
theorem raw_log_ratio (KL KR IL IR : ℝ) (hl : 0 < KL) (hr : 0 < KR)
    (hi : 0 < IL) (hj : 0 < IR) :
    Real.log ((KL/IL)/(KR/IR)) = Real.log (KL/KR) - Real.log (IL/IR) := by
  rw [Real.log_div (div_pos hl hi).ne' (div_pos hr hj).ne',
    Real.log_div hl.ne' hi.ne', Real.log_div hr.ne' hj.ne',
    Real.log_div hl.ne' hr.ne', Real.log_div hi.ne' hj.ne']
  ring

theorem raw_product (x KL KR IL IR : ℝ) (hl : 0 < KL) (hr : 0 < KR)
    (hi : 0 < IL) (hj : 0 < IR) :
    x*Real.log ((KL/IL)/(KR/IR)) = x*Real.log (KL/KR) - x*Real.log (IL/IR) := by
  rw [raw_log_ratio KL KR IL IR hl hr hi hj, mul_sub]

theorem additive_coordinates (x g b c : ℝ) :
    b*x + c*(g-x) = (b-c)*x+c*g ∧ b*x+c*g = (b+c)*x+c*(g-x) := by
  constructor <;> ring

def clip (k x : ℝ) : ℝ := max (-k) (min k x)

theorem cap_bound (k x : ℝ) (hk : 0 ≤ k) : -k ≤ clip k x ∧ clip k x ≤ k :=
  ⟨le_max_left _ _, max_le (by linarith) (min_le_left _ _)⟩

theorem clipping_breaks_subtraction (k : ℝ) (hk : 0 < k) :
    clip k (2*k-k) ≠ clip k (2*k) - clip k k := by
  have a : clip k k = k := by rw [clip, min_self, max_eq_right (by linarith)]
  have b : clip k (2*k) = k := by
    rw [clip, min_eq_left (by linarith), max_eq_right (by linarith)]
  rw [show 2*k-k=k by ring, b, a, sub_self]
  exact hk.ne'

theorem clipped_log_two_counterexample :
    let k := Real.log 2
    clip k (2*k-k) ≠ clip k (2*k) - clip k k :=
  clipping_breaks_subtraction _ (Real.log_pos (by norm_num))

/-- u absorbs the common terms (intercept, lags etc.) of each candidate.
No claim here that the separately refitted baseline keeps those coefficients. -/
def fit (u b c d x p : ℝ) : ℝ := u + b*x + c*p + d*x*p

theorem nested_interaction (u b c d x p : ℝ) :
    fit u b c d x p - fit u b c 0 x p = d*x*p := by unfold fit; ring

theorem conditional_slope (u b c d x p step : ℝ) :
    fit u b c d (x+step) p - fit u b c d x p = (b+d*p)*step := by unfold fit; ring

theorem fitted_cross_difference (u b c d x p k l : ℝ) :
    (fit u b c d (x+k) (p+l) - fit u b c d x (p+l)) -
    (fit u b c d (x+k) p - fit u b c d x p) = d*k*l := by unfold fit; ring

theorem simultaneous_decreases (u b c d x p : ℝ) (hd : 0 < d) (hx : x < 0) (hp : p < 0) :
    fit u b c 0 x p < fit u b c d x p := by
  rw [← sub_pos, nested_interaction, mul_assoc]
  exact mul_pos hd (mul_pos_of_neg_of_neg hx hp)

theorem active_joint_stress (x y : ℝ) :
    0 < max x 0 * max y 0 ↔ 0 < x ∧ 0 < y := by
  constructor
  · intro h
    constructor
    · by_contra! hx
      rw [max_eq_right hx, zero_mul] at h
      exact (lt_irrefl _) h
    · by_contra! hy
      rw [max_eq_right hy, mul_zero] at h
      exact (lt_irrefl _) h
  · rintro ⟨hx, hy⟩
    exact mul_pos (lt_of_lt_of_le hx (le_max_left _ _)) (lt_of_lt_of_le hy (le_max_left _ _))

theorem reserves_active (balance cover : ℝ) :
    0 < max (-balance) 0 * max (1-cover/3) 0 ↔ balance < 0 ∧ cover < 3 := by
  rw [active_joint_stress]
  constructor <;> rintro ⟨h₁, h₂⟩ <;> constructor <;> linarith

theorem credit_active (gap dsr median : ℝ) :
    0 < max gap 0 * max (dsr-median) 0 ↔ 0 < gap ∧ median < dsr := by
  rw [active_joint_stress, sub_pos]

def huber (e : ℝ) : ℝ := if |e| ≤ 3 then e^2/2 else 3*|e|-9/2

theorem huber_symmetry (e : ℝ) : huber (-e) = huber e := by simp [huber]

theorem huber_join (e : ℝ) (he : |e| = 3) :
    e^2/2 = 3*|e|-9/2 := by rw [← sq_abs, he]; norm_num

theorem huber_bounds (e : ℝ) : 0 ≤ huber e ∧ huber e ≤ e^2/2 := by
  unfold huber
  split
  · exact ⟨by positivity, le_rfl⟩
  · constructor
    · linarith
    · nlinarith [sq_nonneg (|e|-3), sq_abs e]

/-! ## 5. Labor composition, duration and participation -/

def uRate (U F : ℝ) : ℝ := 100*U/F

theorem unemployment_rescale (U F k : ℝ) (hk : 0 < k) (hf : 0 < F) :
    uRate (k*U) (k*F) = uRate U F := by unfold uRate; field_simp

theorem composition_removes_other (T T₀ U U₀ F F₀ : ℝ) :
    (uRate U F - uRate U₀ F₀) - (uRate T F - uRate T₀ F₀) =
    uRate (U-T) F - uRate (U₀-T₀) F₀ := by unfold uRate; ring

theorem synthetic_gap (L D Dprev Uprev : ℝ) (hl : 0 < L) (hd : 0 < D)
    (he : 0 < Dprev) (hu : 0 < Uprev) :
    Real.log (L/Dprev) - Real.log (D/Uprev) = Real.log ((L*Uprev)/(Dprev*D)) := by
  rw [← Real.log_div (div_pos hl he).ne' (div_pos hd hu).ne']
  congr 1
  field_simp

theorem synthetic_gap_reparam (b c A B : ℝ) :
    b*A+c*(B-A) = (b-c)*A+c*B := by ring

theorem nesting_does_not_bound_cross_date_ratio :
    ∃ U D L Uprev Dprev : ℝ, 0 < L ∧ L ≤ D ∧ D ≤ U ∧ 0 < Dprev ∧ Dprev ≤ Uprev ∧
      1 < L/Dprev ∧ 1 < D/Uprev := by
  exact ⟨4,3,2,2,1, by norm_num⟩

theorem disjoint_shares (b c D L U : ℝ) :
    b*(D/U) + c*(L/U) = b*((D-L)/U) + (b+c)*(L/U) := by ring

theorem grouped_shares (U D L : ℝ) (hu : 0 < U) (hd : D ≤ U) (hl : L ≤ D) (hp : 0 ≤ L) :
    0 ≤ (U-D)/U ∧ 0 ≤ (D-L)/U ∧ 0 ≤ L/U ∧ (U-D)/U+(D-L)/U+L/U = 1 := by
  refine ⟨div_nonneg (sub_nonneg.mpr hd) hu.le, div_nonneg (sub_nonneg.mpr hl) hu.le,
    div_nonneg hp hu.le, ?_⟩
  field_simp
  ring

theorem displayed_D (m D L U : ℝ) :
    -0.02529 + 0.93301*m + 2.54617*(D/U) - 4.10527*(L/U) =
    -0.02529 + 0.93301*m + 2.54617*((D-L)/U) - 1.55910*(L/U) := by ring

theorem stored_D (m D L U : ℝ) :
    -0.02529020528967393 + 0.9330106532063039*m +
    2.546171883843305*(D/U) - 4.10526983209164*(L/U) =
    -0.02529020528967393 + 0.9330106532063039*m +
    2.546171883843305*((D-L)/U) - 1.559097948248335*(L/U) := by ring

/-! ## 6. Candidate C for any finite state set (including two and three states) -/

open Matrix

section Transitions
variable {ι : Type} [Fintype ι]

def distribution (x : ι → ℝ) : Prop := (∀ i, 0 ≤ x i) ∧ ∑ i, x i = 1

def stochastic (P : Matrix ι ι ℝ) : Prop := ∀ i, distribution (P i)

theorem normalize_row (x : ι → ℝ) (hn : ∀ i, 0 ≤ x i) (hs : 0 < ∑ i, x i) :
    distribution (fun i => x i / ∑ k, x k) := by
  refine ⟨fun i => div_nonneg (hn i) hs.le, ?_⟩
  simp only [div_eq_mul_inv, ← sum_mul]
  exact mul_inv_cancel₀ hs.ne'

theorem probability_bound (x : ι → ℝ) (hx : distribution x) (i : ι) : x i ≤ 1 := by
  rw [← hx.2]
  exact single_le_sum (fun j _ => hx.1 j) (mem_univ i)

theorem one_step (x : ι → ℝ) (P : Matrix ι ι ℝ)
    (hx : distribution x) (hp : stochastic P) : distribution (x ᵥ* P) := by
  constructor
  · intro j
    exact sum_nonneg (fun i _ => mul_nonneg (hx.1 i) ((hp i).1 j))
  · change ∑ j, ∑ i, x i * P i j = 1
    rw [sum_comm]
    simp_rw [← mul_sum, fun i => (hp i).2, mul_one]
    exact hx.2

theorem all_horizons [DecidableEq ι] (x : ι → ℝ) (P : Matrix ι ι ℝ)
    (hx : distribution x) (hp : stochastic P) (h : ℕ) :
    distribution (x ᵥ* (P^h)) := by
  induction h with
  | zero => simpa using hx
  | succ n ih =>
    rw [pow_succ, ← vecMul_vecMul]
    exact one_step _ _ ih hp

theorem labor_mass_after_six [DecidableEq ι] (x : ι → ℝ) (P : Matrix ι ι ℝ)
    (hx : distribution x) (hp : stochastic P)
    (jobs unemp : ι) (hf : 0 < (x ᵥ* (P^6)) jobs + (x ᵥ* (P^6)) unemp) :
    let y := x ᵥ* (P^6)
    0 ≤ uRate (y unemp) (y jobs + y unemp) ∧ uRate (y unemp) (y jobs + y unemp) ≤ 100 := by
  have hh := all_horizons x P hx hp 6
  refine ⟨div_nonneg (mul_nonneg (by norm_num) (hh.1 unemp)) hf.le, ?_⟩
  apply (div_le_iff₀ hf).2
  linarith [hh.1 jobs]

end Transitions

theorem common_origin_rate (F U scale : ℝ) (hf : 0 < F) (hs : 0 < scale) :
    uRate (U/scale) ((F-U)/scale + U/scale) = uRate U F := by
  rw [← add_div, sub_add_cancel]
  unfold uRate
  field_simp

theorem mix36_exit_rate (q H : ℝ) : q*(1-H) + q*H = q := by ring

theorem mix36_row (q H n : ℝ) (hq : 0 ≤ q) (hn : 0 ≤ n) (he : q+n=1)
    (ha : 0 ≤ H) (hb : H ≤ 1) :
    0 ≤ q*(1-H) ∧ 0 ≤ q*H ∧ 0 ≤ n ∧ q*(1-H) + q*H + n = 1 := by
  exact ⟨mul_nonneg hq (sub_nonneg.mpr hb), mul_nonneg hq ha, hn,
    by rw [mix36_exit_rate, he]⟩

theorem pooled_mix (nE nU : ℝ) (he : 0 ≤ nE) (hu : 0 ≤ nU) (ht : 0 < nE+nU) :
    0 ≤ nU/(nE+nU) ∧ nU/(nE+nU) ≤ 1 := by
  exact ⟨div_nonneg hu ht.le, (div_le_iff₀ ht).mpr (by linarith)⟩

/-- Row stochasticity alone does not imply positive final labor-force mass. -/
theorem empty_labor_force_possible :
    ∃ P : Matrix (Fin 3) (Fin 3) ℝ, stochastic P ∧
      ∀ x : Fin 3 → ℝ, (x ᵥ* (P^6)) 0 + (x ᵥ* (P^6)) 1 = 0 := by
  let P : Matrix (Fin 3) (Fin 3) ℝ := Matrix.of fun _ j => if j = 2 then 1 else 0
  refine ⟨P, ?_, ?_⟩
  · intro i
    constructor
    · intro j
      simp only [P, Matrix.of_apply]
      split <;> norm_num
    · simp [P]
  · intro x
    rw [show (6:ℕ) = 5+1 by rfl, pow_succ, ← vecMul_vecMul]
    have hz (y : Fin 3 → ℝ) : (y ᵥ* P) 0 + (y ᵥ* P) 1 = 0 := by
      simp [vecMul, dotProduct, P, show (0:Fin 3) ≠ 2 by decide, show (1:Fin 3) ≠ 2 by decide]
    exact hz _

/-! ## 7. Finite-sample scoring and estimation identities -/

section Scores
variable {ι : Type}

def avg (s : Finset ι) (v : ι → ℝ) : ℝ := (∑ i ∈ s, v i) / (s.card:ℝ)
def mae (s : Finset ι) (e : ι → ℝ) : ℝ := avg s (fun i => |e i|)
def rmse (s : Finset ι) (e : ι → ℝ) : ℝ := Real.sqrt (avg s (fun i => (e i)^2))

theorem paired_mae (s : Finset ι) (a b : ι → ℝ) :
    avg s (fun i => |a i| - |b i|) = mae s a - mae s b := by
  simp only [mae, avg, sum_sub_distrib, sub_div]

theorem bias_bound (s : Finset ι) (e : ι → ℝ) : |avg s e| ≤ mae s e := by
  rw [avg, abs_div, abs_of_nonneg (show 0 ≤ (s.card:ℝ) from Nat.cast_nonneg _)]
  exact div_le_div_of_nonneg_right (abs_sum_le_sum_abs e s) (Nat.cast_nonneg _)

theorem mae_bound (s : Finset ι) (e : ι → ℝ) : mae s e ≤ rmse s e := by
  apply Real.le_sqrt_of_sq_le
  simpa only [mae, avg, sq_abs] using
    (sum_div_card_sq_le_sum_sq_div_card (s := s) (f := fun i => |e i|))

theorem total_is_n_times_mean (s : Finset ι) (v : ι → ℝ) (hs : s.Nonempty) :
    (s.card:ℝ)*avg s v = ∑ i ∈ s, v i := by
  have hn : (s.card:ℝ) ≠ 0 := by positivity
  unfold avg
  field_simp

theorem split_mean [DecidableEq ι] (s t : Finset ι) (v : ι → ℝ)
    (hs : s.Nonempty) (ht : t.Nonempty) (hd : Disjoint s t) :
    avg (s ∪ t) v = ((s.card:ℝ)*avg s v + (t.card:ℝ)*avg t v) / ((s.card:ℝ) + t.card) := by
  rw [total_is_n_times_mean s v hs, total_is_n_times_mean t v ht, avg, sum_union hd,
    card_union_of_disjoint hd, Nat.cast_add]

theorem concentration_adds_to_one (s : Finset ι) (v : ι → ℝ)
    (hv : 0 < ∑ j ∈ s, (v j)^2) :
    ∑ i ∈ s, (v i)^2 / (∑ j ∈ s, (v j)^2) = 1 := by
  simp only [div_eq_mul_inv, ← sum_mul]
  exact mul_inv_cancel₀ hv.ne'

theorem signed_error_variance (s : Finset ι) (e : ι → ℝ) (hs : s.Nonempty) :
    (rmse s e)^2 = avg s (fun i => (e i - avg s e)^2) + (avg s e)^2 := by
  have hp : 0 ≤ avg s (fun i => (e i)^2) :=
    div_nonneg (sum_nonneg (fun _ _ => sq_nonneg _)) (Nat.cast_nonneg _)
  rw [rmse, Real.sq_sqrt hp]
  have hc : 0 < (s.card:ℝ) := by positivity
  have hr (i : ι) : (e i - avg s e)^2 = (e i)^2 - e i*(2*avg s e) + (avg s e)^2 := by ring
  simp only [hr]
  simp only [avg, sum_add_distrib, sum_sub_distrib, ← sum_mul, sum_const, nsmul_eq_mul]
  field_simp
  ring

/-- For any feasible fitted-value shift d orthogonal to the residual e, including
a linear combination of design columns when the OLS normal equations hold. -/
theorem orthogonal_sse (s : Finset ι) (e d : ι → ℝ) (ho : ∑ i ∈ s, e i*d i = 0) :
    ∑ i ∈ s, (e i - d i)^2 = (∑ i ∈ s, (e i)^2) + ∑ i ∈ s, (d i)^2 := by
  have hr (i : ι) : (e i-d i)^2 = (e i)^2 - 2*(e i*d i) + (d i)^2 := by ring
  simp_rw [hr, sum_add_distrib, sum_sub_distrib, ← mul_sum, ho, mul_zero, sub_zero]

theorem ols_minimal {κ : Type} (s : Finset ι) (cols : Finset κ)
    (X : ι → κ → ℝ) (e : ι → ℝ) (b : κ → ℝ)
    (ho : ∀ j ∈ cols, ∑ i ∈ s, e i * X i j = 0) :
    (∑ i ∈ s, (e i)^2) ≤ ∑ i ∈ s, (e i - ∑ j ∈ cols, X i j*b j)^2 := by
  let d := fun i => ∑ j ∈ cols, X i j * b j
  have hd : ∑ i ∈ s, e i * d i = 0 := by
    unfold d
    simp_rw [mul_sum, ← mul_assoc]
    rw [sum_comm]
    apply sum_eq_zero
    intro j hj
    rw [← sum_mul, ho j hj, zero_mul]
  rw [orthogonal_sse s e d hd]
  exact le_add_of_nonneg_right (sum_nonneg (fun _ _ => sq_nonneg _))

end Scores

/-! ## 8. Conditional diagnostic identities and decision arithmetic -/

theorem paired_direction (candidate baseline : ℝ) (hb : 0 < baseline) :
    0 < 100 * (baseline-candidate)/baseline ↔ candidate-baseline < 0 := by
  rw [lt_div_iff₀ hb]; constructor <;> intro H <;> linarith

theorem payroll_decline (N₀ N₆ : ℝ) (h₀ : 0 < N₀) (h₆ : 0 < N₆) :
    0 < 100*Real.log (N₀/N₆) ↔ N₆ < N₀ := by
  rw [Real.log_div h₀.ne' h₆.ne', mul_pos_iff_of_pos_left (by norm_num : (0:ℝ) < 100),
    sub_pos, Real.log_lt_log_iff h₆ h₀]

theorem payroll_revision (N₀ N₀' N₆ : ℝ) (h₀ : 0 < N₀) (h₀' : 0 < N₀') (h₆ : 0 < N₆) :
    100*Real.log (N₀'/N₆) - 100*Real.log (N₀/N₆) = 100*Real.log (N₀'/N₀) := by
  rw [Real.log_div h₀.ne' h₆.ne', Real.log_div h₀'.ne' h₆.ne', Real.log_div h₀'.ne' h₀.ne']
  ring

theorem adjacent_six_month_increments (a b c d e f g h : ℝ) :
    (g-a = (b-a) + ((c-b)+(d-c)+(e-d)+(f-e)+(g-f))) ∧
    (h-b = ((c-b)+(d-c)+(e-d)+(f-e)+(g-f)) + (h-g)) := by
  constructor <;> ring

theorem shared_weeks :
    (Icc 0 3 ∩ Icc 4 7 : Finset ℕ) = ∅ ∧
    (Icc 4 16 ∩ Icc 4 7 : Finset ℕ).card = 4 ∧
    (Icc 4 16 ∩ Icc 8 20 : Finset ℕ).card = 9 := by decide

theorem circular_index (i j n : ℕ) (hn : 0 < n) : (i+j)%n < n := Nat.mod_lt _ hn

theorem d_block_wrap : (66+1)%67 = 0 ∧ (6-1)*12 < (67:ℕ) ∧ (67:ℕ) ≤ 6*12 := by decide

theorem count_checks :
    77-10 = (67:ℕ) ∧ 12+55 = (67:ℕ) ∧ 12+43 = (55:ℕ) ∧
    6*67 = (402:ℕ) ∧ 6*3*3 = (54:ℕ) ∧ 10*120 = (1200:ℕ) ∧ 3*120 = (360:ℕ) := by decide

theorem contrast_variance {ι : Type} (s : Finset ι) (x y : ι → ℝ) :
    avg s (fun i => (x i + y i)^2) = avg s (fun i => (x i)^2) +
      avg s (fun i => (y i)^2) + 2*avg s (fun i => x i*y i) := by
  have h (i : ι) : (x i + y i)^2 = (x i)^2 + (y i)^2 + 2*(x i*y i) := by ring
  simp only [avg, h, sum_add_distrib, ← mul_sum]
  ring

theorem normal_interval_covers_zero (b s z : ℝ) :
    b-z*s ≤ 0 ∧ 0 ≤ b+z*s ↔ |b| ≤ z*s := by
  rw [abs_le]
  constructor <;> rintro ⟨h, k⟩ <;> constructor <;> linarith

theorem bartlett_weight (j L : ℝ) (hj : 0 < j) (hh : j ≤ L) :
    0 < 1-j/(L+1) ∧ 1-j/(L+1) < 1 := by
  have ht : 0 < L+1 := by linarith
  exact ⟨sub_pos.mpr ((div_lt_one ht).mpr (by linarith)), sub_lt_self _ (div_pos hj ht)⟩

/-- Phase 2D gate. The benchmark's positive MAE lets us cross multiply its 5% test.
This implements the numerical gates, not the preconditions on archive integrity. -/
def gate (d b upper dr br dpost bpost : ℝ) : Prop :=
  0 < b ∧ 0.05*b ≤ b-d ∧ 0.02 ≤ b-d ∧ upper < 0 ∧ dr ≤ br ∧ dpost ≤ bpost

theorem printed_gate_fitted :
    gate 1.203 1.362 (-0.0149) 3.431 3.748 0.286 0.329 ∧
    gate 1.203 1.346 (-0.0190) 3.431 3.704 0.286 0.335 ∧
    gate 1.203 1.401 (-0.0128) 3.431 3.461 0.286 0.339 := by norm_num [gate]

theorem printed_gate_no_change :
    ¬gate 1.203 0.981 0.9020 3.431 1.936 0.286 0.391 := by norm_num [gate]

/-- Even adversarial rounding cannot alter the four printed gate decisions.
Premises below are bounds, not data-retrieval statements. -/
theorem gate_robust_fitted (d b upper dr br dpost bpost : ℝ)
    (h₁ : d ≤ 1.2035) (h₂ : 1.3455 ≤ b) (h₃ : upper ≤ -0.01275)
    (h₄ : dr ≤ 3.4315) (h₅ : 3.4605 ≤ br) (h₆ : dpost ≤ 0.2865) (h₇ : 0.3285 ≤ bpost) :
    gate d b upper dr br dpost bpost := by
  unfold gate
  exact ⟨by linarith, by linarith, by linarith, by linarith, by linarith, by linarith⟩

theorem gate_robust_veto (d b upper dr br dpost bpost : ℝ)
    (h₁ : 1.2025 ≤ d) (h₂ : b ≤ 0.9815) :
    ¬gate d b upper dr br dpost bpost := by
  intro h
  linarith [h.2.2.1]

/-- Three decimal MAEs permit ±0.001 pp in a difference of two MAEs.
δ = D minus no change. The 2021 rebound flips the post-2020 sign. -/
theorem split_signs (δ20 δ21 δ22 : ℝ)
    (h20 : |δ20 - (5.406-3.688)| ≤ 0.001)
    (h21 : |δ21 - (0.535-1.175)| ≤ 0.001)
    (h22 : |δ22 - (0.217-0.172)| ≤ 0.001) :
    0 < δ22 ∧ (12*δ21 + 43*δ22)/55 < 0 ∧
    0 < (12*δ20 + 12*δ21 + 43*δ22)/67 := by
  rw [abs_le] at h20 h21 h22
  exact ⟨by linarith, by linarith, by linarith⟩

theorem reserve_gate_robust_veto (candidate baseline : ℝ)
    (hc : 3.55765 ≤ candidate) (hb : baseline ≤ 3.56495) :
    baseline-candidate < 0.01*baseline := by linarith

theorem remaining_comparison_checks :
    (8.39:ℝ) < 8.52 ∧ (8.47:ℝ) < 8.52 ∧
    (0.750:ℝ) < 0.760 ∧ (0.760:ℝ) < 0.778 ∧
    (0.8462:ℝ) < 1.1982 ∧ (1.1982:ℝ) < 1.2054 ∧
    (2.152:ℝ) < 2.250 ∧ (0:ℝ) < 0.0266 ∧
    (0.3235:ℝ) < 0.3448 ∧ (0:ℝ) < 1.444 ∧ (-0.158:ℝ) < 0 ∧
    (0.2849:ℝ)-0.2837 < 0.01*0.2849 ∧
    (0.2819:ℝ) < 0.2927 ∧ (0.2927:ℝ) < 1.1451 := by norm_num

end Audit
end

/- Machine-readable dependency ledger. verify.py checks one record per theorem. -/
#print axioms Audit.fixed_point_iff
#print axioms Audit.centered
#print axioms Audit.horizon_change
#print axioms Audit.adjustment_fraction
#print axioms Audit.repeated_filing_change
#print axioms Audit.extra_filing
#print axioms Audit.response_formula
#print axioms Audit.positive_response
#print axioms Audit.lower_hazard
#print axioms Audit.zero_conversion_tie
#print axioms Audit.one_week_tie
#print axioms Audit.unrestricted_positive_q_reverses
#print axioms Audit.cohort_iff
#print axioms Audit.sharp_endpoints
#print axioms Audit.negative_old_count_breaks_bound
#print axioms Audit.frictionless
#print axioms Audit.throughput_zero
#print axioms Audit.throughput_scale
#print axioms Audit.throughput_need_not_be_probability
#print axioms Audit.aggregation_saar
#print axioms Audit.lower_attained_iff
#print axioms Audit.completions_by_cohort
#print axioms Audit.more_old_higher_completions
#print axioms Audit.measured_residual
#print axioms Audit.housing_expansion
#print axioms Audit.housing_slope
#print axioms Audit.equilibrium_ratio
#print axioms Audit.equilibrium_ratio_change
#print axioms Audit.converges_to_equilibrium
#print axioms Audit.change_is_polynomial
#print axioms Audit.filing_derivative
#print axioms Audit.slope_starts_at_one
#print axioms Audit.slope_sum_positive
#print axioms Audit.response_derivative
#print axioms Audit.mixed_derivative
#print axioms Audit.mixed_derivative_negative
#print axioms Audit.log_mixed_partial
#print axioms Audit.log_mixed_positive
#print axioms Audit.raw_log_ratio
#print axioms Audit.raw_product
#print axioms Audit.additive_coordinates
#print axioms Audit.cap_bound
#print axioms Audit.clipping_breaks_subtraction
#print axioms Audit.clipped_log_two_counterexample
#print axioms Audit.nested_interaction
#print axioms Audit.conditional_slope
#print axioms Audit.fitted_cross_difference
#print axioms Audit.simultaneous_decreases
#print axioms Audit.active_joint_stress
#print axioms Audit.reserves_active
#print axioms Audit.credit_active
#print axioms Audit.huber_symmetry
#print axioms Audit.huber_join
#print axioms Audit.huber_bounds
#print axioms Audit.unemployment_rescale
#print axioms Audit.composition_removes_other
#print axioms Audit.synthetic_gap
#print axioms Audit.synthetic_gap_reparam
#print axioms Audit.nesting_does_not_bound_cross_date_ratio
#print axioms Audit.disjoint_shares
#print axioms Audit.grouped_shares
#print axioms Audit.displayed_D
#print axioms Audit.stored_D
#print axioms Audit.normalize_row
#print axioms Audit.probability_bound
#print axioms Audit.one_step
#print axioms Audit.all_horizons
#print axioms Audit.labor_mass_after_six
#print axioms Audit.common_origin_rate
#print axioms Audit.mix36_exit_rate
#print axioms Audit.mix36_row
#print axioms Audit.pooled_mix
#print axioms Audit.empty_labor_force_possible
#print axioms Audit.paired_mae
#print axioms Audit.bias_bound
#print axioms Audit.mae_bound
#print axioms Audit.total_is_n_times_mean
#print axioms Audit.split_mean
#print axioms Audit.concentration_adds_to_one
#print axioms Audit.signed_error_variance
#print axioms Audit.orthogonal_sse
#print axioms Audit.ols_minimal
#print axioms Audit.paired_direction
#print axioms Audit.payroll_decline
#print axioms Audit.payroll_revision
#print axioms Audit.adjacent_six_month_increments
#print axioms Audit.shared_weeks
#print axioms Audit.circular_index
#print axioms Audit.d_block_wrap
#print axioms Audit.count_checks
#print axioms Audit.contrast_variance
#print axioms Audit.normal_interval_covers_zero
#print axioms Audit.bartlett_weight
#print axioms Audit.printed_gate_fitted
#print axioms Audit.printed_gate_no_change
#print axioms Audit.gate_robust_fitted
#print axioms Audit.gate_robust_veto
#print axioms Audit.split_signs
#print axioms Audit.reserve_gate_robust_veto
#print axioms Audit.remaining_comparison_checks

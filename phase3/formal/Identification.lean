import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.SplitIfs

/-!
These are algebraic descriptions of tested predictors, not proofs of empirical
economic relationships. They were formalized as limits on interpretation.
-/
namespace PhaseThree

def pos (x : ℝ) : ℝ := max 0 x

def windfall (p e : ℝ) : ℝ := min (pos p) (pos (-e))

theorem opposite_hinge (x : ℝ) : pos (-x) = pos x - x := by
  simp only [pos, max_def]
  split_ifs <;> linarith

theorem hinge_offset (p e : ℝ) :
    pos p + pos e - pos (p + e) = windfall p e + windfall e p := by
  simp only [windfall, pos, max_def, min_def]
  split_ifs <;> linarith

theorem mirrored_fit (m a b c β p e : ℝ) :
    m + a * pos p + b * pos e + c * pos (p + e) + β * windfall p e =
    m + (a + β) * pos p + (b + β) * pos e + (c - β) * pos (p + e) -
      β * windfall e p := by
  have h : windfall p e = pos p + pos e - pos (p + e) - windfall e p := by
    linarith [hinge_offset p e]
  rw [h]
  ring

theorem net_trade_restriction (b E M X : ℝ) :
    b * (E * (M - X)) = b * (E * M) - b * (E * X) := by ring

theorem stock_services_reparam (base β γ n s : ℝ) :
    base + β * n + γ * (s - n) = base + (β - γ) * n + γ * s := by ring

theorem common_signed_floor (x y : ℝ) :
    max (min x y) (min (max x y) 0) = pos (min x y) - pos (min (-x) (-y)) := by
  simp only [pos, max_def, min_def]
  split_ifs <;> linarith

theorem fiscal_residual_reparam (D Dprev B G d dprev b Gprev : ℝ)
    (hG : G ≠ 0) (hD : D = G*d/100)
    (hprev : Dprev = Gprev*dprev/100) (hB : B = G*b/100) :
    100*(D-Dprev+B)/G = d-dprev*(Gprev/G)+b := by
  rw [hD, hprev, hB]
  field_simp

theorem weighted_lad_residual (s m γ : ℝ) (hm : m ≠ 0) :
    |s - γ*m| = |m| * |s/m - γ| := by
  rw [← abs_mul]
  congr 1
  field_simp

theorem bounded_shrink (m γ : ℝ) (hγ : 0 ≤ γ) (hu : γ ≤ 1) :
    |γ*m| ≤ |m| := by
  rw [abs_mul, abs_of_nonneg hγ]
  exact mul_le_of_le_one_left (abs_nonneg m) hu

end PhaseThree

#print axioms PhaseThree.opposite_hinge
#print axioms PhaseThree.hinge_offset
#print axioms PhaseThree.mirrored_fit
#print axioms PhaseThree.net_trade_restriction
#print axioms PhaseThree.stock_services_reparam

#print axioms PhaseThree.common_signed_floor

#print axioms PhaseThree.fiscal_residual_reparam
#print axioms PhaseThree.weighted_lad_residual
#print axioms PhaseThree.bounded_shrink

import Stage1
open MeasureTheory
namespace Baragar.Independent
open Stage1 Stage1.Exponent
open scoped BigOperators

/-- Slightly coarser count suffices since 14388.1 * 2^(3/50) < 15000. -/
theorem reserve : (143881/10:ℝ) * 2^a ≤ 15000 := by
  apply le_of_pow_le_pow_left₀ (n := 50) (by decide) (by norm_num)
  rw [mul_pow, ← Real.rpow_mul_natCast (by norm_num : (0:ℝ) ≤ 2),
    show a * (50:ℕ) = ((3:ℕ):ℝ) by norm_num [a], Real.rpow_natCast]
  norm_num

theorem relaxed_m {p d : ℕ} (hp : 3 ≤ p) (odd : p%2 = 1)
    (hd : 0 < d) (cut : 2*d < p-1)
    (u : Divisor.Mode.maximal.area ≤ 7193) :
    (m p d:ℝ) ≤ 15000 * (d:ℝ)^a * ((p:ℝ)+1)^η := by
  have hh : 2 * (Divisor.Mode.maximal.area + 1/20) +
      2*Divisor.Mode.maximal.remainder ≤ 143881/10 := by
    rw [Divisor.Mode.remainder]
    linarith
  have hx : 0 < 2*(d:ℝ) := by positivity
  have ht : (M p (2*d):ℝ) ≤ 143881/10 * (2*(d:ℝ))^a * ((p:ℝ)+1)^η :=
    (Divisor.Mode.maximal.count_pair hp odd hx (fun _ => by exact_mod_cast cut)).trans
      (mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_right hh (by positivity)) (by positivity))
  rw [Real.mul_rpow (by norm_num : (0:ℝ) ≤ 2) (Nat.cast_nonneg d), ← mul_assoc] at ht
  exact ((Nat.cast_le.mpr (m_le_M odd d)).trans ht).trans
    (mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_right reserve
      (Real.rpow_nonneg (Nat.cast_nonneg _) _)) (by positivity))

theorem relaxed_upper {p : ℕ} [Fact p.Prime] (hp : p₀ ≤ p)
    (u : Divisor.Mode.maximal.area ≤ 7193) : ConnectedAt p := by
  have hl : 3 < p := by have := p₀_large; omega
  have odd := (Fact.out : p.Prime).eq_two_or_odd.resolve_left (by omega)
  obtain ⟨C,hc⟩ := large_component hp
  apply hc.component.connected hl
  by_contra hn
  have ne := Finset.nonempty_iff_ne_empty.mpr hn
  have hd := maxHalf_pos ne
  have hm := relaxed_m hl.le odd hd (hc.cut hl ne) u
  have hg := hc.mass (by omega) ne (hc.characteristic_large hp ne)
  have h := (inequality_A hl.le hd hg).trans_le
    (eliminate_d (by exact_mod_cast hd) (by positivity) (Nat.cast_nonneg _)
      (R_nonneg _ _) (d_lt hg) hm (R_bound_direct hl.le odd hd))
  have hp' : (0:ℝ) < p := by exact_mod_cast (show 0 < p by omega)
  have h₁ : 1 < ratio p := (one_lt_div (pow_pos hp' 2)).mpr h
  have h₂ : ratio p < 98/100 := ratio_lt (by exact_mod_cast hp)
  linarith only [h₁,h₂]

theorem relaxed_all (signed : Signed) (u : Divisor.Mode.maximal.area ≤ 7193) :
    ∀ p : ℕ, p.Prime → ClassicalConnectedAt p := by
  intro p hp
  by_cases h : p ≤ 393
  · exact classical_small_all hp h
  apply classical_of_normalized hp (by omega)
  by_cases high : p₀ ≤ p
  · letI : Fact p.Prime := ⟨hp⟩
    exact relaxed_upper high u
  exact connected_ledger hp (by omega) ((lt_of_not_ge high).trans overlap).le signed

theorem relaxed_cells (signed : Signed) (u : Divisor.Mode.maximal.Cells 7193) :
    ∀ p : ℕ, p.Prime → ClassicalConnectedAt p :=
  relaxed_all signed u.area_le

/-- Arbitrary ordered interior boundaries permit exactly represented binary endpoints. -/
theorem five_intervals (signed : Signed) (a b c d : ℝ)
    (h0 : (∫ w in (0:ℝ)..a, Divisor.Mode.maximal.envelope w) ≤ 6790)
    (h1 : (∫ w in a..b, Divisor.Mode.maximal.envelope w) ≤ 5)
    (h2 : (∫ w in b..c, Divisor.Mode.maximal.envelope w) ≤ 61)
    (h3 : (∫ w in c..d, Divisor.Mode.maximal.envelope w) ≤ 279)
    (h4 : (∫ w in d..6400, Divisor.Mode.maximal.envelope w) ≤ 9) :
    ∀ p : ℕ, p.Prime → ClassicalConnectedAt p := by
  apply relaxed_all signed
  unfold Divisor.Mode.area
  have hi (x y : ℝ) := Divisor.Mode.envelope_continuous .maximal |>.intervalIntegrable x y (μ := MeasureTheory.volume)
  have hh := add_le_add (add_le_add (add_le_add (add_le_add h0 h1) h2) h3) h4
  rw [intervalIntegral.integral_add_adjacent_intervals (hi 0 a) (hi a b),
      intervalIntegral.integral_add_adjacent_intervals (hi 0 b) (hi b c),
      intervalIntegral.integral_add_adjacent_intervals (hi 0 c) (hi c d),
      intervalIntegral.integral_add_adjacent_intervals (hi 0 d) (hi d 6400)] at hh
  exact hh.trans (by norm_num)

end Baragar.Independent
open Baragar.Independent
#check relaxed_upper
#check relaxed_all
#check relaxed_cells
#print axioms relaxed_cells
#check five_intervals
#print axioms five_intervals
#print axioms relaxed_upper
#print axioms relaxed_all

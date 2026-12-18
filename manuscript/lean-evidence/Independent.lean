import Baragar.Stage1.Nonsplit
import Baragar.Stage1.SplitCore
import Baragar.Stage1.FourChen

namespace Baragar.Independent
open Stage1
variable {p : ℕ} [Fact p.Prime] {C : Finset (Point p)}

omit [Fact p.Prime] in
/-- Transport the whole sign fibre backwards through a Γ₀ word.
No sign move is a generator of that word. -/
private theorem pull {a b : Point p} (h : Stage1.Gamma a b)
    (hc : GammaComponent C) (hb : ∀ i, flip i b ∈ C) : ∀ i, flip i a ∈ C := by
  induction h with
  | refl => exact hb
  | @move u _ j ih =>
    apply ih
    intro i
    have ht := hc.vStable j _ (hb i)
    simpa only [flip_vieta, vieta_vieta] using ht
  | @perm u _ j ih =>
    apply ih
    intro i
    have ht := hc.permStable j _ (hb (Stage1.Gamma.relabel j i))
    have r : Stage1.Gamma.relabel j (Stage1.Gamma.relabel j i) = i := by
      cases i <;> cases j <;> rfl
    simpa only [flip_swap, swap_swap, r] using ht

/-- Only first-coordinate primitive fibres are required. -/
theorem stable_from_primitive (hp : 7 ≤ p) (hc : GammaComponent C)
    (cover : ∀ t : Point p, Primitive t.val.x → t ∈ C) :
    SignStable C ∧ SignStable (Cage.outside C) := by
  obtain ⟨a,ha,hn⟩ := both_primitive (p := p) (by omega)
  obtain ⟨ha₀,har⟩ := regular_primitive hp ha
  have hreg : 4 - a^2 ≠ 0 := fun he => har (parabolic_iff_square.mpr (sub_eq_zero.mp he).symm)
  have odd := (Fact.out : p.Prime).eq_two_or_odd.resolve_left (by omega)
  obtain ⟨y,z,hyz⟩ := Transport.exists_trace_fiber (F := ZMod p) (by rw [ZMod.card]; exact odd) hreg
  let q : Point p := ⟨⟨a,y,z⟩,hyz,fun e => ha₀ (congrArg Triple.x e)⟩
  have hall (i : Move) : flip i q ∈ C := by
    apply cover
    cases i with
    | x => exact ha
    | y => exact hn
    | z => exact hn
  have hs : SignStable C := fun i t ht => pull (hc.path ht (cover q ha)) hc hall i
  refine ⟨hs, ?_⟩
  intro i t ht
  apply mem_outside.mpr
  intro hbad
  exact mem_outside.mp ht (by simpa only [flip_flip] using hs i _ hbad)

theorem outside_e1 (hp : 7 ≤ p) (hc : GammaComponent C)
    (cover : ∀ t : Point p, Primitive t.val.x → t ∈ C) :
    4*p ∣ (Cage.outside C).card := by
  have hs := (stable_from_primitive hp hc cover).2
  have h4 := four_dvd_of_free hs (signFree_of_odd (two_ne (by omega)) _)
  have hprime := chen hc.vStable.outside
  have cop : Nat.Coprime 2 p := Nat.coprime_two_left.mpr
    (Nat.odd_iff.mpr ((Fact.out : p.Prime).eq_two_or_odd.resolve_left (by omega)))
  exact (show Nat.Coprime 4 p from cop.pow_left 2).mul_dvd_of_dvd_of_dvd h4 hprime

end Baragar.Independent
#check Baragar.Independent.stable_from_primitive
#print axioms Baragar.Independent.stable_from_primitive
#check Baragar.Independent.outside_e1
#print axioms Baragar.Independent.outside_e1

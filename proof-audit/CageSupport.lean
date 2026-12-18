import Baragar.GraphTransport
import Mathlib.Data.Nat.Prime.Basic
import Mathlib.GroupTheory.GroupAction.Quotient

namespace Baragar.CageSupport

private theorem zero_of_neg_eq {p : ℕ} [Fact p.Prime] (hp : 2 < p)
    {a : ZMod p} (h : -a = a) : a = 0 := by
  have hn : (2 : ZMod p) ≠ 0 := by
    intro hz
    exact (Nat.not_dvd_of_pos_of_lt (by decide : 0 < 2) hp)
      ((ZMod.natCast_eq_zero_iff 2 p).mp hz)
  have hsum : (2 : ZMod p) * a = 0 := by
    rw [two_mul]
    exact (congrArg (· + a) h).symm.trans (neg_add_cancel a)
  exact (mul_eq_zero.mp hsum).resolve_left hn

/-- No nonidentity even sign change fixes a nonorigin Markoff point. -/
theorem twist_fixed_iff {p : ℕ} [Fact p.Prime] (hp : 2 < p)
    (a : Point p) (s : Transport.EvenSign) :
    Transport.twist s (ambient a) = ambient a ↔ s = .one := by
  constructor
  · intro h
    rcases a with ⟨⟨x,y,z⟩, ha, hn⟩
    change x^2+y^2+z^2=x*y*z at ha
    cases s with
    | one => rfl
    | x =>
      have hy := zero_of_neg_eq hp (congrArg Transport.Triple.y h)
      have hz := zero_of_neg_eq hp (congrArg Transport.Triple.z h)
      change y = 0 at hy
      change z = 0 at hz
      rw [hy,hz] at ha
      have hx : x = 0 := by simpa using ha
      exact (hn (by simp [Triple.origin,hx,hy,hz])).elim
    | y =>
      have hx := zero_of_neg_eq hp (congrArg Transport.Triple.x h)
      have hz := zero_of_neg_eq hp (congrArg Transport.Triple.z h)
      change x = 0 at hx
      change z = 0 at hz
      rw [hx,hz] at ha
      have hy : y = 0 := by simpa using ha
      exact (hn (by simp [Triple.origin,hx,hy,hz])).elim
    | z =>
      have hx := zero_of_neg_eq hp (congrArg Transport.Triple.x h)
      have hy := zero_of_neg_eq hp (congrArg Transport.Triple.y h)
      change x = 0 at hx
      change y = 0 at hy
      rw [hx,hy] at ha
      have hz : z = 0 := by simpa using ha
      exact (hn (by simp [Triple.origin,hx,hy,hz])).elim
  · intro h
    subst s
    rfl

theorem four_mul_prime_dvd {p n : ℕ} (pp : p.Prime) (hp : 2 < p)
    (h4 : 4 ∣ n) (hc : p ∣ n) : 4*p ∣ n := by
  have h2 : p.Coprime 2 := (pp.coprime_iff_not_dvd.mpr fun h =>
    (Nat.not_dvd_of_pos_of_lt (by decide : 0 < 2) hp) h)
  have h4p : p.Coprime 4 := by
    simpa using h2.pow_right 2
  exact h4p.symm.mul_dvd_of_dvd_of_dvd h4 hc

end Baragar.CageSupport

#print axioms Baragar.CageSupport.twist_fixed_iff
#print axioms Baragar.CageSupport.four_mul_prime_dvd

namespace Baragar.CageSupport
open scoped BigOperators
open Baragar.Transport (EvenSign)

private instance : Group EvenSign where
  mul := EvenSign.mul
  mul_assoc a b c := by cases a <;> cases b <;> cases c <;> rfl
  one := .one
  one_mul a := by cases a <;> rfl
  mul_one a := by cases a <;> rfl
  inv a := a
  inv_mul_cancel a := by cases a <;> rfl

private instance : Fintype EvenSign where
  elems := {EvenSign.one, EvenSign.x, EvenSign.y, EvenSign.z}
  complete a := by cases a <;> simp

private theorem sign_card : Fintype.card EvenSign = 4 := by decide

private theorem twist_mul {K : Type*} [CommRing K] (s t : EvenSign)
    (a : Transport.Triple K) :
    Transport.twist (s * t) a = Transport.twist s (Transport.twist t a) := by
  cases s <;> cases t <;> cases a <;> simp [HMul.hMul, Mul.mul, EvenSign.mul, Transport.twist]

/-- Any sign-stable finite set of nonorigin Markoff points has cardinality a
multiple of four; neither freeness on Vieta orbit classes nor Hasse–Weil is
needed. We phrase membership using the ambient coordinates. -/
theorem sign_stable_card {p : ℕ} [Fact p.Prime] (hp : 2 < p)
    (B : Finset (Transport.Triple (ZMod p)))
    (valid : ∀ b ∈ B, ∃ a : Point p, ambient a = b)
    (stable : ∀ (s : EvenSign) (b), b ∈ B → Transport.twist s b ∈ B) :
    4 ∣ B.card := by
  classical
  let X := {b // b ∈ B}
  letI : MulAction EvenSign X := {
    smul := fun s b => ⟨Transport.twist s b.1, stable s b.1 b.2⟩
    one_smul := fun b => Subtype.ext rfl
    mul_smul := fun s t b => Subtype.ext (twist_mul s t b.1) }
  letI (s : EvenSign) : Fintype (MulAction.fixedBy X s) := Fintype.ofFinite _
  letI : Fintype (Quotient (MulAction.orbitRel EvenSign X)) := Fintype.ofFinite _
  have hcard : Fintype.card (MulAction.fixedBy X (1 : EvenSign)) = B.card := by
    let e : MulAction.fixedBy X (1 : EvenSign) ≃ X :=
      ⟨fun a => a.1, fun b => ⟨b, one_smul EvenSign b⟩,
        fun a => Subtype.ext rfl, fun b => rfl⟩
    exact (Fintype.card_congr e).trans (Fintype.card_coe B)
  have hzero (s : EvenSign) (hs : s ≠ 1) : Fintype.card (MulAction.fixedBy X s) = 0 := by
    haveI : IsEmpty (MulAction.fixedBy X s) := ⟨fun a => by
      obtain ⟨b, hb⟩ := valid a.1.1 a.1.2
      have hh : Transport.twist s a.1.1 = a.1.1 :=
        congrArg Subtype.val (show s • a.1 = a.1 from a.2)
      rw [← hb] at hh
      exact hs ((twist_fixed_iff hp b s).mp hh)⟩
    exact Fintype.card_of_isEmpty
  have hburn := MulAction.sum_card_fixedBy_eq_card_orbits_mul_card_group EvenSign X
  rw [Finset.sum_eq_single (1 : EvenSign) (fun s _ hs => hzero s hs)
        (fun h => (h (Finset.mem_univ _)).elim), hcard, sign_card] at hburn
  exact ⟨_, hburn.trans (Nat.mul_comm _ _)⟩

/-- The elementary bridge to the upper-range cutoff, once p-divisibility
and sign-stability of the actual complement have been proved. -/
theorem four_mul_prime_dvd_sign_stable {p : ℕ} [hp : Fact p.Prime] (h : 2 < p)
    (B : Finset (Transport.Triple (ZMod p)))
    (valid : ∀ b ∈ B, ∃ a : Point p, ambient a = b)
    (stable : ∀ (s : EvenSign) (b), b ∈ B → Transport.twist s b ∈ B)
    (prime_div : p ∣ B.card) : 4*p ∣ B.card :=
  four_mul_prime_dvd hp.out h (sign_stable_card h B valid stable) prime_div


/-- Tang-free last step of the complement lower bound. -/
theorem lower_bound_sign_stable {p : ℕ} [Fact p.Prime] (h : 2 < p)
    (B : Finset (Transport.Triple (ZMod p)))
    (valid : ∀ b ∈ B, ∃ a : Point p, ambient a = b)
    (stable : ∀ (s : EvenSign) (b), b ∈ B → Transport.twist s b ∈ B)
    (prime_div : p ∣ B.card) (hne : B.Nonempty) : 4*p ≤ B.card :=
  Nat.le_of_dvd hne.card_pos (four_mul_prime_dvd_sign_stable h B valid stable prime_div)

end Baragar.CageSupport

#print axioms Baragar.CageSupport.sign_stable_card
#print axioms Baragar.CageSupport.four_mul_prime_dvd_sign_stable

#print axioms Baragar.CageSupport.lower_bound_sign_stable

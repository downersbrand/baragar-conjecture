import Baragar.Cage
import Baragar.FiniteRoute
import Baragar.Integral
import Baragar.Lower
import Baragar.Middle

namespace Baragar

def CertifiedAt (p : ℕ) : Prop := ∃ hp : p.Prime, ∃ K, @FiniteRoute.HasRows p K ⟨hp⟩

/-- Data for the frozen lower proof. `classify` includes type-closed and residual
branches. No concrete certificate tape is evaluated in this project. -/
structure FrozenInput (P Q : Type) where
  small : ∀ p, p.Prime → 5 ≤ p → p ≤ 200 → ConnectedAt p
  leaves : List (Lower.LeafTape P Q)
  primeCheck : ℕ → P → Bool
  pointCheck : ℕ → Q → Bool
  primeSound : ∀ n u, primeCheck n u = true → n.Prime
  pointSound : ∀ n v, n.Prime → pointCheck n v = true → CertifiedAt n
  accepted : Lower.checkFrozen primeCheck pointCheck leaves = true
  classify : ∀ p, p.Prime → 200 < p → p ≤ Endpoints.lower →
    CertifiedAt p ∨ ∃ t ∈ leaves, t.cylinder.contains p = true

structure MiddleInput where
  exclusion : ∀ p s, p.Prime → Middle.Compatible s p → Endpoints.lower < p →
    p ≤ Endpoints.ledgerCeiling → ¬ Middle.Omitted s p
  rowInputs : ∀ {p : ℕ} [Fact p.Prime] (s : Middle.Side) (t : Middle.Entry),
    Middle.Compatible s p → t ∈ Middle.urRows s ++ Middle.d2Rows s →
    Middle.Fits s p t.kind t.param → 3 ≤ t.level → 2*t.level+1 < p →
    200 < p → t.badMax < p → FiniteRoute.HasRows p t.level

private theorem chooseSide {p : ℕ} (hp : p.Prime) (h5 : 5 ≤ p) :
    ∃ s, Middle.Compatible s p := by
  have hodd := hp.eq_two_or_odd.resolve_left (by omega)
  by_cases h : p % 4 = 1
  · exact ⟨.minus, h⟩
  · refine ⟨.plus, ?_⟩
    change p % 4 = 3
    omega

theorem lower_from_inputs {P Q : Type} (l : FrozenInput P Q) {p : ℕ} (hp : p.Prime)
    (h5 : 5 ≤ p) (hlo : p ≤ Endpoints.lower) : ConnectedAt p := by
  by_cases hs : p ≤ 200
  · exact l.small p hp h5 hs
  have hlarge := Nat.lt_of_not_ge hs
  have hc : CertifiedAt p := by
    rcases l.classify p hp hlarge hlo with h | leaf
    · exact h
    · obtain ⟨_, _, _, _, _, _, hpoint⟩ :=
        Lower.checkFrozen_prime l.primeSound l.pointSound l.accepted hp hlo leaf
      exact hpoint
  obtain ⟨hprime, K, rows⟩ := hc
  letI : Fact p.Prime := ⟨hprime⟩
  exact FiniteRoute.connected_of_certified_rows rows

theorem middle_from_inputs (m : MiddleInput) {p : ℕ} (hp : p.Prime)
    (h5 : 5 ≤ p) (hl : Endpoints.lower < p) (hr : p ≤ Endpoints.ledgerCeiling) : ConnectedAt p := by
  letI : Fact p.Prime := ⟨hp⟩
  obtain ⟨s, hs⟩ := chooseSide hp h5
  obtain ⟨t, ht, hfit, hk, hchar, h200, hbad⟩ :=
    Middle.middle_route hs hp hl hr (m.exclusion p s hp hs hl hr)
  exact FiniteRoute.connected_of_certified_rows
    (m.rowInputs s t hs ht hfit hk hchar h200 hbad)

/-- Conditional assembly. The analytic route already starts below the G6 ledger
ceiling. The bounded middle enumeration is never extended to the rounded decimal. -/
theorem connectedAt_of_research_inputs {P Q : Type} (l : FrozenInput P Q) (m : MiddleInput)
    (upper : ∀ (p : ℕ) [Fact p.Prime], Endpoints.analyticCut ≤ p → Nonempty (Cage.AnalyticInput p))
    {p : ℕ} (hp : p.Prime) (h5 : 5 ≤ p) : ConnectedAt p := by
  by_cases hl : p ≤ Endpoints.lower
  · exact lower_from_inputs l hp h5 hl
  by_cases hm : p ≤ Endpoints.ledgerCeiling
  · exact middle_from_inputs m hp h5 (by omega) hm
  · letI : Fact p.Prime := ⟨hp⟩
    have hr : (Endpoints.ledgerCeiling : ℝ) < p := by exact_mod_cast Nat.lt_of_not_ge hm
    have ha := (Endpoints.analyticCut_lt_ledgerCeiling.trans hr).le
    obtain ⟨data⟩ := upper p ha
    exact Cage.connected_of_analytic (by omega) ha data

/-- The classical equation includes the exceptional primes two and three. -/
theorem classicalConnectedAt_of_research_inputs {P Q : Type} (l : FrozenInput P Q)
    (m : MiddleInput)
    (upper : ∀ (p : ℕ) [Fact p.Prime], Endpoints.analyticCut ≤ p → Nonempty (Cage.AnalyticInput p)) :
    ∀ p : ℕ, p.Prime → ClassicalConnectedAt p := by
  apply classical_all_primes
  intro p hp hlt
  have hodd := hp.eq_two_or_odd.resolve_left (by omega)
  exact connectedAt_of_research_inputs l m upper hp (by omega)

/-- Strong approximation for positive integer triples, under the same three inputs. -/
theorem strongApprox_of_research_inputs {P Q : Type} (l : FrozenInput P Q) (m : MiddleInput)
    (upper : ∀ (p : ℕ) [Fact p.Prime], Endpoints.analyticCut ≤ p → Nonempty (Cage.AnalyticInput p))
    {p : ℕ} (hp : p.Prime) : Integral.StrongApproxAt p :=
  Integral.strongApprox_of_connected (classicalConnectedAt_of_research_inputs l m upper p hp)

end Baragar

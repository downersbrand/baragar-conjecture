import Baragar.Graph
import Baragar.Endpoints
import Baragar.Upper

namespace Baragar.Cage

def coordinates {p : ℕ} (a : Point p) : List (ZMod p) := [a.val.x, a.val.y, a.val.z]

/-- A single orbit under Vieta moves and permutations admits this normal form:
choose a permutation of the initial coordinates, then follow a Vieta word. -/
def SingleOrbitUpToPerm {p : ℕ} (c : Finset (Point p)) : Prop :=
  ∀ a ∈ c, ∀ b ∈ c, ∃ u : Point p, (coordinates a).Perm (coordinates u) ∧ Orbit u b

private theorem permuted_diagonal {p : ℕ} (hp : 3 < p) (u : Point p)
    (h : (coordinates (diagonalPoint hp)).Perm (coordinates u)) : u = diagonalPoint hp := by
  have hcoord (x : ZMod p) (hx : x ∈ coordinates u) : x = 3 := by
    have ht := h.mem_iff.mpr hx
    simpa [coordinates, diagonalPoint] using ht
  obtain ⟨⟨x,y,z⟩, hu⟩ := u
  have hx : x = 3 := hcoord x (by simp [coordinates])
  have hy : y = 3 := hcoord y (by simp [coordinates])
  have hz : z = 3 := hcoord z (by simp [coordinates])
  apply Subtype.ext
  subst x; subst y; subst z; rfl

noncomputable def outside {p : ℕ} [Fact p.Prime] (c : Finset (Point p)) : Finset (Point p) := by
  classical exact Finset.univ \ c

theorem connected_of_empty {p : ℕ} [Fact p.Prime] (hp : 3 < p) {c : Finset (Point p)}
    (hc : SingleOrbitUpToPerm c) (hempty : outside c = ∅) : ConnectedAt p := by
  classical
  have inCore (a : Point p) : a ∈ c := by
    by_contra hn
    have : a ∈ outside c := by simp [outside, hn]
    simp [hempty] at this
  refine ⟨diagonalPoint hp, fun b => ?_⟩
  obtain ⟨u, hu, hpath⟩ := hc _ (inCore _) b (inCore b)
  exact (permuted_diagonal hp u hu) ▸ hpath

/-- The graph-theoretic and geometric estimates needed for this concrete finite set.
The `h2` inequality bundles the order-specific estimates and the divisor envelopes. -/
structure AnalyticInput (p : ℕ) [Fact p.Prime] where
  cage : Finset (Point p)
  orbit : SingleOrbitUpToPerm cage
  maxOrder : ℝ
  e1 : (outside cage).Nonempty → 4*p ∣ (outside cage).card
  smallOrder : (outside cage).Nonempty → maxOrder < 10^6 → ((outside cage).card : ℝ) ≤ 125*10^21
  correctedE2 : (outside cage).Nonempty → 10^6 ≤ maxOrder →
    maxOrder ≤ (10802/100 : ℝ) * (Upper.Mbound p maxOrder)^3
  h2 : (outside cage).Nonempty → 10^6 ≤ maxOrder → 4*maxOrder^(3/2 : ℝ) < p →
    maxOrder < p-1 → maxOrder^2 ≤ Upper.H^3*(Upper.Wbound p maxOrder)^3 ∧
      ((outside cage).card : ℝ) ≤ Upper.aggregateAt p maxOrder

theorem connected_of_analytic {p : ℕ} [Fact p.Prime] (hp : 3 < p)
    (hcut : Endpoints.analyticCut ≤ p) (data : AnalyticInput p) : ConnectedAt p := by
  classical
  apply connected_of_empty hp data.orbit
  by_contra hn
  have hne : (outside data.cage).Nonempty := Finset.nonempty_iff_ne_empty.mpr hn
  have size : 4*p ≤ (outside data.cage).card := Nat.le_of_dvd hne.card_pos (data.e1 hne)
  apply Upper.e1_e2_h2_endgame (t := data.maxOrder) (card := ((outside data.cage).card : ℝ)) hcut
    (by exact_mod_cast size) (data.smallOrder hne) (data.correctedE2 hne) (data.h2 hne)

end Baragar.Cage

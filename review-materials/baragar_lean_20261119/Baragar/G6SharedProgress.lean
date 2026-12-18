import Baragar.G6CRTProgress
import Baragar.G6SharedK42Exact
import Baragar.G6SharedK45Exact
import Baragar.G6SharedK48Exact

namespace Baragar.G6SharedProgress

open Middle G6ArchivedMiddle

def proved : Side → List Entry
  | .minus => [G6SharedMinusR7RowsData.entry, G6SharedMinusR5Data.entry, G6SharedMinusR3.entry]
  | .plus => []

theorem proved_exact {s : Side} {t : Entry} (h : t ∈ proved s) : Exact s t := by
  cases s
  · simp only [proved, List.mem_cons, List.not_mem_nil, or_false] at h
    rcases h with rfl | rfl | rfl
    · exact G6SharedK42.exact
    · exact G6SharedK45.exact
    · exact G6SharedK48.exact
  · simp [proved] at h

def remaining (s : Side) : List Entry :=
  (G6CRTProgress.remaining s).filter fun t => !(proved s).contains t

theorem counts :
    (remaining .minus).length = 78 ∧ (remaining .plus).length = 78 ∧
    G6Known.signedSlots (remaining .minus) + G6Known.signedSlots (remaining .plus) = 756 := by
  decide +kernel

theorem proved_mem (s : Side) : ∀ t ∈ proved s, t ∈ G6CRTProgress.remaining s := by
  cases s <;> decide +kernel

/-- The shared CRT proofs discharge the newly checked types in the existing
middle-interval theorem. All other premises are the earlier exact bindings. -/
theorem connected {p : ℕ} (hp : p.Prime) (lo : Endpoints.lower < p)
    (hi : p ≤ Endpoints.ledgerCeiling)
    (signed : ∀ t ∈ remaining (sideOf p), Exact (sideOf p) t) :
    ConnectedAt p := by
  apply G6CRTProgress.connected hp lo hi
  intro t ht
  by_cases done : t ∈ proved (sideOf p)
  · exact proved_exact done
  · exact signed t (by simp [remaining, ht, done])

end Baragar.G6SharedProgress

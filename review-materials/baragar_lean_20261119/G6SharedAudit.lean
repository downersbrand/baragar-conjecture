import Baragar.G6SharedReplay
import Baragar.G6SharedPrimes
import Baragar.G6SharedProgress
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean Elab Command

private def verifyDependencies (root : Name) (uses : List Name) : CommandElabM Unit := do
  let env ← getEnv
  unless (env.find? root).isSome do throwError m!"missing {root}"
  let (_, state) := ((CollectAxioms.collect root).run env).run {}
  for dep in uses do
    unless state.visited.contains dep do throwError m!"missing dependency {dep} of {root}"
  for ax in state.axioms do
    unless [`propext, `Quot.sound, `Classical.choice].contains ax do
      throwError m!"unexpected axiom {ax} of {root}"
  logInfo m!"PASS {root}, {uses.length} dependencies, {state.axioms}"

run_cmd do
  verifyDependencies `Baragar.G6SharedPackedLU.sound [`Baragar.G6SharedPacked.dot_matches_sound]
  verifyDependencies `Baragar.G6SharedReplay.Packet.sound
    [`Baragar.G6SharedPackedLU.sound, `Baragar.G6SharedElimination.checkSolutions_sound]
  verifyDependencies `Baragar.G6SharedReplay.signed
    [`Baragar.G6SharedReplay.Packet.sound, `Baragar.G6CRTData.Table.unique,
     `Baragar.G6CRTHeight.descriptorHeights_le]
  verifyDependencies `Baragar.G6SharedPrimes.primesValid []
  verifyDependencies `Baragar.G6SharedK42.exact
    [`Baragar.G6SharedReplay.signed, `Baragar.G6SharedMinusR7Rows.literal_entries]
  verifyDependencies `Baragar.G6SharedK45.exact
    [`Baragar.G6SharedReplay.signed, `Baragar.G6SharedMinusR5.literal_entries_of_atoms]
  verifyDependencies `Baragar.G6SharedK48.exact
    [`Baragar.G6SharedReplay.signed, `Baragar.G6SharedMinusR3.Fast.literal_entries]
  verifyDependencies `Baragar.G6SharedProgress.connected
    [`Baragar.G6CRTProgress.connected, `Baragar.G6SharedProgress.proved_exact,
     `Baragar.GreenAllDepths.unit_of_fit]

open Baragar G6CRTElimination G6SharedPackedLU

private def swapped : Dense 2 := ⟨[⟨[0,1], rfl⟩, ⟨[1,0], rfl⟩], rfl⟩
private def identity : Dense 2 := ⟨[⟨[1,0], rfl⟩, ⟨[0,1], rfl⟩], rfl⟩
private def swapCertificate : Certificate 2 := ⟨[(0,1)], identity, identity⟩

example : G6SharedPackedLU.check 7 swapped swapCertificate 6 = true := by decide +kernel
example : G6SharedPackedLU.check 7 swapped swapCertificate 1 = false := by decide +kernel
example : G6SharedPackedLU.check 7 swapped {swapCertificate with swaps := []} 1 = false := by decide +kernel

#check Baragar.G6SharedProgress.counts
#check @Baragar.G6SharedProgress.connected

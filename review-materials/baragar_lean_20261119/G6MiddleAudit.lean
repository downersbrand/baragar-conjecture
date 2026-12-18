import Baragar.G6ArchivedMiddle
import Baragar.G6MatchSmall
import Baragar.G6D2ConcreteBinding
import Baragar.G6SelectorRowsBorder
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean Elab Command

private def audit (root : Name) (needs avoids : List Name) : CommandElabM Unit := do
  let env ← getEnv
  let (_, state) := ((CollectAxioms.collect root).run env).run {}
  unless (env.find? root).isSome do throwError m!"missing {root}"
  for n in needs do
    unless state.visited.contains n do throwError m!"{root} did not use {n}"
  for n in avoids do
    if state.visited.contains n then throwError m!"unexpected dependency {n} of {root}"
  for n in state.axioms do
    unless [`propext, `Classical.choice, `Quot.sound].contains n do
      throwError m!"unexpected axiom {n} of {root}"
  logInfo m!"PASS {root}, dependencies {needs.length}, exclusions {avoids.length}, axioms {state.axioms}"

run_cmd do
  audit `Baragar.G6Middle.cover
    [`Baragar.G6MinusCover.not_omitted, `Baragar.G6PlusCover.not_omitted]
    [`Baragar.G6Remaining.Binding, `Baragar.MiddleInput.exclusion]
  audit `Baragar.G6Remaining.middleInput
    [`Baragar.G6Middle.exclusion, `Baragar.G6Minor.ur_not_dvd, `Baragar.G6Minor.d2_not_dvd,
     `Baragar.G6Finite.factorization, `Baragar.GreenAllDepths.unit_of_fit] []
  audit `Baragar.G6Known.connected_of_class
    [`Baragar.G6Matrix.PlusU5.signed_values, `Baragar.G6Matrix.PlusU7.signed_values,
     `Baragar.G6Matrix.MinusU5.signed_values, `Baragar.G6D2Concrete.Plus10.witness_mem,
     `Baragar.GreenAllDepths.unit_of_fit]
    [`Baragar.MiddleInput.rowInputs, `Baragar.G6Remaining.Binding]
  audit `Baragar.G6Remaining.connected
    [`Baragar.G6CoverageRows.coverage_table, `Baragar.G6Minor.ur_gcd_mem,
     `Baragar.G6Minor.d2_gcd_mem] []
  audit `Baragar.G6SelectorRows.typedEntry_eq_canonical [] []
  audit `Baragar.G6SelectorRows.typedFive_eq_fiveValues [] []
  audit `Baragar.G6Matrix.MinusU5.archive_binding [] []
  audit `Baragar.G6Matrix.PlusU5.archive_binding [] []
  audit `Baragar.G6Matrix.PlusU7.archive_binding [] []
  audit `Baragar.G6D2Concrete.Plus10.archive_binding [] []
  audit `Baragar.G6MatchSmall.matchPlusU5
    [`Baragar.G6SelectorRows.typedFive_spec, `Baragar.G6Matrix.PlusU5.signed_values] []
  audit `Baragar.G6MatchSmall.matchPlusU7
    [`Baragar.G6SelectorRows.typedFive_spec, `Baragar.G6Matrix.PlusU7.signed_values] []
  audit `Baragar.G6MatchSmall.matchMinusU5
    [`Baragar.G6SelectorRows.typedFive_spec, `Baragar.G6Matrix.MinusU5.signed_values] []
  audit `Baragar.G6ArchivedMiddle.middleInput
    [`Baragar.G6SelectorRows.SavedFiveMatch.binding, `Baragar.G6Minor.ur_not_dvd,
     `Baragar.G6Middle.exclusion] []

#check @Baragar.G6Middle.cover
#check @Baragar.G6Remaining.middleInput
#check @Baragar.G6Remaining.connected
#check @Baragar.G6Known.connected_of_class
#check Baragar.G6Known.class_counts
#check Baragar.G6Known.counts
#check Baragar.G6Known.signed_counts
#check Baragar.G6ArchivedMiddle.middleInput

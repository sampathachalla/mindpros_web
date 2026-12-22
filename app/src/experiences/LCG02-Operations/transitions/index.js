// LCG02 · Operational Engine. Transitions that enter or leave this group.
// Media plays through the shared src/transitions/TransitionPlayer.
export const groupTransitions = {
  "sequential": [
    "TR_LCG01_to_LCG02",
    "TR_LCG02_to_LCG03"
  ],
  "interactiveOut": [],
  "interactiveIn": [
    "S04"
  ]
}

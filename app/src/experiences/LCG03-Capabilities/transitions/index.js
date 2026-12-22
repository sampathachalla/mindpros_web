// LCG03 · Capabilities. Transitions that enter or leave this group.
// Media plays through the shared src/transitions/TransitionPlayer.
export const groupTransitions = {
  "sequential": [
    "TR_LCG02_to_LCG03",
    "TR_LCG03_to_LCG04"
  ],
  "interactiveOut": [
    "S01",
    "S02"
  ],
  "interactiveIn": [
    "S01",
    "S03"
  ]
}

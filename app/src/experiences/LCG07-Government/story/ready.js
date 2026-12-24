// LCG07 · lets the desk ask for the live world early and wait until it is drawn.
let ask
let done
export const asked = new Promise((resolve) => { ask = resolve })
const ready = new Promise((resolve) => { done = resolve })

export function askForWorld() {
  ask()
  return ready
}

export const worldReady = () => done()

// PHASE00 · The end of the zoom into the PC. The text and the topics of the overview
// come in while the camera still moves: DeskZoom.jsx shows the text over its pictures
// (PcArrival.jsx), and the overview goes on with it from the same moment.
import { useSyncExternalStore } from 'react'
import gsap from 'gsap'
import { sceneReveal } from '../../core/animation/TextMotion'

const PACE = 0.75 // of the usual speed of the text: it comes in with the camera
const FRESH = 10 // seconds in which the overview may take the text over

let arriving = false
let began = null
const listeners = new Set()
const listen = (fn) => {
  listeners.add(fn)
  return () => listeners.delete(fn)
}

export function setArriving(value) {
  if (value === arriving) return
  arriving = value
  listeners.forEach((fn) => fn())
}

export const useArriving = () => useSyncExternalStore(listen, () => arriving)

// The camera turned round before it was inside.
export function cancelArrival() {
  began = null
  setArriving(false)
}

// The text over the zoom. Returns its reveal.
export function startText(scope) {
  const reveal = overviewReveal(scope, { from: 0, to: 1, carry: () => ({ at: 0, pace: PACE }) })
  began = gsap.ticker.time
  reveal.update(0)
  return reveal
}

const READ = 2.4 // seconds until that text stands still
export const textStands = () => began === null || gsap.ticker.time - began > READ

// How far that text is, once, or null when the visitor came another way.
export function takeText() {
  const at = began === null ? Infinity : gsap.ticker.time - began
  began = null
  return at < FRESH ? { at: at * PACE, pace: PACE } : null
}

export const overviewReveal = (scope, options) => sceneReveal(scope, { label: '[data-eyebrow]', rest: ['[data-late]', '[data-marker]'], ...options })

// LCG05 · one source of truth for the product carousel (P04-C02) and its
// detail view (P04-C04): active product, which products have played their
// animation, pause state and the open detail. Kept outside React so scroll
// handlers can read it without re-rendering.
import { useSyncExternalStore } from 'react'

let state = { index: 0, played: [], paused: false, details: null }
const listeners = new Set()

function emit() {
  listeners.forEach((fn) => fn())
}

export function getProductState() {
  return state
}

export function setProductState(patch) {
  const next = { ...state, ...patch }
  if (Object.keys(patch).every((k) => next[k] === state[k])) return
  state = next
  emit()
}

export function markPlayed(index) {
  if (!state.played.includes(index)) setProductState({ played: [...state.played, index] })
}

export function subscribeProducts(fn) {
  listeners.add(fn)
  return () => listeners.delete(fn)
}

export function useProductState() {
  return useSyncExternalStore(subscribeProducts, getProductState, getProductState)
}

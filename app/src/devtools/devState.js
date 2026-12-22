// Development-only switches shared by the dev panel and the scene layers.
// In production builds nothing writes here and every flag stays false.
import { useSyncExternalStore } from 'react'

const state = { showAnchors: false, mobilePreview: false, reloadKey: 0 }
const listeners = new Set()

export function getDevState() {
  return state
}

export function setDevState(patch) {
  Object.assign(state, patch)
  listeners.forEach((fn) => fn())
}

function subscribe(fn) {
  listeners.add(fn)
  return () => listeners.delete(fn)
}

export function useDevFlag(key) {
  return useSyncExternalStore(subscribe, () => state[key], () => state[key])
}

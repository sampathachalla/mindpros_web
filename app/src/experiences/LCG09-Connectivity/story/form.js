// LCG09 · what the film may know about the form: whether a draft was prepared
// and which fields are filled. Never the answers.
import { useSyncExternalStore } from 'react'
import { FORM_AT, goTo } from './clock'

export const form = { drafted: false, filled: {} }
export const FIRST_FIELD = 'lcg09-name'

const listeners = new Set()
export function setDrafted() {
  form.drafted = true
  listeners.forEach((fn) => fn())
}
const subscribe = (fn) => {
  listeners.add(fn)
  return () => listeners.delete(fn)
}
export const useDrafted = () => useSyncExternalStore(subscribe, () => form.drafted, () => false)

// Goes to the open form and puts the cursor in it as soon as it is visible.
export function openForm() {
  goTo(FORM_AT)
  let tries = 90
  const focus = () => {
    const field = document.getElementById(FIRST_FIELD)
    if (field && getComputedStyle(field).visibility === 'visible') field.focus({ preventScroll: Boolean(field.closest('[data-floating]')) })
    else if (tries-- > 0) requestAnimationFrame(focus)
  }
  requestAnimationFrame(focus)
}

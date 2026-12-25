// LCG09 · where the picture stands on the screen, so that text and buttons can
// stand on it: positions in the film are shares of its width and height.
export const picture = { x: 0, y: 0, width: 0, height: 0 }
const listeners = new Set()

export function setPicture(rect) {
  Object.assign(picture, rect)
  listeners.forEach((fn) => fn(picture))
}

export function onPicture(fn) {
  listeners.add(fn)
  fn(picture)
  return () => listeners.delete(fn)
}

// The short ways of the film (Film.jsx sets this while it is on the page).
export const film = { clip: null }

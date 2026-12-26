// LCG06 · which picture of the film is on the screen and where, so that logos can stand on it.
const picture = { index: 0, x: 0, y: 0, width: 0, height: 0, slide: 0 } // slide: comes in from this many pixels below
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

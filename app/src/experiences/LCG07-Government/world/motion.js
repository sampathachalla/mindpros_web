// LCG07 · Positions, timings and camera of the group as plain numbers: used by
// the live 3D draft now and by the Blender scene later. Units: the monitor's
// screen is 0.9 wide and 1.6 high, centred on 0, 0, 0, facing +z.
// Every value depends only on the frame, so scrolling back retraces the way in.
import { SCREEN } from '../facade.js'
import { MARKERS } from '../group.timeline.js'

const { LCG07_M02: M02 } = MARKERS

export const GLASS = { width: 0.9, height: 1.6 }
export const toGlass = (x, y) => [(x - SCREEN.width / 2) / 640, (SCREEN.height / 2 - y) / 640]

export const mix = (a, b, t) => a + (b - a) * t
export const smooth = (from, to, v) => {
  const t = Math.min(1, Math.max(0, (v - from) / (to - from)))
  return t * t * (3 - 2 * t)
}

export const BOARD = { width: 1.8, height: 3.2, y: -1.06, z: -3.6 }

// The three planes come apart along the screen normal, then the front two
// slide aside, once they stand in front of the monitor's frame. The inner one
// goes back through the frame and keeps the building.
export function planesAt(f) {
  const apart = smooth(22, 62, f)
  const aside = smooth(42, 88, f)
  return {
    front: { x: -1.25 * aside, z: 0.34 * apart },
    middle: { x: 1.25 * aside, z: mix(-0.02, 0.14, apart) },
    inner: { x: 0, z: mix(-0.04, -3, smooth(22, 110, f)) },
  }
}

export function looksAt(f) {
  return {
    lettering: 1 - smooth(8, 26, f),
    panel: 1 - smooth(22, 50, f), // the dark screen behind the lines
    frontLines: 1 - smooth(22, 52, f),
    innerLines: 0.85 * smooth(30, 80, f),
    sparks: Math.min(1, Math.max(0, (f - 22) / 56)), // their life, 0 to 1
    signal: smooth(92, M02, f), // gold light down the board
    // The board stays hidden until the glass opens, and steps back for the text.
    fogFar: mix(mix(4.5, 14, smooth(24, 80, f)), 4, smooth(100, M02, f)),
  }
}

// Through the gap, with a small sideways move, to 2.9 in front of the building.
export function cameraAt(f) {
  const t = smooth(0, M02, f)
  return { x: 0.1 * Math.sin(Math.PI * t), y: 0, z: mix(3.42, -0.1, t) }
}

// Vertical field of view: the screen fills 87% of the height at frame 0, as in
// the last picture of the desk's zoom. Narrow screens open up to its width.
export const fovAt = (aspect) => (2 * Math.atan(Math.max(0.268, 0.164 / aspect)) * 180) / Math.PI

// How far the picture moves aside for the text, as a share of the screen.
export function shiftAt(f, stacked) {
  const t = smooth(96, 146, f)
  return stacked ? { x: 0, y: -0.2 * t } : { x: 0.2 * t, y: 0 }
}

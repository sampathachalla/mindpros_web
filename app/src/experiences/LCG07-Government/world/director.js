// LCG07 · where the camera is at any moment, worked out from the clocks only.
// Desk positions are metres in the vertical monitor's own frame (screen centre
// at 0, facing +z); world positions are the city's metres.
import { cameraB, cameraC, clamp, CUT, mix, ss, story } from '../story/clock'

export const DESK_Y = 1000 // the desk stands far above the city, in the same scene
export const PIXEL_PITCH = 0.15 // the flown-through pixel blocks, in metres
const UNIT = 0.7 / 16 // one guide unit on the real 394 x 700 mm screen, in metres
const PIXEL_DEPTH = 6.3 // the blocks stand this far behind the wallpaper camera
const RAD = Math.PI / 180
const T15 = Math.tan(15 * RAD)
const H0 = 81 / 16 // slice of the screen that fills a 16:9 view, in guide units
const { desk, wall, pitch } = story

const direction = wall.look.map((v, i) => v - wall.pos[i])
const reach = Math.hypot(...direction)
const forward = direction.map((v) => v / reach)
const sliceHeight = (aspect) => (aspect > 16 / 9 ? 9 / aspect : H0)
const fovFrom = (k) => (2 * Math.atan(k)) / RAD

export const pixelFieldPosition = wall.pos.map((v, i) => v - forward[i] * PIXEL_DEPTH)

// The webcam of the approved desk: its lens, and the way it faces.
const webcam = { aim: [0.52, 0.228, 0.338], facing: [-0.33, 0.1, 0.94], distance: 0.3 }

function deskPose(T, t, aspect) {
  const narrow = aspect < 1.2 ? 1.25 / aspect : 1
  let pos
  let look
  let fov
  if (t < 20) {
    // From the site's own zoom on the vertical monitor, straight into the centre pixel.
    const end = (14 * pitch * UNIT) / (2 * T15)
    const k = clamp((T - 1.6) / 4)
    const q = k * k * (1.6 - 0.6 * k)
    const o = 1 - ss(1.2, 4, T)
    const side = narrow > 1 ? 0 : -0.27 * ss(0, 1.1, T) * o // the title has the left half
    pos = [desk.pos[0] * o + side * 0.5, 0, Math.exp(mix(Math.log(desk.pos[2] * narrow), Math.log(end), q))]
    look = [desk.look[0] * o + side, 0, 0]
    fov = mix(desk.fov, 30, ss(0, 4, T))
  } else {
    // Out of the picture, a rest on the vertical monitor, then right to the webcam.
    const z0 = (sliceHeight(aspect) * UNIT) / (2 * T15)
    const far = Math.exp(mix(Math.log(z0), Math.log(1.45 * narrow), ss(CUT.desk, 47.4, t)))
    const go = ss(47.3, 50.3, t)
    const turn = ss(47.1, 49.6, t)
    const near = webcam.aim.map((v, i) => v + webcam.facing[i] * webcam.distance * narrow)
    pos = [near[0] * go, near[1] * go, mix(far, near[2], go)]
    look = webcam.aim.map((v, i) => v * (i < 2 ? turn : go))
    fov = mix(30, 26, go)
  }
  const focus = Math.hypot(...pos.map((v, i) => v - look[i]))
  return { pos: [pos[0], pos[1] + DESK_Y, pos[2]], look: [look[0], look[1] + DESK_Y, look[2]], fov, near: 0.004, far: 30, focus }
}

function worldPose([x, y, z, lx, ly, lz, f], aspect) {
  const wide = ss(17, 30, f)
  let k = Math.tan((f * RAD) / 2) * mix(sliceHeight(aspect) / H0, 1, wide)
  if (aspect < 1.5) k *= mix(1, Math.min(2.1, 1.5 / aspect), wide)
  return { pos: [x, y, z], look: [lx, ly, lz], fov: fovFrom(k), near: 0.3, far: 700, focus: Math.hypot(x - lx, y - ly, z - lz) }
}

// view: 'desk' (the monitor), 'pixels' (between the blocks) or 'world'.
export function viewAt(T, t, aspect) {
  if (t < CUT.pixels || t >= CUT.desk) return { view: 'desk', ...deskPose(T, t, aspect) }
  if (t < CUT.city) {
    const k = clamp((t - CUT.pixels) / (CUT.city - CUT.pixels))
    const q = 0.35 * k * k * (3 - 2 * k) + 0.65 * k
    const half = (Math.tan((wall.fov * RAD) / 2) * sliceHeight(aspect)) / 16
    const back = (PIXEL_DEPTH + (14 * PIXEL_PITCH) / (2 * half)) * (1 - q)
    const pos = wall.pos.map((v, i) => v - forward[i] * back)
    return { view: 'pixels', pos, look: pos.map((v, i) => v + forward[i] * 50), fov: fovFrom(half), near: 0.02, far: 700, focus: 50 }
  }
  return { view: 'world', ...worldPose(t < CUT.table ? cameraB(t) : cameraC(t), aspect) }
}

// Full-screen light between two views: a gold bloom at the pixels, a dip to black between hall and table.
export const flashAt = (t) => 0.5 * Math.exp(-(((t - CUT.pixels) / 0.12) ** 2)) + 0.22 * Math.exp(-(((t - 6.35) / 0.14) ** 2))
export const blackAt = (t) => ss(29.35, 29.75, t) * (1 - ss(29.85, 30.25, t))

// LCG03 + LCG04 · where the camera stands at a story time, and the light of each place.
import { cameraAt, setAt } from '../story/clock'

const RAD = Math.PI / 180
const WIDE = 1.7 // narrower pictures open the view instead of cutting the sides
// The subject stands right of the text. On the desk as on the last picture of PC-EXIT; the machines are wider.
export const shiftOf = (set) => (set === 'desk' ? 0.2 : 0.15)

// key: main light [direction, strength, colour]. rim: from behind. fog: [colour, near, far] in camera distances.
export const MOOD = {
  desk: { key: [[-0.5, 1, -0.75], 8, '#e9f0ff'], rim: [[0.6, 0.5, -1], 0.9, '#7fb2ff'], sky: 0.16, env: 0.5, fog: ['#030405', 2.2, 7] },
  codex: { key: [[-0.5, 1, 0.45], 7.5, '#fff3e4'], rim: [[0.5, 0.55, -1], 1.5, '#7dffcb'], sky: 0.16, env: 0.62, fog: ['#04100c', 1.4, 4.2] },
  work: { key: [[-0.45, 1, 0.5], 7.5, '#fff1df'], rim: [[0.6, 0.6, -1], 1.3, '#9cc4ff'], sky: 0.32, env: 0.8, fog: ['#0a111c', 1.4, 5.5] },
  dgx: { key: [[-0.4, 1, 0.35], 7, '#fff0d8'], rim: [[0.5, 0.5, -1], 1.7, '#ffcf8a'], sky: 0.14, env: 0.62, fog: ['#0a0805', 1.5, 4.4] },
}

export function aim(camera, size, T, phone) {
  const [x, y, z, tx, ty, tz, fov, blur] = cameraAt(T)
  const far = Math.hypot(x - tx, y - ty, z - tz)
  // The hand that holds the camera.
  const sway = (a, b) => (Math.sin(T * a) + Math.sin(T * a * 1.7 + b)) * 0.0016 * far
  camera.position.set(x + sway(0.7, 1), y + sway(0.9, 2), z)
  camera.lookAt(tx, ty, tz)
  const open = Math.min(2.2, Math.max(1, ((phone ? 1 : WIDE) * size.height) / size.width))
  camera.fov = (2 * Math.atan(Math.tan((fov / 2) * RAD) * open)) / RAD
  camera.near = Math.max(0.01, far * 0.012)
  // On phones the text stands at the bottom, so the subject moves up instead.
  camera.setViewOffset(size.width, size.height, phone ? 0 : -shiftOf(setAt(T).set) * size.width, phone ? 0.17 * size.height : 0, size.width, size.height)
  camera.updateMatrixWorld()
  return { far, blur, target: [tx, ty, tz] }
}

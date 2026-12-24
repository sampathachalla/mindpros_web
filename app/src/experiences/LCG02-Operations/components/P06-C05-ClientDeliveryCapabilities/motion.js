// P06-C05 · Client delivery capabilities (LCG02). Every position, moment and
// camera key of the scene, as plain numbers: the live 3D draft reads them now,
// the Blender scene takes the same ones. mm and degrees, z up, t = 0 to 1.
export const ease = (a, b, t) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)))
  return x * x * (3 - 2 * x)
}

// The card slides in closed from the right, then opens once.
const ENTER = [0, 0.085]
const OPEN = [0.095, 0.155]

// part: [x, y, z away from its place while open, moment it starts back, moment it is home]
const PARTS = {
  // Government: the power stage goes in first, in order
  power_chips: [0, 0, 36, 0.205, 0.255],
  coils: [0, 0, 50, 0.262, 0.312],
  capacitors: [0, 0, 64, 0.318, 0.368],
  power_socket: [0, 26, 40, 0.345, 0.39],
  // Enterprise: one processor, the memory around it
  graphics_chip_frame: [0, 0, 34, 0.445, 0.48],
  graphics_chip: [0, 0, 62, 0.475, 0.535],
  graphics_chip_die: [0, 0, 62, 0.475, 0.535],
  memory_chips: [0, 0, 46, 0.55, 0.605],
  control_chips: [0, 0, 40, 0.56, 0.61],
  fan_plugs: [0, 0, 40, 0.57, 0.615],
  // Healthcare: the data lines run, then everything closes round them
  spring_plate: [0, 0, -76, 0.725, 0.765],
  backplate: [0, 0, -50, 0.735, 0.775],
  display_sockets: [-12, 0, 0, 0.73, 0.765],
  slot_bracket: [-26, 0, 0, 0.74, 0.78],
  thermal_pads: [0, 0, 99, 0.73, 0.765],
  base_plate: [0, 0, 121, 0.735, 0.777],
  cold_plate: [0, 0, 147, 0.742, 0.787],
  heatpipes: [0, 0, 173, 0.75, 0.797],
  fins: [0, 0, 203, 0.757, 0.807],
  fan_1_frame: [0, 0, 261, 0.768, 0.822],
  fan_2_frame: [0, 0, 261, 0.774, 0.828],
  fan_3_frame: [0, 0, 261, 0.78, 0.834],
  fan_1_rotor: [0, 0, 307, 0.782, 0.84],
  fan_2_rotor: [0, 0, 307, 0.788, 0.846],
  fan_3_rotor: [0, 0, 307, 0.794, 0.852],
  cover: [0, 0, 421, 0.803, 0.872],
  cover_screws: [0, 0, 455, 0.812, 0.886],
}

export function offset(name, t) {
  const p = PARTS[name]
  if (!p) return [0, 0, 0]
  const k = ease(...OPEN, t) * (1 - ease(p[3], p[4], t))
  return [p[0] * k, p[1] * k, p[2] * k]
}

export const card = (t) => ({ x: 640 * (1 - ease(...ENTER, t)) ** 1.4, turn: 16 * (1 - ease(0, 0.1, t)) })

// The short light when a part of the board is home.
export function flash(name, t) {
  const home = PARTS[name]?.[4]
  if (!home || home > 0.7) return 0
  return ease(home - 0.006, home + 0.004, t) * (1 - ease(home + 0.01, home + 0.03, t))
}

export const dataRun = (t) => ease(0.665, 0.735, t) // the data lines, outwards from the processor
export const dieGlow = (t) => ease(0.61, 0.635, t) * (1 - ease(0.8, 0.83, t))
export const spin = (t) => -20800 * Math.max(0, t - 0.875) ** 1.5 // degrees

// t, aim x y z, distance, azimuth, elevation, shift x, lens factor on phones
const KEYS = [
  [0, 0, 0, 20, 1290, 24, 26, -0.2, 0.86],
  [0.09, 0, 0, 24, 1290, 21, 25, -0.2, 0.86],
  [0.16, -8, 0, 188, 2150, 17, 17, -0.2, 0.86], // open, all layers
  [0.19, -8, 0, 180, 2100, 15, 18, -0.2, 0.86],
  [0.27, -62, 0, 22, 850, 4, 40, -0.2, 0.8], // Government
  [0.41, -58, 0, 14, 820, -2, 43, -0.2, 0.8],
  [0.49, -34, 0, 22, 1000, 4, 44, -0.2, 0.8], // Enterprise
  [0.65, -34, 0, 8, 960, 10, 48, -0.2, 0.8],
  [0.72, -18, 0, 24, 1160, 16, 42, -0.2, 0.84], // Healthcare
  [0.8, 0, 0, 70, 1420, 20, 27, -0.2, 0.86],
  [0.89, 0, 0, 26, 1290, 26, 28, -0.2, 0.86],
  [1, 6, 6, 24, 1180, 36, 32, -0.2, 0.84],
]

// Smooth curve through the keys without overshoot: the same formula as the Blender scenes.
function curve(xs, ys, x) {
  const n = xs.length
  const d = xs.slice(1).map((v, i) => (ys[i + 1] - ys[i]) / (v - xs[i]))
  const m = xs.map((_, i) => (i === 0 || i === n - 1 || d[i - 1] * d[i] <= 0 ? 0 : (2 * d[i - 1] * d[i]) / (d[i - 1] + d[i])))
  const f = xs.slice(1).findIndex((v) => x <= v)
  const i = f < 0 ? n - 2 : f
  const h = xs[i + 1] - xs[i]
  const u = (x - xs[i]) / h
  return (1 + 2 * u) * (1 - u) ** 2 * ys[i] + u * (1 - u) ** 2 * h * m[i] + u * u * (3 - 2 * u) * ys[i + 1] + u * u * (u - 1) * h * m[i + 1]
}

const TIMES = KEYS.map((k) => k[0])
const TRACKS = KEYS[0].slice(1).map((_, i) => KEYS.map((k) => k[i + 1]))

export function cameraAt(t) {
  const [x, y, z, distance, azimuth, elevation, shift, phone] = TRACKS.map((ys) => curve(TIMES, ys, t))
  const a = (azimuth * Math.PI) / 180
  const e = (elevation * Math.PI) / 180
  return {
    aim: [x, y, z],
    eye: [x + distance * Math.sin(a) * Math.cos(e), y - distance * Math.cos(a) * Math.cos(e), z + distance * Math.sin(e)],
    shift,
    phone,
    up: 0.2, // phones: the picture sits higher, the text is below
  }
}

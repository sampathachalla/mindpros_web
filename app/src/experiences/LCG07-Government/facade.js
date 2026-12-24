// LCG07 · MON-01, the civic building in fine gold lines, and its idle light.
// Drawn once in the left monitor's 576 x 1024 pixels: the desk wallpaper
// (SVG) and the 3D glass use the same lines and the same clock, so the light
// carries on where it was when the visitor goes in.
export const SCREEN = { width: 576, height: 1024 }

const CENTER = 288
const COLUMNS = [128, 192, 256, 320, 384, 448]
const COLUMN_TOP = 470
const COLUMN_BASE = 690
const STEP_TOP = 712
const STEP_FOOT = 756

const box = (x0, y0, x1, y1) => [[x0, y0, x1, y0], [x1, y0, x1, y1], [x1, y1, x0, y1], [x0, y1, x0, y0]]
const triangle = (halfWidth, top, foot) => [
  [CENTER - halfWidth, foot, CENTER, top],
  [CENTER, top, CENTER + halfWidth, foot],
  [CENTER + halfWidth, foot, CENTER - halfWidth, foot],
]

// Line segments [x0, y0, x1, y1].
export const SEGMENTS = [
  ...triangle(204, 330, 430),
  ...triangle(150, 354, 418),
  ...box(96, 430, 480, 458),
  ...COLUMNS.flatMap((x) => [
    ...box(x - 16, 458, x + 16, COLUMN_TOP),
    [x - 11, COLUMN_TOP, x - 11, COLUMN_BASE - 10],
    [x, COLUMN_TOP + 6, x, COLUMN_BASE - 16],
    [x + 11, COLUMN_TOP, x + 11, COLUMN_BASE - 10],
    ...box(x - 16, COLUMN_BASE - 10, x + 16, COLUMN_BASE),
  ]),
  ...box(96, COLUMN_BASE, 480, STEP_TOP),
  ...box(78, STEP_TOP, 498, 734),
  ...box(60, 734, 516, STEP_FOOT),
  [CENTER, STEP_FOOT, CENTER, SCREEN.height],
]

export const LOOP_SECONDS = 6

const clamp01 = (v) => Math.min(1, Math.max(0, v))
const ease = (v) => v * v * (3 - 2 * v)

// Six points of light, one per column: together up the centre trace, apart
// along the steps, up the columns, then gone until the loop starts again.
export function lightAt(seconds) {
  const t = (seconds % LOOP_SECONDS) / LOOP_SECONDS
  const rise = ease(clamp01(t / 0.32))
  const spread = ease(clamp01((t - 0.32) / 0.2))
  const climb = ease(clamp01((t - 0.52) / 0.33))
  const fade = clamp01(t / 0.06) * (1 - ease(clamp01((t - 0.78) / 0.16)))
  return COLUMNS.map((x) => ({
    x: CENTER + (x - CENTER) * spread,
    y: climb > 0
      ? COLUMN_BASE + (COLUMN_TOP - COLUMN_BASE) * climb
      : SCREEN.height + (STEP_TOP - SCREEN.height) * rise + (COLUMN_BASE - STEP_TOP) * spread,
    // The six lie on top of each other until they spread.
    alpha: fade * (0.3 + 0.7 * spread),
  }))
}

export const idleSeconds = () => performance.now() / 1000

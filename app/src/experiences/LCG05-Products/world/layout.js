// LCG05 · 3D product world layout (P04-C02). Real-world scale in metres; the
// floor is y = 0. Each product has a showroom station 8 m apart: a large
// display that plays its story, and the product's device at true size (GLB
// models from Sculta + Blender, see devices.jsx), standing clear to the right of the display so it
// never hides the story. The camera has two poses per station: story (the
// display, readable, with a slow push-in) and device (a closer look at the
// device, whose own screen plays the same story).
const GAP = 8

// Distance at which a display of width w fills about half the frame
// (fov 32°, 16:9): visible width ≈ 1.02 × distance.
const storyDistance = (w) => w / (0.5 * 1.02)

export const STATIONS = [0, 1, 2, 3, 4].map((i) => {
  const x = i * GAP
  if (i === 0) {
    // OPS / 01 · Partner Dashboard: the operations display is the device.
    const display = { pos: [x, 1.5, 0], w: 2.4, yaw: 0 }
    const r = storyDistance(display.w)
    return {
      display,
      device: null,
      story: { look: [x, 1.5, 0], far: r, near: r * 0.86, h: 0.12 },
      macro: { look: [x + 0.25, 1.45, 0], r: r * 0.7, h: 0.08 },
    }
  }
  const display = { pos: [x - 0.2, 1.55, -0.8], w: 2.0, yaw: 0.12 }
  const r = storyDistance(display.w)
  const device = [x + 1.6, 0, 0.1]
  const macro = [
    null,
    { look: [x + 1.6, 1.2, 0.2], r: 1.8, h: 0.2 }, // kiosk screen
    { look: [x + 1.6, 1.22, 0.05], r: 1.6, h: 0.12 }, // clinical cart: panel and drawer
    { look: [x + 1.6, 1.25, 0.57], r: 1.7, h: 0.1 }, // rack front
    { look: [x + 1.6, 0.84, 0.0], r: 1.05, h: 0.16 }, // classroom desk: laptop and phone
  ][i]
  return {
    display,
    device,
    story: { look: [x - 0.2, 1.55, -0.8], far: r, near: r * 0.86, h: 0.12 },
    macro,
  }
})

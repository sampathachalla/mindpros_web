// PHASE00 · Where the zoom picture of the main monitor ends: so large that the monitor's
// screen covers the page, because the products (LCG05) open on it.
// The screen in the last zoom picture, as shares of the picture (desk.json, frontal view).
const SCREEN = { left: 0.09692, top: 0.08964, width: 0.80616, height: 0.80216 }

export function productsPlace(box) {
  const width = 1.002 * Math.max(box.width / SCREEN.width, (box.height * 16) / 9 / SCREEN.height)
  const height = (width * 9) / 16
  return {
    x: box.width / 2 - (SCREEN.left + SCREEN.width / 2) * width,
    y: box.height / 2 - (SCREEN.top + SCREEN.height / 2) * height,
    width,
    height,
  }
}

// How large the page stands on a monitor of this many pixels, so that it has its own
// size once the camera has arrived.
export function pageOnMonitor(box, monitor) {
  const { width, height } = productsPlace(box)
  return [monitor.width / (SCREEN.width * width), monitor.height / (SCREEN.height * height)]
}

// PHASE00 · Maps a flat box onto the four corners of a monitor in a rendered picture.

// CSS matrix3d (transform-origin 0 0) that takes a w x h box to the corners
// [x0,y0 .. x3,y3]: top left, top right, bottom right, bottom left, in pixels.
export function cornersToMatrix3d(w, h, [x0, y0, x1, y1, x2, y2, x3, y3]) {
  const dx1 = x1 - x2
  const dy1 = y1 - y2
  const dx2 = x3 - x2
  const dy2 = y3 - y2
  const sx = x0 - x1 + x2 - x3
  const sy = y0 - y1 + y2 - y3
  const det = dx1 * dy2 - dx2 * dy1
  const g = (sx * dy2 - dx2 * sy) / det
  const k = (dx1 * sy - sx * dy1) / det
  const m = [
    (x1 - x0 + g * x1) / w, (y1 - y0 + g * y1) / w, 0, g / w,
    (x3 - x0 + k * x3) / h, (y3 - y0 + k * y3) / h, 0, k / h,
    0, 0, 1, 0,
    x0, y0, 0, 1,
  ]
  return `matrix3d(${m.map((v) => v.toFixed(9)).join(',')})`
}

// Corners given as 0 to 1 of the picture, to pixels of the stage.
export function placeCorners(corners, rect) {
  return corners.map((v, i) => (i % 2 ? rect.y + v * rect.height : rect.x + v * rect.width))
}

// Geometry shared by every renderer and by the anchor overlay, so media and
// interaction anchors are always placed with the same math.

// Where media of size (mw x mh) lands inside a (cw x ch) box.
// fit: 'cover' | 'contain' | 'smart'. 'smart' covers unless that would crop
// more than `maxCrop` of either axis, then it contains (letterbox) instead,
// so important devices are not cut off on narrow or tall viewports.
export function fitRect(cw, ch, mw, mh, { fit = 'smart', focal = { x: 0.5, y: 0.5 }, maxCrop = 0.12 } = {}) {
  if (!(cw > 0 && ch > 0 && mw > 0 && mh > 0)) return { x: 0, y: 0, width: 0, height: 0, scale: 0, mode: 'contain' }
  const cover = Math.max(cw / mw, ch / mh)
  const contain = Math.min(cw / mw, ch / mh)
  let mode = fit
  if (fit === 'smart') {
    const cropX = 1 - cw / (mw * cover)
    const cropY = 1 - ch / (mh * cover)
    mode = Math.max(cropX, cropY) > maxCrop ? 'contain' : 'cover'
  }
  const scale = mode === 'cover' ? cover : contain
  const width = mw * scale
  const height = mh * scale
  const x = mode === 'cover' ? clamp((cw - width) * focal.x, cw - width, 0) : (cw - width) / 2
  const y = mode === 'cover' ? clamp((ch - height) * focal.y, ch - height, 0) : (ch - height) / 2
  return { x, y, width, height, scale, mode }
}

function clamp(v, lo, hi) {
  return Math.min(hi, Math.max(lo, v))
}

// CSS object-position equivalent of a fitRect result.
export function objectPosition(rect, cw, ch) {
  const freeX = cw - rect.width
  const freeY = ch - rect.height
  const px = freeX === 0 ? 50 : (rect.x / freeX) * 100
  const py = freeY === 0 ? 50 : (rect.y / freeY) * 100
  return `${px}% ${py}%`
}

// Normalized render coordinates (0..1, origin top-left) to container pixels.
export function projectAnchor(nx, ny, rect) {
  return { left: rect.x + nx * rect.width, top: rect.y + ny * rect.height }
}

export function cappedDPR(max = 2) {
  const dpr = typeof window === 'undefined' ? 1 : window.devicePixelRatio || 1
  return Math.min(dpr, max)
}

export function observeSize(element, callback) {
  if (!element || typeof ResizeObserver === 'undefined') return () => {}
  const observer = new ResizeObserver(([entry]) => {
    const { width, height } = entry.contentRect
    callback(width, height)
  })
  observer.observe(element)
  return () => observer.disconnect()
}

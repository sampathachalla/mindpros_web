// What the visitor's device can do, read once from real browser signals.
// `forceMobile` lets the dev panel preview the mobile composition on desktop.

const MOBILE_QUERY = '(max-width: 767px), (orientation: portrait) and (max-width: 1024px)'
let forcedMobile = null
const listeners = new Set()

function query(q) {
  return typeof window !== 'undefined' && window.matchMedia?.(q).matches === true
}

export function getDeviceProfile() {
  const nav = typeof navigator === 'undefined' ? {} : navigator
  const mobile = forcedMobile ?? query(MOBILE_QUERY)
  return {
    mobile,
    forcedMobile: forcedMobile !== null,
    reducedMotion: query('(prefers-reduced-motion: reduce)'),
    coarsePointer: query('(pointer: coarse)'),
    dpr: typeof window === 'undefined' ? 1 : window.devicePixelRatio || 1,
    saveData: nav.connection?.saveData === true,
    deviceMemoryGB: nav.deviceMemory ?? null,
    canvas: typeof document !== 'undefined' && !!document.createElement('canvas').getContext,
  }
}

export function setForcedMobile(value) {
  forcedMobile = value
  for (const fn of listeners) fn()
}

export function onProfileChange(fn) {
  listeners.add(fn)
  const mqs = typeof window === 'undefined' ? [] : [MOBILE_QUERY, '(prefers-reduced-motion: reduce)'].map((q) => window.matchMedia(q))
  mqs.forEach((mq) => mq.addEventListener?.('change', fn))
  return () => {
    listeners.delete(fn)
    mqs.forEach((mq) => mq.removeEventListener?.('change', fn))
  }
}

// Frame budget for the decoded-frame cache, scaled to reported device memory.
export function frameCacheBudgetBytes(profile = getDeviceProfile()) {
  const gb = profile.deviceMemoryGB
  if (profile.mobile || (gb && gb <= 4)) return 96 * 1024 * 1024
  if (gb && gb <= 8) return 192 * 1024 * 1024
  return 256 * 1024 * 1024
}

// Default rule for picking the media variant of a scene manifest.
export function pickVariant(manifest, profile = getDeviceProfile()) {
  if (!manifest) return null
  return (profile.mobile && manifest.mobile) || manifest.desktop || null
}

const S = (globalThis.PVS ??= { y: 0, fns: new Set(), order: [] })
export const subscribeFrame = (f) => { S.fns.add(f); return () => S.fns.delete(f) }
const at = (id) => S.order.indexOf(id)
export const getGSAP = () => ({ ScrollTrigger: { getById: (k) => { const i = at(k.slice(6)); return { start: i, end: i + 1 } } } })
export const scrollToY = (y) => { S.y = y }
export const getScrollState = (id) => ({ progress: Math.min(1, Math.max(0, S.y - at(id))) })
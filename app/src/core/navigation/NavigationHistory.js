// Remembers where a visitor came from before an interactive transition, so a
// return path can restore the originating scene, component and scroll position.
// Kept in sessionStorage so a reload mid-detail still knows how to return.
const KEY = 'mindpros.navigation.history'
const MAX = 20

function read() {
  try {
    const raw = JSON.parse(sessionStorage.getItem(KEY) ?? '[]')
    return Array.isArray(raw) ? raw.filter((e) => e && typeof e.sceneId === 'string') : []
  } catch {
    return []
  }
}

function write(stack) {
  try {
    sessionStorage.setItem(KEY, JSON.stringify(stack.slice(-MAX)))
  } catch {
    // storage full or blocked: history then lives only for this page view
  }
}

export function pushOrigin({ sceneId, componentId = null, groupId = null, pathwayId = null, scrollY = window.scrollY }) {
  const stack = read()
  stack.push({ sceneId, componentId, groupId, pathwayId, scrollY, at: Date.now() })
  write(stack)
}

export function peekOrigin() {
  const stack = read()
  return stack[stack.length - 1] ?? null
}

export function popOrigin() {
  const stack = read()
  const entry = stack.pop() ?? null
  write(stack)
  return entry
}

export function clearHistory() {
  write([])
}

export function historyDepth() {
  return read().length
}

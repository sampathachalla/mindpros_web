// Bounded LRU cache of decoded frames. Bound by both frame count and decoded
// bytes (width x height x 4). Evicted bitmaps are closed so GPU/CPU memory is
// released, not just dereferenced.
import { releaseImage } from './AssetLoader'

const liveCaches = new Set()

export default class FrameCache {
  constructor({ maxFrames = 90, maxBytes = 256 * 1024 * 1024, label = 'frames' } = {}) {
    this.maxFrames = maxFrames
    this.maxBytes = maxBytes
    this.label = label
    this.map = new Map()
    this.bytes = 0
    liveCaches.add(this)
  }

  has(index) {
    return this.map.has(index)
  }

  get(index) {
    const entry = this.map.get(index)
    if (!entry) return null
    this.map.delete(index)
    this.map.set(index, entry)
    return entry
  }

  set(index, entry, protect = []) {
    if (this.map.has(index)) this.delete(index)
    this.map.set(index, entry)
    this.bytes += entry.bytes
    this.evict(protect)
  }

  delete(index) {
    const entry = this.map.get(index)
    if (!entry) return
    this.map.delete(index)
    this.bytes -= entry.bytes
    releaseImage(entry.image)
  }

  // Oldest first, but never the frames listed in `protect` (the current window).
  evict(protect = []) {
    const keep = new Set(protect)
    for (const key of this.map.keys()) {
      if (this.map.size <= this.maxFrames && this.bytes <= this.maxBytes) break
      if (!keep.has(key)) this.delete(key)
    }
  }

  // Nearest cached index to `target`, or -1.
  nearest(target) {
    if (this.map.has(target)) return target
    let best = -1
    let bestDistance = Infinity
    for (const key of this.map.keys()) {
      const d = Math.abs(key - target)
      if (d < bestDistance) {
        best = key
        bestDistance = d
      }
    }
    return best
  }

  clear() {
    for (const key of [...this.map.keys()]) this.delete(key)
  }

  dispose() {
    this.clear()
    liveCaches.delete(this)
  }

  stats() {
    return { label: this.label, frames: this.map.size, bytes: this.bytes }
  }
}

export function allCacheStats() {
  return [...liveCaches].map((c) => c.stats())
}

// Direction-aware frame prefetching around a target frame. Requests outside
// the wanted window are aborted; at most `concurrency` loads run at once.
import { isAbortError, loadImage } from './AssetLoader'

export default class FramePreloader {
  constructor({ urlFor, cache, total, ahead = 24, behind = 8, concurrency = 4, onLoaded, onError }) {
    this.urlFor = urlFor
    this.cache = cache
    this.total = total
    this.ahead = ahead
    this.behind = behind
    this.concurrency = concurrency
    this.onLoaded = onLoaded
    this.onError = onError
    this.inflight = new Map()
    this.failed = new Set()
    this.queue = []
    this.window = []
    this.disposed = false
  }

  windowFor(target, direction) {
    const forward = direction >= 0
    const order = [target]
    const reach = Math.max(this.ahead, this.behind)
    for (let i = 1; i <= reach; i += 1) {
      const a = forward ? target + i : target - i
      const b = forward ? target - i : target + i
      if (i <= this.ahead && a >= 0 && a < this.total) order.push(a)
      if (i <= this.behind && b >= 0 && b < this.total) order.push(b)
    }
    return order
  }

  request(target, direction = 1) {
    if (this.disposed) return
    this.window = this.windowFor(target, direction)
    const wanted = new Set(this.window)
    for (const [index, controller] of this.inflight) {
      if (!wanted.has(index)) {
        controller.abort()
        this.inflight.delete(index)
      }
    }
    this.queue = this.window.filter((i) => !this.cache.has(i) && !this.inflight.has(i) && !this.failed.has(i))
    this.pump()
  }

  pump() {
    while (!this.disposed && this.inflight.size < this.concurrency && this.queue.length) {
      const index = this.queue.shift()
      const controller = new AbortController()
      this.inflight.set(index, controller)
      loadImage(this.urlFor(index), { signal: controller.signal })
        .then((entry) => {
          if (this.disposed || controller.signal.aborted) {
            entry.image.close?.()
            return
          }
          this.cache.set(index, entry, this.window)
          this.onLoaded?.(index, entry)
        })
        .catch((error) => {
          if (isAbortError(error)) return
          this.failed.add(index)
          this.onError?.(index, error)
        })
        .finally(() => {
          if (this.inflight.get(index) === controller) this.inflight.delete(index)
          this.pump()
        })
    }
  }

  stats() {
    return { inflight: this.inflight.size, queued: this.queue.length, failed: this.failed.size }
  }

  dispose() {
    this.disposed = true
    for (const controller of this.inflight.values()) controller.abort()
    this.inflight.clear()
    this.queue = []
  }
}

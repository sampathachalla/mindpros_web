// Keeps the pictures of a long scroll film ready ahead of the visitor.
// Two steps: the small compressed files are fetched far ahead, and only those
// close to the playhead are decoded (decoded pictures are 100 times larger).
// Coarse steps come first, then the ones between, so fast scrolling always has
// a picture and slow scrolling has every one. A download that has started is
// finished: cancelling at each scroll step would leave nothing to show.
import { isAbortError } from './AssetLoader'

const DECODES = 6
const PICTURES_PER_SECOND = 170 // more than a screen shows, and about what a 40 Mbit/s line carries

export default class FilmLoader {
  // finest: 1 loads every picture, 2 every second one. reach: how many pictures ahead the coarsest step goes.
  constructor({ urlFor, cache, total, finest = 1, reach = 480, fetches = 10, onLoaded, onError }) {
    Object.assign(this, { urlFor, cache, total, finest, reach, fetches, onLoaded, onError })
    this.files = new Map() // picture -> compressed file
    this.fetching = new Map() // picture -> AbortController
    this.decoding = new Set()
    this.failed = new Set()
    this.toDecode = []
    this.toFetch = []
    this.at = 0
    this.step = finest
    this.disposed = false
  }

  // The step between pictures that this speed (pictures per second) needs. It
  // goes back only well below the limit: each change decodes other pictures.
  stepFor(speed) {
    const v = Math.abs(speed)
    let { step } = this
    while (step < 8 && v / step > PICTURES_PER_SECOND) step *= 2
    while (step > this.finest && v / (step / 2) < PICTURES_PER_SECOND * 0.6) step /= 2
    return step
  }

  // The playhead is at picture `at`, moving at `speed` pictures per second (negative: backwards).
  aim(at, speed) {
    if (this.disposed) return
    this.at = at
    const way = speed < 0 ? -1 : 1
    const step = this.stepFor(speed)
    this.step = step
    const wanted = new Set()
    // Multiples of `by`, from `from` on, in the direction of travel or against it.
    const add = (from, by, reach, dir) => {
      const first = (dir > 0 ? Math.ceil(from / by) : Math.floor(from / by)) * by
      for (let i = first; Math.abs(i - from) <= reach; i += by * dir) if (i >= 0 && i < this.total) wanted.add(i)
    }
    // Both neighbours of the playhead, the way ahead, then a little of the way back.
    const room = this.cache.maxFrames
    const here = Math.floor(at / step) * step
    if (here >= 0) wanted.add(here)
    if (here + step < this.total) wanted.add(here + step)
    for (const by of [step * 2, step]) add(at, by, step * Math.floor(room * 0.55), way)
    add(at, step, step * Math.floor(room * 0.15), -way)
    this.wanted = [...wanted]
    this.toDecode = this.wanted.filter((i) => !this.cache.has(i))

    for (let by = 8, reach = this.reach; by >= this.finest; by /= 2, reach /= 2) {
      add(at, by, reach, way)
      add(at, by, reach / 4, -way)
    }
    this.toFetch = [...wanted].filter((i) => !this.files.has(i) && !this.failed.has(i))

    // After a jump to another place, what is still on its way there is of no use.
    for (const [i, controller] of this.fetching) {
      if (Math.abs(i - at) > this.reach * 1.5) {
        controller.abort()
        this.fetching.delete(i)
      }
    }
    this.pump()
  }

  pump() {
    if (this.disposed) return
    for (const i of this.toDecode) {
      if (this.decoding.size >= DECODES) break
      if (this.files.has(i) && !this.cache.has(i) && !this.decoding.has(i)) this.decode(i)
    }
    while (this.fetching.size < this.fetches && this.toFetch.length) {
      const i = this.toFetch.shift()
      if (!this.files.has(i) && !this.fetching.has(i)) this.fetch(i)
    }
  }

  async fetch(i) {
    const controller = new AbortController()
    this.fetching.set(i, controller)
    try {
      const response = await fetch(this.urlFor(i), { signal: controller.signal })
      if (!response.ok) throw new Error(`HTTP ${response.status}`)
      const file = await response.blob()
      if (this.disposed) return
      this.files.set(i, file)
      this.trim()
    } catch (error) {
      if (!isAbortError(error)) this.fail(i, error)
    } finally {
      if (this.fetching.get(i) === controller) this.fetching.delete(i)
      this.pump()
    }
  }

  async decode(i) {
    this.decoding.add(i)
    try {
      const image = await createImageBitmap(this.files.get(i))
      if (this.disposed) {
        image.close()
        return
      }
      this.cache.set(i, { image, width: image.width, height: image.height, bytes: image.width * image.height * 4 }, this.wanted)
      this.onLoaded?.(i)
    } catch (error) {
      this.files.delete(i)
      this.fail(i, error)
    } finally {
      this.decoding.delete(i)
      this.pump()
    }
  }

  fail(i, error) {
    if (this.disposed) return
    this.failed.add(i)
    this.onError?.(i, error)
  }

  // Compressed files far from the playhead go first.
  trim() {
    if (this.files.size <= this.reach * 1.5) return
    const far = [...this.files.keys()].sort((a, b) => Math.abs(b - this.at) - Math.abs(a - this.at))
    for (const i of far.slice(0, Math.ceil(this.reach / 8))) this.files.delete(i)
  }

  dispose() {
    this.disposed = true
    for (const controller of this.fetching.values()) controller.abort()
    this.fetching.clear()
    this.files.clear()
    this.toDecode = []
    this.toFetch = []
  }
}

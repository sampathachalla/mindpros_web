// Fills a FrameCache from scroll video, in place of FramePreloader's single
// pictures (same request, stats and dispose). The video is cut into small files
// that each start with a full picture (3d website module/SCROLL_VIDEO), so playback can
// begin at any file and run both ways. A downloaded file stays in memory, still
// compressed, so scrolling back downloads nothing. How many files are loaded
// ahead follows the scroll speed and the time a file takes to arrive.
import { isAbortError } from './AssetLoader'

const HEADER = 32
const PACKET_HEADER = 12
const IDLE_MS = 1500 // a decoder nobody needs is closed: devices only have a few
const AHEAD = [3, 10] // fewest and most files loaded ahead
const PARALLEL = 3 // downloads at the same time, nearest file first

let arrivalMs = 300 // how long a file takes to arrive, measured; shared by all scenes
const early = new Map() // address -> the packets of a file loaded before its scene opened

// The pictures of one IVF file, still compressed.
function readPackets(buffer) {
  const view = new DataView(buffer)
  if (buffer.byteLength < HEADER || view.getUint32(0) !== 0x444b4946) throw new Error('not a video file') // "DKIF"
  const packets = []
  for (let at = HEADER; at + PACKET_HEADER <= buffer.byteLength;) {
    const size = view.getUint32(at, true)
    if (at + PACKET_HEADER + size > buffer.byteLength) throw new Error('video file is cut short')
    packets.push(new Uint8Array(buffer, at + PACKET_HEADER, size))
    at += PACKET_HEADER + size
  }
  return packets
}

async function download(url, options) {
  const response = await fetch(url, options)
  if (!response.ok) throw new Error(`HTTP ${response.status}`)
  return readPackets(await response.arrayBuffer())
}

// Loads files of a scene that comes next, with less priority than the scene on screen.
export function loadEarly(urls) {
  for (const url of urls) if (!early.has(url)) early.set(url, download(url, { priority: 'low' }).catch(() => null))
}

// ?codec=h264 in the address skips AV1, to test the fallback.
const wanted = () => new URLSearchParams(window.location.search).get('codec')

// The first codec of the scene this browser can play, or null: then the pictures are used.
// Computers decode the wide pictures on the processor: on the graphics chip a file at a time held up
// the page for 0.1 to 0.3 seconds (measured 2026-12-29). Phones keep the browser's own choice.
export async function pickCodec(video, { width, height }) {
  if (!video || typeof VideoDecoder === 'undefined' || typeof createImageBitmap === 'undefined') return null
  for (const entry of video.codecs) {
    if (wanted() && entry.name !== wanted()) continue
    const config = { codec: entry.codec, codedWidth: width, codedHeight: height }
    const ways = width > height ? [{ ...config, hardwareAcceleration: 'prefer-software' }, config] : [config]
    for (const way of ways) {
      const { supported } = await VideoDecoder.isConfigSupported(way).catch(() => ({ supported: false }))
      if (supported) return { ...entry, config: way }
    }
  }
  return null
}

export default class VideoPreloader {
  // first: the scene's first picture in the video. resize: options for createImageBitmap.
  // onFail: the video cannot be played after all.
  constructor({ codec, chunk, urlFor, cache, total, first = 0, resize, onLoaded, onFail }) {
    Object.assign(this, { codec, chunk, urlFor, cache, total, first, resize, onLoaded, onFail })
    this.files = new Map() // file number -> its packets
    this.inflight = new Map()
    this.toLoad = []
    this.toDecode = []
    this.speed = 0 // files scrolled past in a millisecond
    this.busy = false
    this.decoder = null
    this.disposed = false
  }

  fileOf(index) {
    return Math.floor((this.first + index) / this.chunk)
  }

  // Indexes of the scene's pictures in a file.
  picturesOf(file) {
    const from = file * this.chunk - this.first
    return Array.from({ length: this.chunk }, (_, i) => from + i).filter((i) => i >= 0 && i < this.total)
  }

  // Files to load ahead: the fewest, and those the scroll passes while one arrives.
  ahead(target) {
    const now = performance.now()
    if (this.seen && now > this.seen.now) {
      const speed = Math.abs(target - this.seen.target) / this.chunk / (now - this.seen.now)
      this.speed += (speed - this.speed) * Math.min(1, (now - this.seen.now) / 250)
    }
    this.seen = { target, now }
    if (navigator.connection?.saveData) return AHEAD[0]
    return Math.min(AHEAD[1], AHEAD[0] + Math.ceil(this.speed * arrivalMs))
  }

  request(target, direction = 1) {
    if (this.disposed) return
    const way = direction >= 0 ? 1 : -1
    const at = this.fileOf(target)
    const last = this.fileOf(this.total - 1)
    const order = Array.from({ length: this.ahead(target) + 1 }, (_, i) => at + i * way).filter((f) => f >= this.fileOf(0) && f <= last)
    this.toLoad = order
    this.toDecode = order.slice(0, Math.max(1, Math.floor(this.cache.maxFrames / this.chunk)))
    for (const [file, controller] of this.inflight) {
      if (!order.includes(file)) {
        controller.abort()
        this.inflight.delete(file)
      }
    }
    this.load()
    this.pump()
  }

  load() {
    for (const file of this.toLoad) {
      if (this.inflight.size >= PARALLEL) return
      if (!this.files.has(file) && !this.inflight.has(file)) this.fetch(file)
    }
  }

  async fetch(file) {
    const controller = new AbortController()
    this.inflight.set(file, controller)
    try {
      const url = this.urlFor(file)
      let packets = await early.get(url)
      early.delete(url)
      if (!packets) {
        const from = performance.now()
        packets = await download(url, { signal: controller.signal, priority: this.toDecode.includes(file) ? 'high' : 'auto' })
        arrivalMs += (performance.now() - from - arrivalMs) * 0.3
      }
      if (this.disposed) return
      this.files.set(file, packets)
      this.pump()
    } catch (error) {
      if (!isAbortError(error)) this.fail(error)
    } finally {
      if (this.inflight.get(file) === controller) this.inflight.delete(file)
      this.load()
    }
  }

  async pump() {
    if (this.busy || this.disposed) return
    const file = this.toDecode.find((f) => this.files.has(f) && this.picturesOf(f).some((i) => !this.cache.has(i)))
    clearTimeout(this.idle)
    if (file === undefined) {
      this.idle = setTimeout(() => this.close(), IDLE_MS)
      return
    }
    this.busy = true
    try {
      await this.decode(file)
    } catch (error) {
      this.fail(error)
    }
    this.busy = false
    this.pump()
  }

  async decode(file) {
    const packets = this.files.get(file)
    const images = []
    this.receive = (frame) => {
      const image = this.keep(file, frame)
      image.catch(() => {}) // reported below, unless the decoder has failed first
      images.push(image)
    }
    if (!this.decoder) {
      this.decoder = new VideoDecoder({
        output: (frame) => this.receive(frame),
        error: (error) => this.fail(error),
      })
      this.decoder.configure(this.codec.config)
    }
    packets.forEach((data, i) => {
      this.decoder.decode(new EncodedVideoChunk({ type: i ? 'delta' : 'key', timestamp: file * this.chunk + i, data }))
    })
    await this.decoder.flush()
    await Promise.all(images)
  }

  // The timestamp is the picture's number in the video.
  async keep(file, frame) {
    const index = frame.timestamp - this.first
    const needed = () => !this.disposed && this.toDecode.includes(file) && index >= 0 && index < this.total && !this.cache.has(index)
    try {
      if (!needed()) return
      const image = await createImageBitmap(frame, this.resize)
      if (!needed()) {
        image.close()
        return
      }
      const { width, height } = image
      this.cache.set(index, { image, width, height, bytes: width * height * 4 }, this.toDecode.flatMap((f) => this.picturesOf(f)))
      this.onLoaded?.(index)
    } finally {
      frame.close()
    }
  }

  stats() {
    return { inflight: this.inflight.size, queued: this.toDecode.length, failed: 0 }
  }

  close() {
    if (this.decoder && this.decoder.state !== 'closed') this.decoder.close()
    this.decoder = null
  }

  fail(error) {
    if (this.disposed) return
    this.dispose()
    this.onFail?.(error)
  }

  dispose() {
    this.disposed = true
    clearTimeout(this.idle)
    for (const controller of this.inflight.values()) controller.abort()
    this.inflight.clear()
    this.files.clear()
    this.toLoad = []
    this.toDecode = []
    this.close()
  }
}

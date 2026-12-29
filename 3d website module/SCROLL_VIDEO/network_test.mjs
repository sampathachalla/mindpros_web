// Network test of the whole page (LCG01 to LCG04): finished build, empty cache, limited speed.
//
// node network_test.mjs [numbers of RUNS, e.g. 2,3,6]     without numbers: all, about 35 minutes
// Needs Chrome and "npm install" in app/. Builds the page into the temp folder; app/dist is not touched.
// totalMB is what the visitor downloads; latePercent is how often the film is 6 or more pictures
// behind the scroll; blankPercent is how often a scene shows nothing.
// One hidden Chrome at a time, no GPU. Counts the bytes Chrome received and, ten times a
// second, compares the picture on screen with the one the scroll asks for.
import { spawn } from 'node:child_process'
import { createReadStream, existsSync, mkdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { createServer } from 'node:http'
import { createRequire } from 'node:module'
import { tmpdir } from 'node:os'
import { extname, join, resolve, sep } from 'node:path'
import { pathToFileURL } from 'node:url'
import { gzipSync } from 'node:zlib'

const APP = resolve(import.meta.dirname, '../../app')
const here = join(tmpdir(), 'scroll_video_network')
mkdirSync(here, { recursive: true })
const DIST = join(here, 'dist'), PUBLIC = join(APP, 'public')
const load = (file) => import(pathToFileURL(file).href)
process.chdir(APP)
const VITE = join(APP, 'node_modules/vite/dist/node/index.js')
const { build } = await load(VITE)
await build({ root: APP, logLevel: 'error', build: { outDir: DIST, emptyOutDir: true, copyPublicDir: false } })
const { rolldown } = await load(createRequire(pathToFileURL(VITE)).resolve('rolldown'))
const story = join(here, 'story.mjs')
await (await rolldown({ input: join(APP, 'src/experiences/build/story.js') })).write({ file: story, format: 'esm' })
const { SCENES: COMPUTER, paceOf, screensOf } = await load(story)
const stops = join(here, 'stops.mjs')
await (await rolldown({ input: join(APP, 'src/experiences/devices/stops.js') })).write({ file: stops, format: 'esm' })
const { GROUPS } = await load(stops)
const SCENES = [...COMPUTER, ...GROUPS.flatMap((group) => group.sections.flatMap((section) => section.scenes))]

const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.png': 'image/png', '.ico': 'image/x-icon' }
const server = createServer((req, res) => {
  const path = decodeURIComponent(req.url.split('?')[0])
  const file = [DIST, PUBLIC].map((root) => [root, resolve(root, `.${path === '/' ? '/index.html' : path}`)])
    .find(([root, f]) => f.startsWith(root + sep) && existsSync(f) && statSync(f).isFile())?.[1]
  if (!file) { res.statusCode = 404; return res.end() }
  const type = extname(file)
  res.setHeader('Content-Type', TYPES[type] ?? 'application/octet-stream')
  if (['.html', '.js', '.css', '.json', '.svg'].includes(type)) {
    const body = gzipSync(readFileSync(file))
    res.setHeader('Content-Encoding', 'gzip')
    res.setHeader('Content-Length', body.length)
    return res.end(body)
  }
  res.setHeader('Content-Length', statSync(file).size)
  createReadStream(file).on('error', () => res.destroy()).pipe(res)
})
await new Promise((r) => server.listen(5190, '127.0.0.1', r))

const COUNT = {}
for (const s of SCENES) COUNT[s.id] = JSON.parse(readFileSync(join(PUBLIC, 'cinematic', s.dir, 'manifest.json'), 'utf8')).desktop.count
const PLAN = SCENES.map((s) => ({ id: s.id, screens: screensOf(s), pace: paceOf(s), count: COUNT[s.id] }))

const HOOK = `(() => {
  const PLAN = ${JSON.stringify(PLAN)}
  const tags = new WeakMap(), drawn = {}
  const make = window.createImageBitmap.bind(window)
  window.createImageBitmap = async (src, ...rest) => { const at = src.timestamp; const im = await make(src, ...rest); if (typeof at === 'number') tags.set(im, at); return im }
  const draw = CanvasRenderingContext2D.prototype.drawImage
  CanvasRenderingContext2D.prototype.drawImage = function (im, ...rest) {
    const id = this.canvas.closest?.('section[id]')?.id
    if (id) { drawn[id] = tags.get(im) ?? 'picture'; window.__first ??= performance.now() }
    return draw.call(this, im, ...rest)
  }
  const target = ({ pace, count }, x) => {
    const i = Math.max(1, pace.findIndex((p) => x <= p[0])), a = pace[i - 1], b = pace[i]
    return Math.min(count - 1, Math.max(0, Math.round((a[1] + (b[1] - a[1]) * ((x - a[0]) / (b[0] - a[0]))) * (count - 1))))
  }
  window.__walk = (seconds, back) => new Promise((done) => {
    const tops = PLAN.map((s) => document.getElementById(s.id).getBoundingClientRect().top + scrollY)
    const end = document.documentElement.scrollHeight - innerHeight, t0 = performance.now(), samples = []
    let next = 0
    const tick = () => {
      const t = performance.now() - t0
      if (t >= next) {
        next = t + 100
        let i = 0
        tops.forEach((top, k) => { if (scrollY >= top - 1) i = k })
        const s = PLAN[i], p = Math.min(1, Math.max(0, (scrollY - tops[i]) / (s.screens * innerHeight)))
        const want = target(s, p), has = drawn[s.id]
        samples.push([Math.round(t), s.id, want, has === undefined ? null : has])
      }
      const u = Math.min(1, t / (seconds * 1000))
      scrollTo({ top: end * (back ? 1 - u : u), behavior: 'instant' })
      if (u < 1) requestAnimationFrame(tick)
      else done(samples)
    }
    tick()
  })
})()`

const RUNS = [
  // name, Mbit/s (0 = no limit), round trip ms, seconds for LCG01 and LCG02 (the page takes longer, at the same speed), phone, address
  ['Computer, no limit', 0, 0, 85, false, ''],
  ['Computer, home Wi-Fi 50 Mbit/s', 50, 20, 85, false, ''],
  ['Computer, 9 Mbit/s', 9, 165, 85, false, ''],
  ['Computer, weak 4 Mbit/s', 4, 100, 85, false, ''],
  ['Computer, 9 Mbit/s, fast scroll', 9, 165, 35, false, ''],
  ['Computer, 9 Mbit/s, still pictures', 9, 165, 85, false, '?media=pictures'],
  ['Phone, good 4G 9 Mbit/s', 9, 165, 85, true, ''],
  ['Phone, slow 4G 1.4 Mbit/s', 1.44, 560, 85, true, ''],
  ['Computer, 9 Mbit/s, H.264 fallback', 9, 165, 85, false, '?codec=h264'],
  ['Computer, 9 Mbit/s, scrolling back up', 9, 165, 85, false, '', true],
]
const pick = process.argv[2] ? process.argv[2].split(',').map(Number) : RUNS.map((_, i) => i)
const results = []

for (const index of pick) {
  const [name, mbit, rtt, pace, phone, search, back = false] = RUNS[index]
  const length = (scenes) => scenes.reduce((sum, scene) => sum + screensOf(scene), 0)
  const seconds = Math.round((pace * length(SCENES)) / length(COMPUTER))
  const PORT = 9340 + index
  const profile = join(here, `profile_net${index}`)
  rmSync(profile, { recursive: true, force: true })
  const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', '--disable-gpu', `--remote-debugging-port=${PORT}`,
    `--user-data-dir=${profile}`, '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--mute-audio', '--window-size=1920,1080', 'about:blank'], { stdio: 'ignore' })
  let ws
  try {
    let page
    for (let i = 0; i < 60 && !page; i += 1) {
      await sleep(500)
      page = await fetch(`http://127.0.0.1:${PORT}/json`).then((r) => r.json()).then((l) => l.find((t) => t.type === 'page')).catch(() => null)
    }
    ws = new WebSocket(page.webSocketDebuggerUrl)
    await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = no })
    let n = 0
    const waiting = new Map(), requests = new Map(), errors = []
    ws.onmessage = ({ data }) => {
      const { id, method, params, error, result } = JSON.parse(data)
      if (id) { waiting.get(id)?.(error, result); waiting.delete(id); return }
      const r = params?.requestId && requests.get(params.requestId)
      if (method === 'Network.requestWillBeSent') requests.set(params.requestId, { url: params.request.url, bytes: 0 })
      else if (method === 'Network.dataReceived' && r) r.bytes += params.encodedDataLength
      else if (method === 'Network.loadingFinished' && r) r.bytes = Math.max(r.bytes, params.encodedDataLength)
      else if (method === 'Network.responseReceived' && r && params.response.status >= 400) errors.push(`${params.response.status} ${r.url}`)
      else if (method === 'Runtime.exceptionThrown') errors.push(params.exceptionDetails.exception?.description?.slice(0, 160))
    }
    const send = (method, params = {}) => new Promise((ok, no) => {
      n += 1
      waiting.set(n, (error, result) => (error ? no(new Error(error.message)) : ok(result)))
      ws.send(JSON.stringify({ id: n, method, params }))
    })
    const run = async (expression) => {
      const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description)
      return r.result.value
    }
    await send('Runtime.enable')
    await send('Page.enable')
    await send('Network.enable')
    await send('Network.setCacheDisabled', { cacheDisabled: true })
    if (mbit) await send('Network.emulateNetworkConditions', { offline: false, latency: rtt, downloadThroughput: (mbit * 1e6) / 8, uploadThroughput: (mbit * 1e6) / 16 })
    await send('Emulation.setDeviceMetricsOverride', phone ? { width: 390, height: 844, deviceScaleFactor: 2, mobile: true } : { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false })
    if (phone) await send('Emulation.setTouchEmulationEnabled', { enabled: true })
    await send('Page.addScriptToEvaluateOnNewDocument', { source: HOOK })
    await send('Page.navigate', { url: `http://127.0.0.1:5190/${search}` })
    let first = null
    for (let i = 0; i < 240 && !first; i += 1) { await sleep(250); first = await run('window.__first ?? null') }
    await sleep(2000)
    const before = [...requests.values()].reduce((sum, r) => sum + r.bytes, 0)
    const samples = await run(`(async () => { if (${back}) { scrollTo({ top: 1e9, behavior: "instant" }); await new Promise((r) => setTimeout(r, 5000)) } return __walk(${seconds}, ${back}) })()`)
    await sleep(1500)
    const kinds = { video: 0, pictures: 0, other: 0 }
    for (const { url, bytes } of requests.values()) kinds[url.includes('.ivf') ? 'video' : url.includes('.webp') ? 'pictures' : 'other'] += bytes
    const numeric = samples.filter((s) => s[3] !== 'picture')
    const blank = numeric.filter((s) => s[3] === null).length
    const late = numeric.filter((s) => s[3] !== null && Math.abs(s[2] - s[3]) >= 6).length
    const worst = Math.max(0, ...numeric.filter((s) => s[3] !== null).map((s) => Math.abs(s[2] - s[3])))
    const mb = (b) => +(b / 1048576).toFixed(1)
    const result = {
      name, firstPictureSeconds: first && +(first / 1000).toFixed(1), startMB: mb(before), totalMB: mb(kinds.video + kinds.pictures + kinds.other),
      videoMB: mb(kinds.video), picturesMB: mb(kinds.pictures), otherMB: +(kinds.other / 1048576).toFixed(2),
      codec: [...new Set([...requests.values()].map((r) => r.url.match(/\/(av1|h264)\//)?.[1]).filter(Boolean))].join(),
      size: [...new Set([...requests.values()].map((r) => r.url.match(/\/(desktop|mobile)\//)?.[1]).filter(Boolean))].join(),
      samples: samples.length, measured: numeric.length,
      blankPercent: numeric.length ? +((blank / samples.length) * 100).toFixed(1) : null, latePercent: numeric.length ? +((late / samples.length) * 100).toFixed(1) : null, worstFrames: numeric.length ? worst : null,
      lateScenes: Object.entries(numeric.filter((s) => s[3] === null || Math.abs(s[2] - s[3]) >= 6).reduce((o, s) => ({ ...o, [s[1]]: (o[s[1]] ?? 0) + 1 }), {})),
      errors: [...new Set(errors)].slice(0, 5),
    }
    results.push(result)
    console.log(JSON.stringify(result))
    writeFileSync(join(here, `net_${index}.json`), JSON.stringify({ result, samples }))
    await send('Browser.close').catch(() => {})
  } catch (error) {
    console.log(name, 'FAILED', error.message)
  } finally {
    ws?.close()
    await sleep(1500)
    chrome.kill()
  }
}
server.close()
process.exit(0)

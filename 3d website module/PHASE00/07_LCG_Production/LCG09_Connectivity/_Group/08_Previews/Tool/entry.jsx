import fs from 'node:fs'
import * as THREE from 'three'
import { createRoot, extend, advance } from '@react-three/fiber'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'

const HERE = globalThis.PVDIR
const L = 'lcg'
extend(THREE)
globalThis.PV = { gltf: {}, tex: {} }
globalThis.self ??= globalThis
const load = (n) => new Promise((ok, no) => {
  const b = fs.readFileSync(`${HERE}/${n}.glb`)
  new GLTFLoader().parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), '', (g) => {
    const nodes = {}
    g.scene.traverse((o) => { if (o.name) nodes[o.name] = o })
    globalThis.PV.gltf[n] = { nodes }
    ok()
  }, no)
})
await load('keyboard'); await load('parts')

const { clock, cameraAt, level } = await import('@lcg/story/clock')
const { form } = await import('@lcg/story/form')
const { KEY } = await import('@lcg/story/keys')
const mods = await Promise.all([
  import('@lcg/world/Keyboard'), import('@lcg/world/Signal'),
  import('@lcg/components/P09-C01-ContactIntroduction/Scene'), import('@lcg/components/P09-C05-GlobalPresence/Scene'),
  import('@lcg/components/P09-C02-ContactChannels/Scene'), import('@lcg/components/P09-C03-InquiryGuidance/Scene'),
  import('@lcg/components/P09-C04-ContactForm/Scene'),
])
{
  const { placeKeys } = await import('@lcg/story/keys')
  const { story } = await import('@lcg/story/clock')
  const E = story.keys.findIndex((k) => k.id === 'ENTER'), a = new Float32Array(216), b = new Float32Array(108)
  let early = 0, pressed = 0, nan = 0, drafted = 0
  for (let T = 0; T <= 128; T += 0.02) {
    placeKeys(T, { drafted: false, typedAt: -1e9, typed: 0 }, 5, a, b)
    if (T < 95.3) early = Math.max(early, Math.abs(a[E * 2]), a[E * 2 + 1])
    pressed = Math.min(pressed, a[E * 2]); for (const v of a) if (!Number.isFinite(v)) nan++
    placeKeys(T, { drafted: true, typedAt: -1e9, typed: 0 }, 5, a, b); drafted = Math.min(drafted, a[E * 2])
  }
  console.log('CHECK enter before 95.3 s:', early, '| lowest without a draft:', pressed, '| lowest with a draft:', drafted.toFixed(3), '| bad numbers:', nan)
}
{
  const c = await import('@lcg/story/clock'), S = globalThis.PVS
  S.order = c.SCENES.map((s) => s.id); globalThis.window ??= { addEventListener() {}, removeEventListener() {} }
  const off = c.runClock(), step = (ms) => [...S.fns].forEach((f) => f(0, ms))
  let worst = 0, back = 0, last = -1
  for (let T = 0; T <= 128; T += 0.25) { c.goTo(T); for (let i = 0; i < 40; i++) step(100); worst = Math.max(worst, Math.abs(c.clock.T - T)) }
  for (let y = 0; y <= S.order.length; y += 0.002) { S.y = y; for (let i = 0; i < 25; i++) step(100); if (c.clock.T < last - 0.01) back++; last = c.clock.T }
  const run = (a, z) => { let n = 0, done = false; c.play(a, z, () => { done = true }); while (!done && n < 9000) { step(16.7); n++ } return `${(n / 60).toFixed(1)} s, ends ${c.clock.T.toFixed(1)}` }
  console.log('CHECK scroll: worst miss', worst.toFixed(3), 's | backwards', back, '| end', last.toFixed(1), '| F5 click', run(52.05, 54.2), '| screens', (c.SCENES.reduce((s, x) => s + c.sceneLength(x), 0) / 100).toFixed(0))
  let ended = 0; c.play(10, 60, () => ended++); c.play(52, 54); c.goTo(80); console.log('CHECK a click stops the running play:', ended === 1 && S.fns.size === 1); off(); c.clock.T = 0
}
const W = 960, H = 540
const el = () => ({ style: {}, addEventListener() {}, removeEventListener() {}, setAttribute() {}, appendChild() {} })
globalThis.document ??= { body: el(), createElement: el, getElementById: () => null }
const canvas = { ...el(), width: W, height: H, getContext: () => null, parentElement: null }
const gl = { domElement: canvas, render() {}, setPixelRatio() {}, setSize() {}, shadowMap: {}, xr: { addEventListener() {}, removeEventListener() {} }, dispose() {}, forceContextLoss() {}, renderLists: { dispose() {} } }
const root = createRoot(canvas)
await root.configure({ gl: () => gl, size: { width: W, height: H, top: 0, left: 0 }, frameloop: 'never', dpr: 1 })
const store = root.render(<>{mods.map((m, i) => { const C = m.default; return <C key={i} /> })}</>)
await new Promise((r) => setTimeout(r, 800))
const { scene, camera } = store.getState()

function glb(groups, images, file) {
  const bin = []; let size = 0
  const j = { asset: { version: '2.0' }, scene: 0, scenes: [{ nodes: [] }], nodes: [], meshes: [], materials: [], accessors: [], bufferViews: [], extensionsUsed: ['KHR_materials_emissive_strength'], images: [], textures: [] }
  const view = (buf) => { const pad = (4 - (buf.byteLength % 4)) % 4; j.bufferViews.push({ buffer: 0, byteOffset: size, byteLength: buf.byteLength }); bin.push(Buffer.from(buf.buffer, buf.byteOffset, buf.byteLength), Buffer.alloc(pad)); size += buf.byteLength + pad; return j.bufferViews.length - 1 }
  images.forEach((n) => { j.images.push({ bufferView: view(fs.readFileSync(`${HERE}/${n}.png`)), mimeType: 'image/png' }); j.textures.push({ source: j.images.length - 1 }) })
  for (const g of groups) {
    if (!g.pos.length) continue
    const pos = new Float32Array(g.pos), n = pos.length / 3
    const min = [1e9, 1e9, 1e9], max = [-1e9, -1e9, -1e9]
    for (let i = 0; i < pos.length; i++) { min[i % 3] = Math.min(min[i % 3], pos[i]); max[i % 3] = Math.max(max[i % 3], pos[i]) }
    const attributes = {}
    j.accessors.push({ bufferView: view(pos), componentType: 5126, count: n, type: 'VEC3', min, max }); attributes.POSITION = j.accessors.length - 1
    j.accessors.push({ bufferView: view(new Float32Array(g.nor)), componentType: 5126, count: n, type: 'VEC3' }); attributes.NORMAL = j.accessors.length - 1
    if (g.uv) { j.accessors.push({ bufferView: view(new Float32Array(g.uv)), componentType: 5126, count: n, type: 'VEC2' }); attributes.TEXCOORD_0 = j.accessors.length - 1 }
    const m = g.mat
    const top = Math.max(...m.emissive, 1e-6)
    const mat = { doubleSided: true, pbrMetallicRoughness: { baseColorFactor: [...m.color.map((c) => Math.min(1, c)), m.opacity ?? 1], metallicFactor: m.metalness ?? 0, roughnessFactor: m.roughness ?? 1 }, emissiveFactor: m.emissive.map((c) => c / Math.max(1, top)), extensions: { KHR_materials_emissive_strength: { emissiveStrength: Math.max(1, top) } } }
    if ((m.opacity ?? 1) < 1) mat.alphaMode = 'BLEND'
    if (m.tex != null) { mat.pbrMetallicRoughness.baseColorTexture = { index: m.tex }; mat.emissiveTexture = { index: m.tex } }
    j.materials.push(mat); j.meshes.push({ primitives: [{ attributes, material: j.materials.length - 1 }] }); j.nodes.push({ mesh: j.meshes.length - 1 }); j.scenes[0].nodes.push(j.nodes.length - 1)
  }
  j.buffers = [{ byteLength: size }]
  let js = Buffer.from(JSON.stringify(j)); js = Buffer.concat([js, Buffer.alloc((4 - (js.length % 4)) % 4, 32)])
  const h = Buffer.alloc(20); h.writeUInt32LE(0x46546c67, 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + js.length + size, 8); h.writeUInt32LE(js.length, 12); h.writeUInt32LE(0x4e4f534a, 16)
  const b = Buffer.alloc(8); b.writeUInt32LE(size, 0); b.writeUInt32LE(0x004e4942, 4)
  fs.writeFileSync(file, Buffer.concat([h, js, b, ...bin]))
}

const AMBER = [1, 0.52, 0.17]
let time = 0
function pose(T) {
  clock.T = T
  const [x, y, z, tx, ty, tz, , fov] = cameraAt(T)
  camera.position.set(x, y, z); camera.lookAt(tx, ty, tz); camera.fov = fov; camera.aspect = W / H; camera.near = 0.03; camera.updateProjectionMatrix(); camera.updateMatrixWorld(true)
  for (let i = 0; i < (T > 100 ? 40 : 2); i++) advance((time += 33))
  scene.updateMatrixWorld(true)
}
function collect(T, file) {
  const map = new Map()
  const group = (mat, uv) => { const k = JSON.stringify(mat); if (!map.has(k)) map.set(k, { mat, pos: [], nor: [], uv: uv ? [] : null }); return map.get(k) }
  const lights = []; const bad = []
  const eye = camera.position, v = new THREE.Vector3(), nm = new THREE.Matrix3()
  const visit = (o) => {
    if (!o.visible) return
    for (const e of o.matrixWorld.elements) if (!Number.isFinite(e)) { bad.push(o.name || o.type); break }
    if (o.isPointLight && o.intensity > 0) lights.push({ at: o.getWorldPosition(new THREE.Vector3()).toArray(), i: o.intensity, c: o.color.toArray() })
    if (o.isMesh) mesh(o)
    o.children.forEach(visit)
  }
  const mesh = (o) => {
    const g = o.geometry, m = o.material, P = g.attributes.position, N = g.attributes.normal, U = g.attributes.uv, I = g.index
    if (m.colorWrite === false) return
    const n = I ? I.count : P.count, at = (i) => (I ? I.getX(i) : i)
    if (g.attributes.aGlow) {
      const G = g.attributes.aGlow
      for (let q = 0; q < G.count; q += 4) {
        const s = G.getX(q), a = G.getY(q); if (a < 0.02 || s < 0.01) continue
        const t = g.attributes.aTint, r = s * 0.075, c = [P.getX(q), P.getY(q), P.getZ(q)]
        const out = group({ color: [0, 0, 0], emissive: [t.getX(q), t.getY(q), t.getZ(q)].map((e) => +(e * a * 3).toFixed(1)) })
        const e = camera.matrixWorld.elements
        for (let k = 0; k < 12; k++) for (const [cx, cy] of [[0, 0], [Math.cos(k * 0.5236), Math.sin(k * 0.5236)], [Math.cos((k + 1) * 0.5236), Math.sin((k + 1) * 0.5236)]]) { out.pos.push(...c.map((w, j) => w + (e[j] * cx + e[4 + j] * cy) * r)); out.nor.push(e[8], e[9], e[10]) }
      }
      return
    }
    if (g.attributes.aNext) {
      const head = m.uHead, gain = m.uGain, D = g.attributes.aNext, w = m.uWidth * 0.5
      const out = group({ color: [0, 0, 0], emissive: [...m.uTint].map((e) => +(e * gain * m.uBase * 1.6).toFixed(2)) })
      const p = (i) => { v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); const d = new THREE.Vector3().fromBufferAttribute(D, i).transformDirection(o.matrixWorld); const s = d.cross(v.clone().sub(eye)).normalize(); return v.clone().addScaledVector(s, U.getY(i) * w).toArray() }
      for (let i = 0; i < n; i += 3) { const a = [at(i), at(i + 1), at(i + 2)]; if (Math.max(...a.map((k) => U.getX(k))) > head) continue; a.forEach((k) => { out.pos.push(...p(k)); out.nor.push(0, 1, 0) }) }
      return
    }
    nm.getNormalMatrix(o.matrixWorld)
    const base = { color: m.color.toArray().map((c) => +c.toFixed(3)), roughness: m.roughness, metalness: m.metalness, emissive: m.emissive ? m.emissive.toArray().map((c) => +(c * m.emissiveIntensity).toFixed(3)) : m.color.toArray(), opacity: m.transparent ? +m.opacity.toFixed(2) : 1 }
    if (m.isMeshBasicMaterial) base.color = [0, 0, 0]
    if (m.map) base.tex = m.map.name === 'world' ? 0 : 1
    const key = m.customProgramCacheKey?.().startsWith?.('lcg09-') ? m.customProgramCacheKey().slice(6) : ''
    const shader = { uniforms: {}, vertexShader: '', fragmentShader: '' }
    if (key) m.onBeforeCompile(shader)
    const K = shader.uniforms.uKey?.value, Tw = shader.uniforms.uTower?.value
    for (let i = 0; i < n; i += 3) {
      const a = [at(i), at(i + 1), at(i + 2)]
      const D = shader.uniforms.uDeck?.value ?? 0; let dy = key === 'plate' ? D : 0, lit = 0, vy = 0
      if (key && key !== 'board' && key !== 'plate') {
        const k = Math.floor(U.getX(a[0]))
        if (key === 'tower' || key === 'rooms') { if (Tw[k] < 0.01) continue; dy = Tw[k] } else { dy = K[k * 2] + D; lit = K[k * 2 + 1] }
        vy = Math.max(0, (U.getY(a[0]) + U.getY(a[1]) + U.getY(a[2])) / 3)
      }
      const pts = a.map((k) => { v.fromBufferAttribute(P, k); v.y += dy; return v.applyMatrix4(o.matrixWorld).toArray() })
      if (key && key !== 'tower' && key !== 'rooms' && eye.y < 0.8 + D) { const low = key === 'board' || key === 'plate'
        const d = Math.min(...pts.map((p) => Math.hypot(p[0] - eye.x, low ? 0 : p[1] - eye.y, p[2] - eye.z)))
        if (low ? d < 0.55 + D * (key === 'plate' ? 12 : 1.7) && pts[0][1] > -0.2 : d < (key === 'stem' ? 1.6 : 0.62)) continue
      }
      let mat = base
      if (lit > 0.02 || key === 'rooms') {
        const s = key === 'cap' ? lit * (0.85 * Math.exp(-vy * 5) + 0.025) : key === 'print' ? lit * 2 : key === 'symbol' ? lit * 2.6 : key === 'rooms' ? 1.5 : 0
        const q = Math.round(s * 12) / 12
        if (q > 0) mat = { ...base, emissive: AMBER.map((c) => +(c * q).toFixed(3)) }
      }
      const out = group(mat, m.map)
      a.forEach((k, c) => { out.pos.push(...pts[c]); if (N) out.nor.push(...v.fromBufferAttribute(N, k).applyMatrix3(nm).normalize().toArray()); if (m.map) out.uv.push(U.getX(k), 1 - U.getY(k)) })
    }
  }
  visit(scene)
  const list = [...map.values()]
  glb(list, list.some((g) => g.mat.tex != null) ? ['globe_world', 'globe_region'] : [], file)
  return { lights, bad, tris: list.reduce((s, g) => s + g.pos.length / 9, 0) }
}

const z = ([x, y, zz]) => `(${x.toFixed(4)},${(-zz).toFixed(4)},${y.toFixed(4)})`
for (const spec of globalThis.PVTIMES) {
  const [T, drafted, filled] = spec
  form.drafted = Boolean(drafted); form.filled = filled ? { name: true, email: true, phone: true, service: true, message: true } : {}
  pose(T)
  const name = `${String(Math.round(T * 100)).padStart(5, '0')}${drafted ? 'd' : ''}`
  const { lights, bad, tris } = collect(T, `${HERE}/out/${name}.glb`)
  const [x, y, zz, tx, ty, tz, , fov] = cameraAt(T)
  const room = level('room', T)
  const s = ['clear_lights()', `import("${HERE}/out/${name}.glb", as="hero")`, `env("studio_soft", ev=${Math.log2(room * 0.16).toFixed(2)}, bg_ev=-12)`,
    `sun_light("sun", az=-120, el=50, power=${(room * 0.9).toFixed(3)}, color=(0.74,0.82,1.0))`,
    ...lights.map((l, i) => `point_light("p${i}", pos=${z(l.at)}, cd=${(l.i * 683).toFixed(1)}, color=(${l.c.map((c) => c.toFixed(2))}), radius=0.02)`),
    `camera(fov=${fov.toFixed(2)}, pos=${z([x, y, zz])}, target=${z([tx, ty, tz])})`,
    `render(engine="fast", res=(${W},${H}), tone="aces", bloom=0.06, strict=false, ev=0)`]
  fs.writeFileSync(`${HERE}/out/${name}.jolt`, s.join('\n') + '\n')
  console.log(name, 'tris', tris, 'lights', lights.length, bad.length ? `BAD ${[...new Set(bad)]}` : 'ok', 'enter', KEY.ENTER.id)
}
process.exit(0)

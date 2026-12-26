import fs from 'node:fs'
import * as THREE from 'three'
import { createRoot, extend, advance } from '@react-three/fiber'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'

extend(THREE)
globalThis.PV = {}
globalThis.self ??= globalThis
for (const n of ['desk', 'parts']) {
  const b = fs.readFileSync(`${globalThis.PVRAW}/${n}.glb`)
  await new Promise((ok, no) => new GLTFLoader().parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), '', (g) => {
    const nodes = {}
    g.scene.traverse((o) => { if (o.name) nodes[o.name] = o })
    globalThis.PV[n] = { nodes }
    ok()
  }, no))
}
const { clock, SCENES, setAt, story, runClock, goTo, play } = await import('@lcg3/story/clock')
const { aim, MOOD } = await import('@lcg3/world/camera')
const { default: Desk } = await import('@lcg3/world/Desk')
const { Place, Case, Hall } = await import('@lcg3/world/places')
const { pulseLight } = await import('@lcg3/world/light')
const S = {}
for (const [set, list] of Object.entries({
  codex: [Case, (await import('@lcg3/components/P03-C02-SixCoreCapabilities/Scene')).default],
  work: [Hall, ...(await Promise.all([import('@lcg3/components/P10-C01-StaffingIntroduction/Scene'), import('@lcg3/components/P10-C02-StaffingModels/Scene'), import('@lcg3/components/P10-C03-StaffingDeliveryProcess/Scene'), import('@lcg4/components/P11-C01-AIServicesIntroduction/Scene'), import('@lcg4/components/P11-C02-AIUseCases/Scene'), import('@lcg4/components/P11-C03-AIDeliveryProcess/Scene')])).map((m) => m.default)],
  dgx: (await Promise.all([import('@lcg4/components/P07-C01-InsightsIntroduction/Scene'), import('@lcg4/components/P07-C02-TechnologyPerspectives/Scene')])).map((m) => m.default),
})) S[set] = list

const [W, H] = [768, 432]
const el = () => ({ style: {}, addEventListener() {}, removeEventListener() {}, setAttribute() {}, appendChild() {} })
globalThis.document ??= { body: el(), createElement: el, getElementById: () => null }
globalThis.window ??= { addEventListener() {}, removeEventListener() {} }
const canvas = { ...el(), width: W, height: H, getContext: () => null, parentElement: null }
const gl = { domElement: canvas, render() {}, setPixelRatio() {}, setSize() {}, shadowMap: {}, xr: { addEventListener() {}, removeEventListener() {} }, dispose() {}, forceContextLoss() {}, renderLists: { dispose() {} } }
const root = createRoot(canvas)
await root.configure({ gl: () => gl, size: { width: W, height: H, top: 0, left: 0 }, frameloop: 'never', dpr: 1 })
let failed = null
process.on('unhandledRejection', (e) => { failed = e })
const store = root.render(<>
  <pointLight ref={(l) => { pulseLight.ref = l }} />
  <Desk />
  {Object.entries(S).map(([set, list]) => <Place key={set} set={set}>{list.map((C, i) => <C key={i} />)}</Place>)}
</>)
await new Promise((r) => setTimeout(r, 1200))
if (failed) { console.log('RENDER ERROR', failed); process.exit(1) }
const { scene, camera } = store.getState()
let time = 0
function pose(T) {
  clock.T = T
  pulseLight.strength = 0
  if (pulseLight.ref) pulseLight.ref.intensity = 0
  advance((time += 33)); pulseLight.strength = 0; advance((time += 33))
  scene.updateMatrixWorld(true)
  return aim(camera, { width: W, height: H }, T, false)
}
const seen = (o, fn) => { if (!o.visible) return; fn(o); o.children.forEach((c) => seen(c, fn)) }

if (globalThis.PVCHECK) {
  // Numbers stay finite, the same time gives the same picture from both sides, and how much is drawn.
  const print = (T) => { pose(T); let bad = 0; let draws = 0; let tris = 0; const h = []; seen(scene, (o) => { for (const e of o.matrixWorld.elements) if (!Number.isFinite(e)) bad += 1; if (o.isMesh) { draws += 1; tris += (o.geometry.index?.count ?? o.geometry.attributes.position.count) / 3; h.push(...o.matrixWorld.elements) } }); return { bad, draws, tris, h } }
  let bad = 0; let worst = [0, 0]; let most = [0, 0]; const first = new Map()
  const times = Array.from({ length: story.dur * 2 + 1 }, (_, i) => i * 0.5)
  for (const T of times) { const p = print(T); bad += p.bad; if (p.draws > worst[0]) worst = [p.draws, T]; if (p.tris > most[0]) most = [Math.round(p.tris), T]; first.set(T, p.h) }
  let differ = 0
  for (const T of times.reverse()) { const { h } = print(T); const a = first.get(T); if (a.length !== h.length || a.some((v, i) => Math.abs(v - h[i]) > 1e-6)) differ += 1 }
  console.log('CHECK bad numbers', bad, '| backwards differs', differ, 'of', times.length, '| most draws', worst, '| most triangles', most)
  const G = globalThis.PVS; G.order = SCENES.map((s) => s.id)
  const off = runClock(); const step = (ms) => [...G.fns].forEach((f) => f(0, ms)); let miss = 0
  for (let T = 0.1; T < story.dur; T += 0.5) { goTo(T); for (let i = 0; i < 60; i += 1) step(100); miss = Math.max(miss, Math.abs(clock.T - T)) }
  let done = false; let n = 0; play(20, 24, () => { done = true }); while (!done && n < 2000) { step(16.7); n += 1 }
  console.log('CHECK scroll: worst miss', miss.toFixed(3), 's | play 4 s took', (n / 60).toFixed(1)); off()
}

function glb(groups, file) {
  const bin = []; let size = 0
  const j = { asset: { version: '2.0' }, scene: 0, scenes: [{ nodes: [] }], nodes: [], meshes: [], materials: [], accessors: [], bufferViews: [], extensionsUsed: ['KHR_materials_emissive_strength'] }
  const view = (buf) => { j.bufferViews.push({ buffer: 0, byteOffset: size, byteLength: buf.byteLength }); bin.push(Buffer.from(buf.buffer, buf.byteOffset, buf.byteLength)); size += buf.byteLength; return j.bufferViews.length - 1 }
  for (const g of groups) {
    if (!g.pos.length) continue
    const pos = new Float32Array(g.pos); const n = pos.length / 3
    const min = [1e9, 1e9, 1e9]; const max = [-1e9, -1e9, -1e9]
    for (let i = 0; i < pos.length; i += 1) { min[i % 3] = Math.min(min[i % 3], pos[i]); max[i % 3] = Math.max(max[i % 3], pos[i]) }
    j.accessors.push({ bufferView: view(pos), componentType: 5126, count: n, type: 'VEC3', min, max }, { bufferView: view(new Float32Array(g.nor)), componentType: 5126, count: n, type: 'VEC3' })
    const m = g.mat; const top = Math.max(...m.emissive, 1)
    j.materials.push({ doubleSided: true, pbrMetallicRoughness: { baseColorFactor: [...m.color, m.opacity], metallicFactor: m.metalness, roughnessFactor: m.roughness }, emissiveFactor: m.emissive.map((c) => c / top), extensions: { KHR_materials_emissive_strength: { emissiveStrength: top } }, ...(m.opacity < 1 ? { alphaMode: 'BLEND' } : {}) })
    j.meshes.push({ primitives: [{ attributes: { POSITION: j.accessors.length - 2, NORMAL: j.accessors.length - 1 }, material: j.materials.length - 1 }] }); j.nodes.push({ mesh: j.meshes.length - 1 }); j.scenes[0].nodes.push(j.nodes.length - 1)
  }
  j.buffers = [{ byteLength: size }]
  let js = Buffer.from(JSON.stringify(j)); js = Buffer.concat([js, Buffer.alloc((4 - (js.length % 4)) % 4, 32)])
  const h = Buffer.alloc(20); h.writeUInt32LE(0x46546c67, 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + js.length + size, 8); h.writeUInt32LE(js.length, 12); h.writeUInt32LE(0x4e4f534a, 16)
  const b = Buffer.alloc(8); b.writeUInt32LE(size, 0); b.writeUInt32LE(0x004e4942, 4)
  fs.writeFileSync(file, Buffer.concat([h, js, b, ...bin]))
}
function collect(file) {
  const map = new Map(); const v = new THREE.Vector3(); const nm = new THREE.Matrix3(); const eye = camera.position
  const group = (mat) => { const k = JSON.stringify(mat); if (!map.has(k)) map.set(k, { mat, pos: [], nor: [] }); return map.get(k) }
  const round = (c) => +c.toFixed(3)
  seen(scene, (o) => {
    if (!o.isMesh) return
    const { geometry: g, material: m } = o; const P = g.attributes.position; const N = g.attributes.normal; const I = g.index
    const n = I ? I.count : P.count; const at = (i) => (I ? I.getX(i) : i)
    if (g.attributes.aNext) {
      const U = g.attributes.uv; const D = g.attributes.aNext
      const out = group({ color: [0, 0, 0], roughness: 1, metalness: 0, opacity: 1, emissive: [...m.uTint].map((e) => +(e * m.uGain * 1.5).toFixed(1)) })
      const p = (i) => { v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); const d = new THREE.Vector3().fromBufferAttribute(D, i).transformDirection(o.matrixWorld); const s = d.cross(v.clone().sub(eye)).normalize(); return v.clone().addScaledVector(s, U.getY(i) * m.uWidth * 0.28).toArray() }
      for (let i = 0; i < n; i += 3) { const a = [at(i), at(i + 1), at(i + 2)]; const us = a.map((k) => U.getX(k)); if (Math.max(...us) > m.uHead || Math.min(...us) < m.uTail) continue; a.forEach((k) => { out.pos.push(...p(k)); out.nor.push(0, 1, 0) }) }
      return
    }
    nm.getNormalMatrix(o.matrixWorld)
    const out = group({ color: m.color.toArray().map(round), roughness: round(m.roughness), metalness: round(m.metalness), opacity: m.transparent ? round(m.opacity) : 1, emissive: m.emissive.toArray().map((c) => round(c * m.emissiveIntensity)) })
    for (let i = 0; i < n; i += 1) { const k = at(i); out.pos.push(...v.fromBufferAttribute(P, k).applyMatrix4(o.matrixWorld).toArray()); out.nor.push(...v.fromBufferAttribute(N, k).applyMatrix3(nm).normalize().toArray()) }
  })
  glb([...map.values()], file)
}
const z = ([x, y, c]) => `(${x.toFixed(4)},${(-c).toFixed(4)},${y.toFixed(4)})`
for (const T of globalThis.PVTIMES) {
  const { target } = pose(T)
  const name = String(Math.round(T * 100)).padStart(5, '0'); const file = `${globalThis.PVOUT.replaceAll('\\', '/')}/out/${name}`
  collect(`${file}.glb`)
  const mood = MOOD[setAt(T).set]; const [[a, b, c], strength] = mood.key
  // The shifted view is drawn as a wider picture and cut by sheet.py.
  const wide = Math.round(W * 1.4); const p = pulseLight.ref
  const az = (Math.atan2(-c, a) * 180) / Math.PI; const elv = (Math.atan2(b, Math.hypot(a, c)) * 180) / Math.PI
  const [r0, r1, r2] = mood.rim[0]
  fs.writeFileSync(`${file}.jolt`, `${['clear_lights()', `import("${file}.glb", as="hero")`, `env("studio_3point", ev=${Math.log2(mood.env * 0.8).toFixed(2)}, bg_ev=-9)`,
    `sun_light("sun", az=${az.toFixed(1)}, el=${elv.toFixed(1)}, power=${(strength / (a * a + b * b + c * c)).toFixed(2)}, color=(1,0.96,0.9))`,
    `sun_light("rim", az=${((Math.atan2(-r2, r0) * 180) / Math.PI).toFixed(1)}, el=${((Math.atan2(r1, Math.hypot(r0, r2)) * 180) / Math.PI).toFixed(1)}, power=${mood.rim[1].toFixed(2)}, color=(0.6,0.8,1))`,
    ...(p?.intensity > 0 ? [`point_light("pulse", pos=${z(p.position.toArray())}, cd=${(p.intensity * 200).toFixed(1)}, color=(0.8,0.9,1), radius=0.05)`] : []),
    `camera(fov=${camera.fov.toFixed(2)}, pos=${z(camera.position.toArray())}, target=${z(target)})`,
    `render(engine="fast", res=(${wide},${H}), tone="aces", bloom=0.05, strict=false, ev=0)`].join('\n')}\n`)
}
process.exit(0)
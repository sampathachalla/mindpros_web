// P05-C03 · the colonnade that rises as the gold light passes, and the hall with
// four platforms. The contract sheet splits into four; each becomes an object.
import { useMemo, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { Sparkles } from '@react-three/drei'
import { clamp, clock, CUT, mix, ss, story } from '../../story/clock'
import { During, LightPart } from '../../world/Light'
import { Copies, Part } from '../../world/models'
import { credentials } from './content'
import { labels } from './labels'

const { hx: PLACES, ht: LIGHTS, hallZ: Z } = story
const [TX] = story.tex
const PAIRS = Array.from({ length: 22 }, (_, i) => ({ side: i % 2 ? 1 : -1, z: -138 - (i >> 1) * 4.7, delay: (i >> 1) * 0.072 }))
const CROSS = Array.from({ length: 6 }, (_, i) => ({ side: 0, z: -138 - i * 9.4, delay: i * 0.144 }))
const PILASTERS = Array.from({ length: 16 }, (_, i) => [(i % 2 ? 1 : -1) * 14.6, 0, -192 - (i >> 1) * 4.6])
const colonnade = (t) => clamp((t - 22.9) / 2.5, 0, 1.3)

// Copies that grow out of the floor ('rise') or come down into place ('drop').
function Raised({ name, surface, list, x, y, dz = 0, late = 0, drop = false }) {
  const mesh = useRef(null)
  const place = useRef(null)
  useFrame(() => {
    if (clock.t < 20 || clock.t > CUT.table) return
    const all = colonnade(clock.t)
    const p = place.current
    list.forEach(({ side, z, delay }, i) => {
      const up = ss(delay + late, delay + late + 0.3, all)
      p.position.set(side * x, y + (drop ? (1 - up) * 7 : 0), z + dz)
      p.scale.set(1, drop ? 1 : Math.max(up, 0.0001), 1)
      if (up < 0.004) p.scale.setScalar(0)
      p.updateMatrix()
      mesh.current.setMatrixAt(i, p.matrix)
    })
    mesh.current.instanceMatrix.needsUpdate = true
  })
  return (
    <>
      <group ref={place} visible={false} />
      <Copies ref={mesh} name={name} count={list.length} surface={surface} />
    </>
  )
}

function Colonnade() {
  return (
    <>
      <Raised name="k_base" surface="graphite" list={PAIRS} x={5.8} y={0} />
      <Raised name="k_column" surface="silver" list={PAIRS} x={5.8} y={0.5} />
      <Raised name="k_capital" surface="graphite" list={PAIRS} x={5.8} y={8.5} late={0.12} drop />
      <Raised name="k_beam" surface="graphite" list={PAIRS} x={5.8} y={9} dz={-2.35} late={0.18} drop />
      <Raised name="k_beam_line" surface="rim" list={PAIRS} x={5.8} y={9} dz={-2.35} late={0.18} drop />
      <Raised name="k_cross" surface="graphite" list={CROSS} x={0} y={9.8} late={0.24} drop />
    </>
  )
}

// The face of a sheet: a short heading and lines, drawn once.
function drawSheet(heading) {
  const canvas = document.createElement('canvas')
  canvas.width = 768
  canvas.height = 1024
  const c = canvas.getContext('2d')
  c.fillStyle = '#eaf4ff'
  c.font = '600 78px "Inter Tight", Inter, "Segoe UI", sans-serif'
  heading.forEach((line, i) => c.fillText(line, 60, 210 + i * 88))
  c.fillStyle = '#2f5d86'
  for (const [i, w] of [620, 560, 600, 420, 0, 610, 580, 640, 300].entries()) c.fillRect(62, 560 + i * 42, w, 10)
  return canvas
}

function Sheet({ index, heading }) {
  const group = useRef(null)
  const canvas = useMemo(() => drawSheet(heading), [heading])
  useFrame(() => {
    const { t } = clock
    const g = group.current
    g.visible = t > 20.35 && t < 26.75 && (index === 0 || t > 22.6)
    if (!g.visible) return
    const out = ss(20.3, 21.1, t)
    const fly = ss(22.8, 25.9, t)
    const gone = ss(25.7, 26.7, t)
    const spread = ss(22.6, 23.3, t) * (index - 1.5)
    // While the HTML panel is open it stands in for the sheet.
    const hidden = ss(21, 21.5, t) * (1 - ss(22.45, 22.8, t))
    const x = mix(TX, mix(11.6, 16.6, ss(20.8, 21.5, t)), out)
    g.position.set(
      mix(x, PLACES[index], fly) + spread * 1.7 * (1 - fly),
      mix(7.8, 3.05, fly) + Math.sin(fly * Math.PI) * 2,
      mix(mix(-116.5, -113, out), Z + 0.4, fly),
    )
    g.rotation.set(-0.05, mix(1.1, -0.3, out) * (1 - fly) + Math.sin(fly * Math.PI) * (index - 1.5) * 0.22, 0)
    g.scale.setScalar(mix(0.05, 1, out) * mix(1, 0.62, fly) * (1 - gone * 0.98) * Math.max(0.001, 1 - hidden))
  })
  return (
    <group ref={group}>
      <Part name="k_sheet" surface="sheet" />
      <Part name="k_sheet_line" surface="rim" />
      <Part name="k_sheet_mark" surface="gold" />
      <mesh position-z={0.046}>
        <planeGeometry args={[4.4, 5.87]} />
        <meshBasicMaterial transparent depthWrite={false}><canvasTexture attach="map" args={[canvas]} colorSpace="srgb" anisotropy={8} /></meshBasicMaterial>
      </mesh>
    </group>
  )
}

const FIGURES = [[0, -1.2, 0.35, 1.12], [-0.95, -1.2, -0.2, 0.92], [0.95, -1.2, -0.2, 0.92]]

// One credential: turns slowly, and lights up when its gold path arrives.
function Credential({ index, object }) {
  const group = useRef(null)
  const inlay = useRef(null)
  const lamp = useRef(null)
  const path = useRef(null)
  useFrame((state) => {
    const { t, T } = clock
    const come = ss(25.9 + index * 0.1, 26.9 + index * 0.1, t)
    const lit = ss(LIGHTS[index], LIGHTS[index] + 0.7, T)
    const now = lit * (index < 3 ? 1 - 0.45 * ss(LIGHTS[index] + 1.9, LIGHTS[index] + 2.7, T) : 1)
    const idle = state.clock.elapsedTime
    group.current.scale.setScalar(Math.max(0.001, come * (0.98 + 0.08 * now)))
    group.current.rotation.y = (index === 3 ? 0.12 : 0.36) * Math.sin(idle * 0.5 + index * 1.3) + (1 - come) * 3
    group.current.position.y = 3.05 + Math.sin(idle * 0.8 + index) * 0.05
    inlay.current?.color.setRGB(mix(0.12, 2.4, now), mix(0.36, 1.25, now), mix(0.6, 0.34, now))
    lamp.current.intensity = 5 + 60 * now
    path.current = lit
  })
  const parts = object === 'people'
    ? FIGURES.map(([x, y, z, s], i) => <Part key={x} name={['k_person', 'k_person_c', 'k_person_b'][i]} surface="suit" position={[x, y, z]} scale={s} />)
    : (
      <>
        <Part name={`k_${object}_body`} surface="steel" />
        <Part name={`k_${object}_inlay`}><meshBasicMaterial ref={inlay} /></Part>
      </>
    )
  return (
    <>
      <group position={[PLACES[index], 0, Z]}>
        <Part name="k_platform" surface="graphite" />
        <Part name="k_platform_line" surface="rim" />
        <group ref={group}>{parts}</group>
        <pointLight ref={lamp} color="#ffc27a" distance={9} decay={2} position={[0, 4.6, 2.6]} />
      </group>
      <LightPart name={`fork_${index}`} uGold={1} uFlow={0} uGain={1.4} update={(m, _, T) => { m.uHead = ss(LIGHTS[index] - 0.7, LIGHTS[index] + 0.25, T) }} />
    </>
  )
}

// Keeps each HTML label under its platform.
function Labels() {
  const point = useRef(null)
  useFrame(({ camera }) => {
    if (clock.t < 26 || clock.t > CUT.table) return
    PLACES.forEach((x, i) => {
      const el = labels[i].current
      if (!el) return
      const p = point.current.position.set(x, 0, Z + 2).project(camera)
      el.style.left = `${((p.x + 1) / 2) * 100}%`
      el.style.top = `${((1 - p.y) / 2) * 100}%`
    })
  })
  return <group ref={point} visible={false} />
}

const SHEETS = credentials.map(({ sheet }, i) => (i ? [sheet] : ['DIR-CPO-', '5652']))
const BARS = Array.from({ length: 15 }, (_, i) => i - 7)

export default function Scene() {
  return (
    <During from={20.3} to={CUT.table}>
      <Colonnade />
      <LightPart name="clauses" uFlow={0} uGain={1.3} update={(m, t) => { m.uReveal = colonnade(t) }} />
      <LightPart name="hall_lines" uGain={0.9} />
      {PILASTERS.map((p) => <Part key={p.join()} name="k_pilaster" surface="graphite" position={p} />)}
      <mesh position={[0, 8, -228]}>
        <boxGeometry args={[38, 16, 0.6]} />
        <meshStandardMaterial color="#10151c" roughness={0.4} metalness={0.8} />
      </mesh>
      {BARS.map((i) => (
        <mesh key={i} position={[i * 2.1, (13.5 - Math.abs(i) * 0.7) / 2, -227.5]}>
          <boxGeometry args={[0.06, 13.5 - Math.abs(i) * 0.7, 0.06]} />
          <meshBasicMaterial color={[0.1, 0.32, 0.52]} />
        </mesh>
      ))}
      <mesh position={[0, 0, -202]} rotation-x={-Math.PI / 2}>
        <planeGeometry args={[120, 130]} />
        <meshStandardMaterial color="#05080d" roughness={0.26} metalness={0.8} />
      </mesh>
      {SHEETS.map((heading, i) => <Sheet key={heading.join()} index={i} heading={heading} />)}
      {credentials.map(({ object }, i) => <Credential key={object} index={i} object={object} />)}
      <Labels />
      <pointLight color="#9fcbff" intensity={300} distance={45} decay={2} position={[0, 13, -200]} />
      <Sparkles count={130} scale={[24, 12, 95]} position={[0, 7, -180]} size={18} speed={0.2} opacity={0.35} color="#9fd8ff" />
    </During>
  )
}

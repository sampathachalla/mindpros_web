// P09-C05 · the words find a world, inside the keyboard: the camera drops through
// the globe key, the keys lift overhead, and a globe of light floats over the
// circuit board. It turns until North America faces us and the five offices rise.
import { useLayoutEffect, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { useTexture } from '@react-three/drei'
import { clamp, clock, ease, h1, mix, pop, spring, ss, story } from '../../story/clock'
import { offices } from '../../story/offices'
import { Glows, Trace } from '../../world/light'
import { Part } from '../../world/models'
import { COOL, grow } from '../../world/shapes'

const RAD = Math.PI / 180
const MAPS = { world: `${import.meta.env.BASE_URL}cinematic/LCG09/_group/v001/globe_world.webp`, region: `${import.meta.env.BASE_URL}cinematic/LCG09/_group/v001/globe_region.webp` }
useTexture.preload(Object.values(MAPS))

const { at: CENTRE, r: R, lon: FACING } = story.globe
const TALL = (R / 0.3) * 1.55 // the guide's globe has radius 0.3
const ARRIVE = 34.2 // the globe rises from the board
const LEAVE = 48.3 // the keys come down again and we run on along the board

const settled = (T) => 1 - ss(47.2, 47.6, T) // offices and arcs go before the globe shrinks

const lerp3 = (a, b, k) => a.map((v, j) => mix(v, b[j], k))
const onGlobe = (direction, r) => {
  const length = Math.hypot(...direction)
  return direction.map((v, j) => CENTRE[j] + (v / length) * r)
}
const outward = offices.map(({ at }) => at.map((v, j) => v - CENTRE[j]))
const feet = outward.map((d) => onGlobe(d, R))
const tops = outward.map((d, i) => onGlobe(d, R + offices[i].h * TALL * 0.8))

// Seven arcs of light: [from, to, starts at, height].
const LINKS = [[0, 1, 40.1, 0.03], [1, 2, 41.4, 0.02], [2, 0, 42.4, 0.014], [0, 3, 42.7, 0.016], [3, 4, 44, 0.018], [4, 0, 45.2, 0.022], [3, 1, 45.6, 0.035]]
  .map(([a, b, start, height]) => ({
    start,
    lines: [Array.from({ length: 25 }, (_, i) => onGlobe(lerp3(outward[a], outward[b], i / 24), R + 0.004 + height * 1.467 * Math.sin((i / 24) * Math.PI)))],
  }))

// The way out: light runs along the circuit board under the keys, towards F5.
const BOARD = -0.332 // just above the board
const copper = (i) => {
  const lane = (i - 9) * 0.17 + (h1(i) - 0.5) * 0.06
  const turn = -6.9 + h1(i + 20) * 1.6
  const [x0, z0, x1] = [-8.5 + h1(i + 40) * 0.6, 2.45 + lane * 0.55, -4.6 + h1(i + 60) * 2.2]
  const z1 = -1.1 + lane * 0.8
  const bend = Math.min(1.8, z0 - z1)
  return [[x0, BOARD, z0], [turn, BOARD, z0], [turn + bend, BOARD, z0 - bend], [turn + bend, BOARD, z1], [Math.max(turn + bend + 0.2, x1), BOARD, z1]]
}
const COPPER = Array.from({ length: 19 }, (_, i) => copper(i))
const WARM_COPPER = COPPER.filter((_, i) => i % 3 !== 1)
const COOL_COPPER = COPPER.filter((_, i) => i % 3 === 1)
const copperLight = (T) => [ss(47.8, 49.9, T), 0.8 * (1 - ss(51.2, 51.9, T))]

// The board under the globe: lines leave a ring of light in all directions.
const [CX, , CZ] = CENTRE
const RINGS = [0.36, 0.52].map((r) => Array.from({ length: 65 }, (_, i) => [CX + Math.cos((i / 64) * Math.PI * 2) * r, BOARD, CZ + Math.sin((i / 64) * Math.PI * 2) * r]))
const RAYS = Array.from({ length: 44 }, (_, i) => {
  const a = Math.round((i / 44) * 8) * (Math.PI / 4) // boards only know eight directions
  const start = (i / 44) * Math.PI * 2
  const [x, z] = [CX + Math.cos(start) * 0.52, CZ + Math.sin(start) * 0.52]
  const one = 0.35 + h1(i + 80) * 1.1
  const b = a + (h1(i + 90) > 0.5 ? 1 : -1) * (Math.PI / 4)
  const two = one + 0.4 + h1(i + 100) * 1.4
  const p = [x + Math.cos(a) * one, z + Math.sin(a) * one]
  const q = [p[0] + Math.cos(b) * (two - one), p[1] + Math.sin(b) * (two - one)]
  const far = 1.5 + h1(i + 110) * 5
  return [[x, BOARD, z], [p[0], BOARD, p[1]], [q[0], BOARD, q[1]], [q[0] + Math.cos(a) * far, BOARD, q[1] + Math.sin(a) * far]]
    .map(([px, y, pz]) => [clamp(px, -11, 11), y, clamp(pz, -2.9, 3.05)])
})
const WARM_RAYS = RAYS.filter((_, i) => i % 3 === 0)
const COOL_RAYS = RAYS.filter((_, i) => i % 3 !== 0)
const rayLight = (T) => [ss(33.2, 35, T), 0.7 * (1 - ss(47.6, 48.8, T))]
const ringLight = (T) => [ss(33.2, 33.9, T), 1 - ss(47.6, 48.6, T)]

function officeLight(T, put) {
  if (settled(T) === 0) return
  offices.forEach(({ t }, i) => put(i, onGlobe(outward[i], R + 0.004), 0.075, ss(t - 0.1, t + 0.2, T) * (0.05 + 0.7 * Math.exp(-Math.max(0, T - t) * 2.5))))
}

function Globe() {
  const dome = useRef(null)
  const turn = useRef(null)
  const maps = useTexture(MAPS)
  useFrame(() => {
    const { T } = clock
    grow(dome.current, pop(T, ARRIVE, LEAVE, 0.7))
    dome.current.position.y = mix(BOARD, CENTRE[1], ss(ARRIVE, ARRIVE + 1.3, T))
    turn.current.rotation.y = -FACING * RAD - (1 - ease((T - ARRIVE) / 4.9)) * 4.4
  })
  return (
    <group ref={dome} position={CENTRE}>
      <group ref={turn}>
        <group rotation={[0, -Math.PI / 2, 0]}>
          <mesh>
            <sphereGeometry args={[R, 72, 48]} />
            <meshStandardMaterial map={maps.world} emissiveMap={maps.world} emissive="#ffffff" emissiveIntensity={1.1} roughness={0.7} />
          </mesh>
          <mesh>
            <sphereGeometry args={[R * 1.0015, 72, 48, 52 * RAD, 96 * RAD, 26 * RAD, 56 * RAD]} />
            <meshStandardMaterial map={maps.region} map-anisotropy={8} emissiveMap={maps.region} emissive="#ffffff" emissiveIntensity={1.1} roughness={0.7} />
          </mesh>
        </group>
      </group>
    </group>
  )
}

function Office({ index }) {
  const place = useRef(null)
  const tower = useRef(null)
  const { t, h } = offices[index]
  useLayoutEffect(() => {
    place.current.lookAt(...onGlobe(outward[index], R * 3))
  }, [index])
  useFrame(() => {
    grow(tower.current, h * TALL * spring((clock.T - t) / 0.9) * settled(clock.T))
  })
  return (
    <group ref={place} position={feet[index]}>
      <group rotation={[Math.PI / 2, 0, 0]}>
        <Part name="globe_office" look="light" ref={tower} />
      </group>
    </group>
  )
}

// Moves the labels in the text layer: where, from the tower's top, in a 1920 wide picture.
const SHIFT = [[230, 30], [-200, -10], [210, 110], [-220, -85], [190, -60]]
function Labels() {
  const probe = useRef(null)
  useFrame(({ camera, size }) => {
    const { T } = clock
    probe.current ??= camera.position.clone()
    const s = clamp(size.width / 1920, 0.4, 1)
    offices.forEach(({ t, label, line }, i) => {
      if (!label.current || !line.current) return
      const opacity = ss(t + 0.15, t + 0.45, T) * (1 - ss(47.2, 47.6, T))
      for (const el of [label.current, line.current]) {
        el.style.opacity = opacity
        el.style.visibility = opacity > 0.01 ? 'visible' : 'hidden'
      }
      if (opacity <= 0.01) return
      const p = probe.current.set(...tops[i]).project(camera)
      const from = [(p.x * 0.5 + 0.5) * size.width, (0.5 - p.y * 0.5) * size.height]
      const [dx, dy] = SHIFT[i].map((v) => v * s)
      label.current.style.transform = `translate(${from[0] + dx}px, ${from[1] + dy}px) translate(${dx > 0 ? 0 : -100}%, -0.8em)`
      line.current.style.transform = `translate(${from[0]}px, ${from[1]}px) rotate(${Math.atan2(dy, dx)}rad) scaleX(${Math.hypot(dx, dy) - 8})`
    })
  })
  return null
}

export default function Presence() {
  return (
    <>
      <Globe />
      {offices.map(({ name }, i) => <Office key={name} index={i} />)}
      {LINKS.map(({ start, lines }) => (
        <Trace key={start} lines={lines} width={0.0038} base={0.9} update={(T) => [ss(start, start + 0.8, T), 1.5 * settled(T)]} />
      ))}
      <Glows count={offices.length} update={officeLight} />
      <Trace lines={RINGS} width={0.012} tint={COOL} base={0.9} update={ringLight} />
      <Trace lines={WARM_RAYS} width={0.009} update={rayLight} />
      <Trace lines={COOL_RAYS} width={0.009} tint={COOL} update={rayLight} />
      <Trace lines={WARM_COPPER} width={0.008} update={copperLight} />
      <Trace lines={COOL_COPPER} width={0.008} tint={COOL} update={copperLight} />
      <Labels />
    </>
  )
}

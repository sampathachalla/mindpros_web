// LCG03 + LCG04 · the models built with Sculta and Blender (make_parts.py,
// build_world.py) and the ways to place and move them. Nodes in the files are
// named object__surface and bring their material from Blender.
import { createContext, use, useMemo, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { useGLTF } from '@react-three/drei'
import { clock, story } from '../story/clock'
import { finish, isGlass } from './surface'

const BASE = `${import.meta.env.BASE_URL}cinematic/LCG03/_group/v001/`
const DRACO = `${import.meta.env.BASE_URL}draco/`
const FILES = [`${BASE}desk.glb`, `${BASE}parts.glb`]
for (const file of FILES) useGLTF.preload(file, DRACO, false)

// object name -> [[surface, geometry, material]]
const libraries = new WeakMap()
function library(nodes) {
  if (libraries.has(nodes)) return libraries.get(nodes)
  const all = {}
  for (const [id, node] of Object.entries(nodes)) {
    const [name, surface] = id.split('__')
    if (surface && node.geometry) (all[name] ??= []).push([surface, node.geometry, finish(node.material, surface)])
  }
  libraries.set(nodes, all)
  return all
}

const DESK = /^(pad|key_(white|wide|frost)|spark|cable$|desk|sign_[a-z])/
export function useParts(name) {
  const { nodes } = useGLTF(FILES[DESK.test(name) ? 0 : 1], DRACO, false)
  return library(nodes)[name]
}

// One object. `skip` leaves a surface out, e.g. the lens of a lamp that is lit elsewhere.
export function Part({ name, skip, shadow = true, children, ...props }) {
  const meshes = useParts(name)
  if (import.meta.env.DEV && !meshes) throw new Error(`No part named ${name}`)
  return (
    <group {...props}>
      {meshes.map(([surface, geometry, material]) => surface !== skip && (
        <mesh key={surface} geometry={geometry} material={material} castShadow={shadow && !isGlass(surface)} receiveShadow />
      ))}
      {children}
    </group>
  )
}

// The time of a shot, for everything inside it.
const ShotContext = createContext({ from: 0, on: () => true })
const FULL = { lead: 2.2, tail: 3 }

// Everything of one shot, at its place in the world. Only there while the camera can see it.
export function Shot({ id, lead = FULL.lead, tail = FULL.tail, children }) {
  const group = useRef(null)
  const { from, to, at, enter = 0 } = story.shots[id]
  // The clock of a shot starts when the camera has come in.
  const value = useMemo(() => ({ from: from + enter, on: () => clock.T >= from - lead && clock.T <= to + tail }), [from, to, enter, lead, tail])
  useFrame(() => { group.current.visible = value.on() })
  return <ShotContext value={value}><group ref={group} position={at}>{children}</group></ShotContext>
}

// pose(group, t) places a group every frame, t in seconds since the shot began.
export function Rig({ pose, children, ...props }) {
  const group = useRef(null)
  const { from, on } = use(ShotContext)
  useFrame(() => { if (on()) pose(group.current, clock.T - from) })
  return <group ref={group} {...props}>{children}</group>
}

export function useShotFrame(fn) {
  const { from, on } = use(ShotContext)
  useFrame(() => { if (on()) fn(clock.T - from) })
}

const COLORS = { cool: '#cfe6ff', amber: '#ff9a2e', mint: '#5dffb8', copper: '#ff8a4c' }
// A signal lamp. on(t) is 0 to 1.
export function Lamp({ color = 'cool', on, ...props }) {
  const lens = useRef(null)
  const [[, geometry]] = useParts('lamp').filter(([surface]) => surface === 'lens')
  useShotFrame((t) => { lens.current.emissiveIntensity = 5 * on(t) })
  return (
    <Part name="lamp" skip="lens" {...props}>
      <mesh geometry={geometry}>
        <meshStandardMaterial ref={lens} color="#39424c" roughness={0.2} emissive={COLORS[color]} emissiveIntensity={0} />
      </mesh>
    </Part>
  )
}

// A glowing face of a part: probe, scanner, ceiling lamp. on(t) is 0 to 1.
export function Lit({ name, surface = 'lens', color = 'cool', strength = 3, on, ...props }) {
  const material = useRef(null)
  const [, geometry] = useParts(name).find(([id]) => id === surface)
  useShotFrame((t) => { material.current.emissiveIntensity = strength * on(t) })
  return (
    <mesh geometry={geometry} {...props}>
      <meshStandardMaterial ref={material} color="#20262d" roughness={0.3} emissive={COLORS[color]} emissiveIntensity={0} />
    </mesh>
  )
}

// A compression spring between two heights: [bottom, top] = ends(t). `name` spring (1 high) or spring_s (0.5 high).
export function Spring({ name = 'spring', wide = 1, ends, ...props }) {
  const high = name === 'spring' ? 1 : 0.5
  return (
    <group {...props}>
      <Rig pose={(g, t) => {
        const [low, top] = ends(t)
        g.position.y = low
        g.scale.set(wide, (top - low) / high, wide)
      }}
      >
        <Part name={name} />
      </Rig>
    </group>
  )
}

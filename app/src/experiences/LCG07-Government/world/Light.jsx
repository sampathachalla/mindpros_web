// LCG07 · light lines, windows and the one gold light that carries the story.
import { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { along, clock, CUT, mix, ss, story } from '../story/clock'
import { Signal, useSurfaceTextures } from './materials'
import { Part } from './models'

// A light part of world.glb. update(material, t, T) sets its uniforms from the clocks.
export function LightPart({ name, update, position, scale, ...uniforms }) {
  const material = useRef(null)
  const { rooms } = useSurfaceTextures()
  useFrame((state) => {
    const m = material.current
    if (!m) return
    m.uTime = state.clock.elapsedTime
    update?.(m, clock.t, clock.T)
  })
  return (
    <Part name={name} position={position} scale={scale} renderOrder={3} frustumCulled={false}>
      <Signal ref={material} uRooms={rooms} {...uniforms} />
    </Part>
  )
}

// A group shown only between two scene times.
export function During({ from, to, children }) {
  const group = useRef(null)
  useFrame(() => {
    if (group.current) group.current.visible = clock.t >= from && clock.t < to
  })
  return <group ref={group}>{children}</group>
}

const { thread_1: intoCity, thread_2: toTexas, thread_3: toHall } = story.paths
const h1 = (t) => ss(8.2, 11.2, t)
const h2 = (t) => ss(12.2, 18.6, t)
const h3 = (t) => ss(22.6, 27.6, t)

function headAt(t) {
  if (t >= CUT.table) return [mix(-8, story.plot[0] - story.plot[2], ss(30.4, 31.8, t)), 0.6, story.plot[1]]
  if (t < 12.2) return along(intoCity, h1(t))
  return t < 22.6 ? along(toTexas, h2(t)) : along(toHall, h3(t))
}

function headSize(t) {
  if (t >= CUT.table) return 1 - ss(31.8, 33, t)
  if (t > 27) return 1 - ss(27.4, 28, t)
  return t > 18.4 && t < 22.6 ? 1 - ss(18.4, 18.9, t) : 1
}

export function GoldLight() {
  const head = useRef(null)
  const lamp = useRef(null)
  useFrame((state) => {
    const { t } = clock
    if (!head.current || !lamp.current) return
    const size = headSize(t)
    head.current.position.set(...headAt(t))
    head.current.scale.setScalar(Math.max(0.001, size * (1 + 0.08 * Math.sin(state.clock.elapsedTime * 3))))
    lamp.current.intensity = 260 * size
  })
  return (
    <>
      <During from={0} to={14.2}><LightPart name="thread_1" uGold={1} uFlow={0} uGain={1.6} update={(m, t) => { m.uHead = h1(t) }} /></During>
      <During from={11.9} to={24}><LightPart name="thread_2" uGold={1} uFlow={0} uGain={1.6} update={(m, t) => { m.uHead = h2(t) }} /></During>
      <During from={21} to={CUT.table}><LightPart name="thread_3" uGold={1} uFlow={0} uGain={1.6} update={(m, t) => { m.uHead = h3(t) }} /></During>
      <group ref={head}>
        <mesh>
          <sphereGeometry args={[0.24, 24, 16]} />
          <meshBasicMaterial color={[9, 4.8, 1.4]} fog={false} />
        </mesh>
        <pointLight ref={lamp} color="#ffb052" distance={34} decay={2} position={[0, 0.9, 0]} />
      </group>
    </>
  )
}

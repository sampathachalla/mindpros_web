// LCG03 + LCG04 · the rooms around the mechanisms: the glowing case wall of the
// Codex Micro and the circuit world that lies between the two devices.
import { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { clock, setAt } from '../story/clock'
import { Trace } from './light'
import { Actuator } from './machines'
import { Lit, Part } from './parts'

// Everything of one place, drawn only while the camera is in it.
export function Place({ set, children }) {
  const group = useRef(null)
  useFrame(() => { group.current.visible = setAt(clock.T).set === set })
  return <group ref={group}>{children}</group>
}

const SEAMS = [-1, 0, 1, 2, 3, 4, 5, 6]
export function Case() {
  return (
    <>
      {/* the frosted, lit rim of the real pad, far behind the mechanisms */}
      {[1, 2.84].map((y, i) => (
        <mesh key={y} position={[35, y, -9.5 - i * 0.6]} rotation={[0, 0, Math.PI / 2]}>
          <cylinderGeometry args={[0.85, 0.85, 130, 32]} />
          <meshStandardMaterial color="#2b6b52" roughness={0.5} emissive="#1fd18a" emissiveIntensity={0.035} />
        </mesh>
      ))}
      <Part name="board_b" position={[-14, 0, 0]} />
      <Part name="board_a" position={[84, 0, 0]} />
      {SEAMS.map((i) => (
        <group key={i} position={[i * 14 - 7, 0, 0]}>
          <Part name="post" position={[0, 0, -4.6]} scale={[2.2, 5, 2.2]} />
          <Part name="strip" position={[0, 0, 0.8]} scale={[1.6, 1, 1]} />
        </group>
      ))}
    </>
  )
}

// The connection bridge from the Codex Micro side to the DGX Spark side (world x, height, depth).
const SPAN = [-0.16, 0.16].map((z) => Array.from({ length: 33 }, (_, i) => {
  const k = i / 32
  const b = [(1 - k) ** 3, 3 * k * (1 - k) ** 2, 3 * k * k * (1 - k), k ** 3]
  return [-4.6 * b[0] - 3.4 * b[1] + 3.4 * b[2] + 4.6 * b[3], 0.6 * (b[0] + b[3]) + 5.35 * (b[1] + b[2]), z]
}))
const DRIVES = [[-1.2, 1.15], [1.05, 0.78], [2.35, 0.46]]
export function Hall() {
  return (
    <>
      <Part name="floor" />
      {['hall_l', 'hall_r'].map((name) => (
        <group key={name}><Part name={name} skip="lens" /><Lit name={name} strength={6} on={() => 1} /></group>
      ))}
      {/* the junction between the two sides: this drive never stops */}
      <group position={[0, 0.2, -4.4]}>
        <Part name="panel" />
        {DRIVES.map(([x, size], i) => <Actuator key={x} phase={(t) => (1.4 + i * 0.5) * t} position={[x, 1.8, 0.08]} scale={size} />)}
      </group>
      <group position={[0, 0, -5.6]} scale={[1, 1.3, 1]}>
        <Part name="link" />
        {[0, 0.5].map((shift) => <Trace key={shift} lines={SPAN} width={0.12} update={(t) => { const k = (t * 0.3 + shift) % 1; return [k * 1.25, 1.3, k * 1.25 - 0.25] }} />)}
      </group>
    </>
  )
}

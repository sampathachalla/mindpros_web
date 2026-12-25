// LCG03 + LCG04 · the rooms around the mechanisms: the glowing case wall of the
// Codex Micro and the workshop hall that lies between the two devices.
import { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { clock, setAt } from '../story/clock'
import { driven, Gear } from './machines'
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

const main = () => 0.7 * clock.T
const second = () => driven(main(), 'gear_l', 'gear_m')
const third = () => driven(second(), 'gear_m', 'gear_s')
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
        <Gear name="gear_l" turn={main} position={[-1.2, 1.8, 0.25]} />
        <Gear name="gear_m" turn={second} position={[0.88, 1.8, 0.25]} />
        <Gear name="gear_s" turn={third} position={[2.16, 1.8, 0.25]} />
      </group>
    </>
  )
}

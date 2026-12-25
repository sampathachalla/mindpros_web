// LCG03 + LCG04 · the approved desk in the browser: the Codex Micro with its
// six white keys, the cable, and the DGX Spark. Times are story seconds.
import { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { clamp, clock, key, setAt, ss } from '../story/clock'
import { CAP, FROSTED, KEYS } from '../story/keys'
import cable from '../story/cable.json'
import { Line, Trace } from './light'
import { Part, Rig } from './parts'

// Light runs under the caps in turn, then stays.
const glow = (T, i) => {
  if (T < 59) return 0.25 + 1.6 * Math.max(0, Math.sin((T - 1.4) * 2.6 - i * 0.75)) * ss(1.2, 2, T) * (1 - ss(4.6, 5.4, T)) + 1.1 * ss(5.4 + i * 0.12, 5.9 + i * 0.12, T)
  return T < 70 ? 1.35 : 0.8 + 0.5 * Math.sin(T * 2 - i * 0.6)
}
// The six white caps rise just clear of their stems; key 01 goes down when the camera dives in.
const lift = (T, i) => {
  if (T < 59) return 0.05 * key(T, [4.6 + i * 0.16, 0], [5.5 + i * 0.16, 1], [8.8, 1], [9.4, 0]) - (i === 0 ? 0.02 * ss(9.4, 9.7, T) : 0)
  return i === 0 && T < 70 ? -0.02 * ss(60.4, 60.75, T) : 0
}

function Under({ i, wide }) {
  const material = useRef(null)
  useFrame(() => { material.current.emissiveIntensity = 1.7 * glow(clock.T, i) })
  return (
    <mesh position={[0, 0.244, 0]}>
      <boxGeometry args={[wide ? 0.38 : 0.165, 0.008, 0.165]} />
      <meshStandardMaterial ref={material} color="#0b1512" emissive="#6affc4" emissiveIntensity={0} />
    </mesh>
  )
}

const deck = (...ids) => ids.map((i) => [KEYS[i].x, 0.206, KEYS[i].z])
const JOIN = [deck(0, 1, 2, 3), deck(1, 4), deck(3, 5), deck(4, 5)]
// The desk part of the cable only: it leaves over the back edge and arrives at the Spark.
const above = cable.map(([, y]) => y > -0.2)
const OUT = cable.slice(0, above.indexOf(false)).map(([x, y, z]) => [x, y + 0.03, z])
const BACK = cable.slice(above.lastIndexOf(false) + 1).map(([x, y, z]) => [x, y + 0.03, z])
const BEHIND = [[[6.02, 0.25, -3.2], [7.26, 0.25, -3.2]]]
const runs = (from, seconds) => (T) => {
  const k = (T - from) / seconds
  return k <= 0 || k > 1.3 ? [0, 0] : [clamp(k), 1.6, Math.max(0, k - 0.3)]
}
const [leaves, arrives] = [runs(136.1, 1.7), runs(138, 1)]
const FIXED = ['desk_top', 'desk_mat', 'desk_stitch', 'cable', 'pad_case', 'pad_deck', 'pad_print', 'pad_hard', 'pad_knob', 'pad_board', 'pad_smd', 'pad_switch', 'pad_stem', 'spark_case', 'spark_dark', 'spark_mesh']

export default function Desk() {
  const group = useRef(null)
  useFrame(() => { group.current.visible = setAt(clock.T).set === 'desk' })
  return (
    <group ref={group}>
      {FIXED.map((name) => <Part key={name} name={name} />)}
      {FROSTED.map(([x, z]) => <Part key={`${x}${z}`} name="key_frost" position={[x, CAP, z]} />)}
      {KEYS.map(({ sign, x, z, wide }, i) => (
        <group key={sign} position={[x, 0, z]}>
          <Under i={i} wide={wide} />
          <Rig pose={(g, T) => { g.position.y = CAP + lift(T, i) }}>
            <Part name={wide ? 'key_wide' : 'key_white'} />
            <Part name={`sign_${sign}`} position={[0, 0.0756, 0]} shadow={false} />
          </Rig>
        </group>
      ))}
      {JOIN.map((line, i) => <Line key={line[0][0] + line[1][2]} line={line} from={5.6 + i * 0.4} to={6.6 + i * 0.4} width={0.022} gain={1.2} />)}
      <Trace lines={[OUT]} width={0.07} glow={0.5} update={leaves} />
      <Trace lines={[BACK]} width={0.07} glow={0.5} update={arrives} />
      {/* what is awake behind the mesh */}
      <Trace lines={BEHIND} width={0.5} update={(T) => [1, 0.9 * ss(138.9, 140.4, T)]} />
    </group>
  )
}

// LCG03 + LCG04 · the approved desk in the browser: the Codex Micro with its
// six white keys, the cable, and the DGX Spark. Times are story seconds.
import { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { clamp, clock, key, setAt, ss, story } from '../story/clock'
import { CAP, FROSTED, HOPS, KEYS } from '../story/keys'
import cable from '../story/cable.json'
import { Line, Trace } from './light'
import { Part, Rig } from './parts'

const { IN } = story.shots
const FIRST = story.shots['01'].to
const hopAt = (T) => HOPS.find(({ from, to }) => T >= from && T < to)

// Light runs under the caps in turn, then stays. Between two capabilities the next key lights up.
const glow = (T, i) => {
  if (T < FIRST) return 0.25 + 1.6 * Math.max(0, Math.sin((T - 1.4) * 2.6 - i * 0.75)) * ss(1.2, 2, T) * (1 - ss(4.6, 5.4, T)) + 1.1 * ss(5.4 + i * 0.12, 5.9 + i * 0.12, T)
  const hop = hopAt(T)
  if (!hop) return 0.8 + 0.5 * Math.sin(T * 2 - i * 0.6)
  const t = T - hop.from
  return 0.7 + (i === hop.out ? 1.3 * (1 - ss(1.8, 2.8, t)) : 0) + (i === hop.into ? 1.5 * ss(2.5, 2.9, t) : 0)
}
// The six white caps rise just clear of their stems. A key goes down when the camera dives in, and comes up behind it.
const lift = (T, i) => {
  if (T < FIRST) return 0.05 * key(T, [4.6 + i * 0.16, 0], [5.5 + i * 0.16, 1], [8.8, 1], [9.4, 0]) - (i === 0 ? 0.02 * ss(9.4, 9.7, T) : 0)
  const hop = hopAt(T)
  if (!hop) return 0
  const t = T - hop.from
  if (i === hop.out) return key(t, [0.15, -0.02], [0.8, 0])
  return i === hop.into ? key(t, [2.4, 0], [3.0, 0.05], [3.9, 0.05], [4.65, -0.02]) : 0
}
// The light that jumps from the key just seen to the next one.
const LEAP = HOPS.map(({ out, into }) => [Array.from({ length: 21 }, (_, k) => {
  const f = k / 20
  return [KEYS[out].x + (KEYS[into].x - KEYS[out].x) * f, CAP + 0.1 + 0.16 * Math.sin(f * Math.PI), KEYS[out].z + (KEYS[into].z - KEYS[out].z) * f]
})])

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
const [leaves, arrives] = [runs(IN.from + 0.1, 1.7), runs(IN.from + 2, 1)]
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
      {HOPS.map(({ from, out }, i) => <Trace key={out} lines={LEAP[i]} width={0.03} glow={0.4} update={runs(from + 1.8, 0.8)} />)}
      <Trace lines={[OUT]} width={0.07} glow={0.5} update={leaves} />
      <Trace lines={[BACK]} width={0.07} glow={0.5} update={arrives} />
      {/* what is awake behind the mesh */}
      <Trace lines={BEHIND} width={0.5} update={(T) => [1, 0.9 * ss(IN.from + 2.9, IN.from + 4.4, T)]} />
    </group>
  )
}

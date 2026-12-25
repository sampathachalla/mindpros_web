// LCG03 + LCG04 Â· machines made of several parts: electromagnetic actuators, the
// robot arm, LED meters, light gates, and the big keycap of the Codex interior.
import { key } from '../story/clock'
import { Trace } from './light'
import { Lamp, Lit, Part, Rig } from './parts'

export const PI = Math.PI
const arc = (r, a, b, z = 0, k = 24) => Array.from({ length: k + 1 }, (_, i) => {
  const v = a + ((b - a) * i) / k
  return [Math.cos(v) * r, Math.sin(v) * r, z]
})

// An electromagnetic actuator, radius 1, that faces the visitor. The field runs round the
// coils and the core answers with short strokes. phase(t) is the angle of the field, on(t) its strength.
const FIELD = [0, 1, 2].map((i) => arc(0.68, (i * PI * 2) / 3, (i * PI * 2) / 3 + 0.8, 0.23, 8))
const AIR_GAP = [arc(0.43, 0, PI * 2, 0.21, 40)]
export function Actuator({ phase, on = () => 1, ...props }) {
  return (
    <group {...props}>
      <Part name="actuator" />
      <Rig pose={(g, t) => { g.position.z = 0.09 * on(t) * (0.5 + 0.5 * Math.sin(phase(t) * 3)) }}><Part name="armature" skip="ice" /><Lit name="armature" surface="ice" on={on} /></Rig>
      <Rig pose={(g, t) => { g.rotation.z = -phase(t) }}><Trace lines={FIELD} width={0.09} update={(t) => [1, 0.8 * on(t)]} /></Rig>
      <Trace lines={AIR_GAP} width={0.04} update={(t) => [1, 0.7 * on(t)]} />
    </group>
  )
}

// The assembly platform. Its top is TOP high.
export const Platform = (props) => <Part name="platform" {...props} />
export const TOP = 0.92

// A robot arm on a slim portal. The two links find their own angles, so that the gripper is
// always exactly at hook(t) = [x, height, opening of the fingers or null for a magnet, extra depth].
const BEAM = 3.7
const LINK = 1.65
const BACK = -1 // the portal stands behind the work
export function Arm({ hook, wide = 1, foot = 0, children, ...props }) {
  const joint = (g, t, upper) => {
    const [x, , , depth = 0] = hook(t)
    const [dx, dz] = [x - foot, 0.26 + depth - BACK]
    const bend = Math.acos(Math.min(1, Math.hypot(dx, dz) / (2 * LINK)))
    const way = Math.atan2(-dz, dx)
    g.rotation.y = upper ? way + bend : way - bend
    if (!upper) g.position.set(foot + LINK * Math.cos(way + bend), BEAM, BACK - LINK * Math.sin(way + bend))
  }
  return (
    <group {...props}>
      <Part name="beam" position={[0, BEAM, BACK]} scale={[wide, 1, 1]} />
      <Part name="scara_base" position={[foot, BEAM, BACK]} />
      <group position={[foot, BEAM, BACK]}><Rig pose={(g, t) => joint(g, t, true)}><Part name="arm1" /></Rig></group>
      <Rig pose={(g, t) => joint(g, t, false)}><Part name="arm2" /></Rig>
      <Rig pose={(g, t) => { const [x, y, , depth = 0] = hook(t); g.position.set(x, y, 0.26 + depth) }}>
        <Part name="rod" position={[0, 0.25, 0]} />
        <Part name="grip" />
        {[-1, 1].map((side) => (
          <Rig
            key={side}
            pose={(g, t) => {
              const open = hook(t)[2]
              g.visible = open != null
              g.position.x = side * ((open ?? 0) / 2 + 0.06)
            }}
          >
            <Part name="finger" rotation={[0, side > 0 ? 0 : PI, 0]} scale={[1, 1.5, 1]} />
          </Rig>
        ))}
        {children}
      </Rig>
    </group>
  )
}

// A beam of light straight down (or along the given line), e.g. a laser or a reading head.
export function Beam({ line, on, tint = 'cool', width = 0.03, glow = 0 }) {
  return <Trace lines={line} width={width} tint={tint} glow={glow} update={(t) => [0.999, on(t)]} />
}

// An LED indicator. value(t) is 0 to 1 along the scale.
const SCALE = [arc(0.275, (PI * 7) / 6, -PI / 6, 0.1, 40)]
export function Meter({ value, tint = 'cool', ...props }) {
  return (
    <group {...props}>
      <Part name="meter" />
      <Trace lines={SCALE} width={0.09} update={() => [1, 0.07]} />
      <Trace lines={SCALE} width={0.09} tint={tint} update={(t) => [Math.max(0, value(t)), 1.1]} />
    </group>
  )
}

// A touch switch: the pad sinks and its ring lights up. on(t) is 0 to 1.
export function Switch({ on, color = 'cool', ...props }) {
  return (
    <group {...props}>
      <Part name="switch" />
      <Rig pose={(g, t) => { g.position.y = 0.1 - 0.03 * on(t) }}><Part name="switch_pad" /></Rig>
      <Lit name="switch_ring" color={color} position={[0, 0.115, 0]} on={(t) => 0.12 + on(t)} />
    </group>
  )
}

// An arch that things pass under, with a lit bar on its inside. on(t) is 0 to 1.
export function Arch({ on, color = 'cool', ...props }) {
  return (
    <group {...props}>
      <Part name="arch" />
      <Lit name="archbar" on={on} color={color} strength={4} position={[0, 0.915, 0]} />
    </group>
  )
}

// The verification gate: a curtain of light across z that goes out when the check has passed. open(t) is 0 to 1.
const CURTAIN = Array.from({ length: 8 }, (_, i) => [[0, 0.14 + i * 0.105, -0.735], [0, 0.14 + i * 0.105, 0.735]])
export function Gate({ open, ...props }) {
  return (
    <group {...props}>
      <Part name="gate" skip="lens" />
      <Lit name="gate" on={(t) => 0.15 + 0.85 * open(t)} />
      <Trace lines={CURTAIN} width={0.05} tint="amber" update={(t) => [1, 0.75 * (1 - open(t))]} />
    </group>
  )
}

// A magnetic transport track along x. Its deck is at height 0; the load floats above it.
const RAILS = [-0.26, 0.26].map((z) => [[-2.5, 0.01, z], [2.5, 0.01, z]])
export function Track(props) {
  return (
    <group {...props}>
      <Part name="maglev" />
      {[0, 0.5].map((shift) => (
        <Trace key={shift} lines={RAILS} width={0.1} update={(t) => { const k = (((t * 0.4 + shift) % 1) + 1) % 1; return [k * 1.2, 0.8, k * 1.2 - 0.2] }} />
      ))}
    </group>
  )
}

// A specialized module. kind: process, comms, test, plan or blank.
export const Module = ({ kind, ...props }) => <Part name={`module_${kind}`} {...props} />

// A socket with its lamp behind it.
export function Socket({ on, color, lamp = [0, 0, -0.72], ...props }) {
  return (
    <group {...props}>
      <Part name="socket" />
      {on && <Lamp on={on} color={color} position={lamp} />}
    </group>
  )
}

// The keycap of the real pad, 147 times its size. height(t) is its underside.
const BIG = 14.7
export function KeyCap({ sign, wide = false, height, tilt, x = 0, z = 0 }) {
  return (
    <Rig pose={(g, t) => { g.position.set(x, height(t), z); g.rotation.z = tilt?.(t) ?? 0 }}>
      <group scale={BIG}>
        <Part name={wide ? 'key_wide' : 'key_white'} />
        <Part name={`sign_${sign}`} position={[0, 0.0756, 0]} shadow={false} />
      </group>
    </Rig>
  )
}

// A press on a key: down at `at`, held, up again.
export const press = (t, at, depth, down = 0.3, hold = 0.2, up = 0.4) => key(t, [at, 0], [at + down, depth], [at + down + hold, depth], [at + down + hold + up, 0])

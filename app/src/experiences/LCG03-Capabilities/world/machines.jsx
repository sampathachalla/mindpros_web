// LCG03 + LCG04 · machines made of several parts: gears that really mesh, the
// overhead hoist, dials, gates, and the big keycap of the Codex interior.
import { hit, key } from '../story/clock'
import { Lamp, Lit, Part, Rig } from './parts'

export const PI = Math.PI
const TEETH = { gear_l: 32, gear_m: 20, gear_s: 12 }
export const RADIUS = { gear_l: 1.28, gear_m: 0.8, gear_s: 0.48 }

// Angle of a gear driven by another one that sits in direction `way` from it (radians).
export const driven = (angle, by, gear, way = 0) => way + PI + ((way - angle) * TEETH[by]) / TEETH[gear] + PI / TEETH[gear]

// A gear that faces the visitor on its axle. turn(t) is its angle.
export function Gear({ name, turn, axle = true, ...props }) {
  return (
    <group {...props}>
      <group rotation={[PI / 2, 0, 0]}><Rig pose={(g, t) => { g.rotation.y = turn(t) }}><Part name={name} /></Rig></group>
      {axle && <Part name="axle" position={[0, 0, -0.12]} />}
    </group>
  )
}

export const Bench = (props) => <Part name="bench" {...props} />
export const TOP = 0.92 // height of a bench top

// Beam on two posts with a trolley. The load hangs 0.26 in front of the beam.
// hook(t) = [x, height of the gripper, opening of the fingers or null for a magnet].
export const BEAM = 3.13
export function Hoist({ hook, wide = 1, children, ...props }) {
  return (
    <group {...props}>
      <Part name="beam" position={[0, BEAM, 0]} scale={[wide, 1, 1]} />
      <Rig pose={(g, t) => { g.position.x = hook(t)[0] }}><Part name="trolley" position={[0, BEAM, 0]} /></Rig>
      <Rig pose={(g, t) => { const [x, y] = hook(t); g.position.set(x, y, 0.26) }}>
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

// value(t) is 0 to 1 around the dial.
export function Dial({ value, ...props }) {
  return (
    <group {...props}>
      <Part name="dial" />
      <Rig pose={(g, t) => { g.rotation.z = (120 - 240 * value(t)) * (PI / 180) }}><Part name="needle" /></Rig>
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

// The barrier turns about its post; open(t) is 0 to 1.
export function Barrier({ open, ...props }) {
  return (
    <group {...props}>
      <Rig pose={(g, t) => { g.rotation.z = 1.35 * open(t) + hit(t, 0, 0) }}><Part name="barrier" skip="dark" /></Rig>
      <Part name="barrier" skip="steel" />
    </group>
  )
}

// A module of the workshop. kind: process, comms, test, plan or blank.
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

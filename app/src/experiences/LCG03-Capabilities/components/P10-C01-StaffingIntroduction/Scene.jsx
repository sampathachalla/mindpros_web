// P10-C01 · one line of the control board stands still: a drive is missing. The gap is
// measured, the matching actuator goes in, and its field reaches the three bays.
import { clamp, hit, key, ss } from '../../story/clock'
import { Line, Pulse, Trace } from '../../world/light'
import { Actuator, Arm, PI } from '../../world/machines'
import { Lamp, Lit, Part, Rig, Shot } from '../../world/parts'

const [AXIS, DRIVE, GAP, LAST] = [1.75, -2.2, -0.6, 1.4]
const DEPTH = -0.2 // the back of an actuator on the board
const field = (t) => 2.4 * t
const awake = (t) => 0.06 + 0.94 * ss(6.6, 7.2, t) // what stands behind the gap has no field until then

const RING = [Array.from({ length: 49 }, (_, i) => [GAP + Math.cos((i / 48) * PI * 2) * 0.78, AXIS + Math.sin((i / 48) * PI * 2) * 0.78, 0.06])]
const partAt = (t) => [key(t, [4.0, 1.9], [5.0, GAP]), key(t, [4.0, 2.05], [5.0, 2.05], [5.7, AXIS]), key(t, [5.7, 0.56 + DEPTH], [6.2, DEPTH])]
const hook = (t) => {
  if (t < 4) return [key(t, [1.8, -1.5], [2.5, GAP - 0.55], [3.5, GAP + 0.55], [4, 1.9]), 2.72, null]
  const [x, y] = partAt(t)
  return [x, y + 0.8 + 0.04 + key(t, [6.2, 0], [6.8, 0.25]), null]
}
const BAYS = [-2, 0, 2]

export default function Scene() {
  return (
    <Shot id="03" lead={0.5} tail={5}>
      {/* two contact leaves the camera passes between */}
      {[[6.2, 4.9, 0.4], [8.3, 4.2, -0.5]].map(([x, z, turn]) => <Part key={x} name="leafwall" position={[x, 0, z]} rotation={[0, turn, 0]} />)}
      <Part name="panel" position={[0, 0.05, -0.3]} scale={[1, 0.82, 1]} />
      <Actuator phase={field} position={[DRIVE, AXIS, DEPTH]} scale={0.72} />
      <Actuator phase={field} position={[DRIVE, AXIS + 1.12, DEPTH]} scale={0.34} />
      <Part name="drivebay" position={[GAP, AXIS, DEPTH]} />
      <Actuator phase={field} on={awake} position={[LAST, AXIS, DEPTH]} scale={1.08} />
      <Actuator phase={field} on={awake} position={[LAST + 1.32, AXIS + 0.98, DEPTH]} scale={0.34} />
      <Rig pose={(g, t) => { g.position.set(...partAt(t)); g.position.z += hit(t, 6.2, 0.01); g.visible = t > 3.9 }}><Actuator phase={field} on={awake} scale={0.72} /></Rig>
      {/* the supply runs from drive to drive over the board */}
      <Trace lines={[[[DRIVE, 1.0, DEPTH + 0.03], [DRIVE, 0.72, DEPTH + 0.03], [GAP, 0.72, DEPTH + 0.03], [GAP, 1.0, DEPTH + 0.03]]]} width={0.05} tint="copper" update={() => [1, 0.9]} />
      <Line line={[[GAP, 0.72, DEPTH + 0.03], [LAST, 0.72, DEPTH + 0.03]]} from={6.5} to={7} width={0.05} gain={0.9} />
      <Arm hook={hook} wide={1.42} position={[0, 0.35, 0.3]} />
      <Rig pose={(g, t) => { const [x, y] = hook(t); g.position.set(x, y - 0.42, 0.56); g.visible = t < 4 }}>
        <Part name="probe" skip="lens" position={[0, 0, 0]} scale={0.8} /><Lit name="probe" scale={0.8} on={(t) => ss(2.3, 2.5, t) * (1 - ss(3.6, 3.8, t))} />
      </Rig>
      <Trace lines={RING} width={0.05} update={(t) => [clamp((t - 2.5) / 1.1), 1.1 * (1 - ss(5.6, 6, t))]} />
      <Lamp color="amber" position={[GAP, 3.0, -0.3]} on={(t) => (1 - ss(6.6, 6.8, t)) * (0.75 + 0.25 * Math.sin(t * 5))} />
      {BAYS.map((x, i) => (
        <group key={x}>
          <Part name="socket" position={[x, 0.02, 1.7]} />
          <Lamp position={[x, 0, 0.95]} scale={1.4} on={(t) => ss(7.5 + i * 0.35, 7.7 + i * 0.35, t)} />
          <Line line={[[LAST, 0.03, 0.2], [LAST, 0.03, 0.6], [x, 0.03, 0.6], [x, 0.03, 0.9]]} from={7 + i * 0.35} to={7.6 + i * 0.35} />
        </group>
      ))}
      <Pulse line={[[-2.6, 0.03, 0.6], [-6, 0.03, 2.6]]} from={9} to={10} />
    </Shot>
  )
}

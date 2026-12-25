// P10-C01 · one line of the workshop stands still: a drive is missing. The gap is
// measured, the matching gear goes in, and its first turn reaches the three bays.
import { clamp, hit, key, spin, ss } from '../../story/clock'
import { Line, Pulse, Trace } from '../../world/light'
import { driven, Gear, Hoist, PI } from '../../world/machines'
import { Lamp, Lit, Part, Rig, Shot } from '../../world/parts'

const [AXIS, DRIVE, GAP, LAST] = [1.75, -2.2, -0.6, 1.48]
// The drive runs, slows down for the repair, and starts again with the new gear.
const STOP = 5
const drive = (t) => (t < STOP ? -0.9 * (t - 0.5 * ss(STOP - 1, STOP, t)) : -0.9 * (STOP - 0.5) - 0.9 * spin(t, 6.7, 1.2))
const link = (t) => driven(drive(t), 'gear_m', 'gear_m')
const last = (t) => driven(link(Math.max(t, 6.7)), 'gear_m', 'gear_l')
const small = (t) => driven(last(t), 'gear_l', 'gear_s', PI / 3)
const idle = (t) => driven(drive(t), 'gear_m', 'gear_s', PI / 2)

const RING = [Array.from({ length: 49 }, (_, i) => [GAP + Math.cos((i / 48) * PI * 2) * 0.86, AXIS + Math.sin((i / 48) * PI * 2) * 0.86, 0.02])]
const gearAt = (t) => [key(t, [4.0, 1.9], [5.0, GAP]), key(t, [4.0, 2.05], [5.0, 2.05], [5.7, AXIS]), key(t, [5.7, 0.56], [6.2, 0])]
const hook = (t) => {
  if (t < 4) return [key(t, [1.8, -1.5], [2.5, GAP - 0.55], [3.5, GAP + 0.55], [4, 1.9]), 2.72, null]
  const [x, y] = gearAt(t)
  return [x, y + 0.8 + 0.04 + key(t, [6.2, 0], [6.8, 0.25]), null]
}
const BAYS = [-2, 0, 2]

export default function Scene() {
  return (
    <Shot id="03" lead={0.5} tail={5}>
      {/* two contact leaves the camera passes between */}
      {[[6.2, 4.9, 0.4], [8.3, 4.2, -0.5]].map(([x, z, turn]) => <Part key={x} name="leafwall" position={[x, 0, z]} rotation={[0, turn, 0]} />)}
      <Part name="panel" position={[0, 0.05, -0.3]} scale={[1, 0.82, 1]} />
      <Gear name="gear_m" turn={drive} position={[DRIVE, AXIS, 0]} />
      <Gear name="gear_s" turn={idle} position={[DRIVE, AXIS + 1.28, 0]} />
      <Part name="axle" position={[GAP, AXIS, -0.12]} />
      <Gear name="gear_l" turn={last} position={[LAST, AXIS, 0]} />
      <Gear name="gear_s" turn={small} position={[LAST + 0.88, AXIS + 1.524, 0]} />
      <Rig pose={(g, t) => { g.position.set(...gearAt(t)); g.position.z += hit(t, 6.2, 0.01); g.visible = t > 3.9 }}><Gear name="gear_m" axle={false} turn={link} /></Rig>
      <Hoist hook={hook} wide={1.42} position={[0, 0.35, 0.3]} />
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

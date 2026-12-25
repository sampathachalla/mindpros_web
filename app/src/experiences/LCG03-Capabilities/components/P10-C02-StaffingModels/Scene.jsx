// P10-C02 · one specialist, a pod, and a whole floor. The machines around them never stop.
import { hit, key, spin, ss } from '../../story/clock'
import { Line, Pulse } from '../../world/light'
import { Arch, Bench, driven, Gear, Hoist, Module, PI, Socket, TOP } from '../../world/machines'
import { Lamp, Lit, Part, Rig, Shot } from '../../world/parts'

// 04A · three candidates hang ready, the middle one has the right key.
const busy = (t) => 0.8 * t
const second = (t) => driven(busy(t), 'gear_m', 'gear_s')
const HANG = 2.05
const SEAT = TOP + 0.05
const oneY = (t) => key(t, [4.4, HANG], [6.2, SEAT + 0.03], [6.5, SEAT])
const CANDIDATES = [['process', 'a', -1.35], ['plan', 'b', 0], ['test', 'c', 1.35]]

function Specialist() {
  return (
    <Shot id="04A">
      <Bench />
      <Part name="panel" position={[0, 0.3, -1.3]} scale={[1, 0.95, 1]} />
      {[-2.15, 2.15].map((x) => (
        <group key={x} position={[x, 2.15, -0.95]}>
          <Gear name="gear_m" turn={busy} /><Gear name="gear_s" turn={second} position={[x < 0 ? 1.28 : 1.28, 0, 0]} />
        </group>
      ))}
      <Socket position={[0, TOP, 0]} on={(t) => ss(6.7, 6.9, t)} />
      <Lamp color="amber" position={[0.72, TOP, -0.5]} on={(t) => 1 - ss(6.5, 6.7, t)} />
      <Lit name="probe" scale={0.7} position={[0, 0, 0.1]} on={() => 0} />
      {CANDIDATES.map(([kind, k, x], i) => (
        <group key={kind} position={[x, 0, 0]}>
          <Rig pose={(g, t) => {
            const chosen = i === 1
            g.position.y = chosen ? oneY(t) + hit(t, 6.5, 0.012) : HANG + key(t, [4.2, 0], [5.2, 0.5])
            g.position.x = chosen ? 0 : Math.sign(x) * key(t, [4.2, 0], [5.4, 1.6])
            // Each one shows its key: it tips forward for the comparison and back.
            const look = ss(1.4 + i * 0.6, 1.9 + i * 0.6, t) * (1 - ss(2.3 + i * 0.6, 2.8 + i * 0.6, t))
            g.rotation.x = -0.75 * look
            g.rotation.y = chosen ? 0.4 * (1 - ss(4.4, 5.4, t)) : 0.4
          }}
          >
            <Module kind={kind} /><Part name={`key_${k}`} position={[0, -0.02, 0]} />
          </Rig>
        </group>
      ))}
      <Hoist position={[0, 0.7, -0.26]} hook={(t) => [0, oneY(t) + 0.8 - 0.7 + key(t, [6.8, 0], [7.8, 0.9]), key(t, [6.6, 0.76], [6.9, 1.0])]} />
      <Rig pose={(g, t) => { g.position.y = TOP + 0.16 + 0.22 * key(t, [6.6, 0], [6.8, 1], [7.2, 0]); g.visible = t > 6.6 }}><Part name="collar" /></Rig>
      <Pulse line={[[-1.4, TOP + 0.03, 0.62], [-0.2, TOP + 0.03, 0.62], [0, TOP + 0.03, 0.5]]} from={7.0} to={7.6} />
      <Pulse line={[[0, TOP + 0.03, 0.5], [0.2, TOP + 0.03, 0.62], [1.4, TOP + 0.03, 0.62]]} from={7.6} to={8.2} />
      <Line line={[[-1.4, TOP + 0.03, 0.62], [1.4, TOP + 0.03, 0.62]]} from={7} to={8.2} />
    </Shot>
  )
}

// 04B · four skills meet on one sled, take in a rough part and give back a finished one.
const POD = [['process', -0.52, -0.5, -2.8, 0], ['comms', 0.52, -0.5, 0, -2.4], ['test', 0.52, 0.5, 2.8, 0], ['plan', -0.52, 0.5, 0, 2.4]]
const sled = (t) => key(t, [6.6, 0], [8.6, 3.6])
const DONE = 5.0

function Pod() {
  const part = (t) => key(t, [2.4, -4.2], [3.6, 0], [5.2, 0], [6.4, 3.4])
  return (
    <Shot id="04B">
      <Rig pose={(g, t) => { g.position.x = sled(t) }}>
        <Part name="sled" />
        {POD.map(([kind, x, z, dx, dz], i) => (
          <Rig
            key={kind}
            pose={(g, t) => {
              const away = 1 - key(t, [0.3 + i * 0.35, 0], [1.4 + i * 0.35, 1])
              g.position.set(x + dx * away + Math.sign(dx) * hit(t, 1.4 + i * 0.35, 0.01), 0.28 + 0.25 * ss(0, 0.2, away), z + dz * away)
            }}
          >
            <Module kind={kind} />
          </Rig>
        ))}
        {POD.map(([kind, x, z]) => (
          <Rig key={kind} pose={(g, t) => { g.position.set(x, 0.5 + key(t, [2.4, 1.1], [2.9, 0]) + hit(t, 2.9, 0.01), z); g.visible = t > 2.3 }}><Part name="collar" scale={0.98} /></Rig>
        ))}
        {POD.map(([kind, x, z], i) => <Lamp key={kind} position={[x, 0.28, z > 0 ? 0.98 : -0.98]} scale={0.8} on={(t) => ss(3.7 + i * 0.3, 3.85 + i * 0.3, t)} />)}
        <Line line={[[-0.52, 0.31, -0.5], [0.52, 0.31, -0.5], [0.52, 0.31, 0.5], [-0.52, 0.31, 0.5], [-0.52, 0.31, -0.5]]} from={2.9} to={3.6} />
      </Rig>
      <Rig pose={(g, t) => { g.position.set(part(t), 0, 1.95) }}>
        <Part name="cart" />
        <group position={[0, 0.24, 0]}>
          <Part name="part" skip="brass" />
          <Rig pose={(g, t) => { g.position.y = key(t, [4.2, 0.9], [4.8, 0]) + hit(t, 4.8, 0.012); g.visible = t > 4.2 }}><Part name="part" skip="grey" /></Rig>
        </group>
      </Rig>
      <group position={[0, 0, 1.95]}><Arch on={(t) => ss(3.6, 3.8, t) * (1 - ss(DONE, DONE + 0.2, t))} /></group>
      <Lamp position={[0.62, 1.15, 2.0]} on={(t) => ss(DONE, DONE + 0.15, t)} />
    </Shot>
  )
}

// 04C · demand grows: everyone passes the same gate, and the stations light one after another.
const KINDS = ['process', 'comms', 'test', 'plan']
const PLACES = Array.from({ length: 8 }, (_, i) => [-2.7 + (i % 4) * 1.8, i < 4 ? -0.6 : 1.5])
const GATE = -2.6
const start = (i) => 0.4 + i * 0.62
const walk = (t, i) => {
  const [x, z] = PLACES[i]
  const s = t - start(i)
  const along = key(s, [0, -5.6], [1.1, 0], [1.35, 0], [2.1, x])
  return [along, -2.9 + (z + 2.9) * key(s, [2.0, 0], [2.9, 1])]
}
const home = (i) => start(i) + 2.9

function Floor() {
  return (
    <Shot id="04C">
      {[-3.4, 0, 3.4].map((x) => <Part key={x} name="shelf" position={[x, 0, -5]} />)}
      {Array.from({ length: 15 }, (_, i) => <Module key={i} kind={KINDS[(i * 3) % 4]} position={[-4.5 + (i % 5) * 0.95 + (i % 5 > 2 ? 2.6 : 0), [0.23, 1.13, 2.03][Math.floor(i / 5)], -5]} />)}
      <Arch position={[0, 0, -2.9]} rotation={[0, PI / 2, 0]} scale={[1, 1.15, 1]} on={(t) => 0.35 + 0.65 * KINDS.concat(KINDS).reduce((sum, _, i) => sum + ss(start(i) + 1, start(i) + 1.1, t) * (1 - ss(start(i) + 1.35, start(i) + 1.5, t)), 0)} />
      {PLACES.map(([x, z], i) => (
        <group key={start(i)}>
          <Part name="socket" position={[x, 0.02, z]} />
          <Lamp position={[x + 0.7, 0, z]} scale={1.5} on={(t) => ss(home(i), home(i) + 0.15, t)} />
          <Line line={[[x, 0.03, GATE + 0.2], [x, 0.03, z - 0.55]]} from={home(i)} to={home(i) + 0.5} width={0.06} />
          <Rig pose={(g, t) => { const [a, b] = walk(t, i); g.position.set(a, 0, b); g.visible = a > -5.55 }}>
            <Rig pose={(g, t) => { g.position.y = 0.24 - 0.17 * key(t, [home(i) - 0.15, 0], [home(i) + 0.05, 1]) + hit(t, home(i), 0.01) }}><Module kind={KINDS[i % 4]} /></Rig>
            <Rig pose={(g, t) => { g.visible = t < home(i) - 0.1 }}><Part name="cart" /></Rig>
          </Rig>
        </group>
      ))}
      <group position={[4.9, 1.3, -2.4]}><Gear name="gear_m" turn={(t) => 0.9 * spin(t, -5)} axle={false} /></group>
    </Shot>
  )
}

export default function Scene() {
  return <><Specialist /><Pod /><Floor /></>
}

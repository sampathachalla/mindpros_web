// P11-C01 · the AI side: pieces of a data wafer leave the ingestion terminal and become one
// complete record, which opens the gate. A record with a missing piece waits aside.
import { h1, hit, key, ss } from '../../../LCG03-Capabilities/story/clock'
import { Line, Pulse } from '../../../LCG03-Capabilities/world/light'
import { Gate, Platform, TOP, Track } from '../../../LCG03-Capabilities/world/machines'
import { Lamp, Part, Rig, Shot } from '../../../LCG03-Capabilities/world/parts'

const FRAGS = [0, 1, 2, 3, 4]
const falls = (i) => 0.9 + i * 0.5
const [BED, FLOOR] = [[0.45, TOP + 0.05, 0.15], TOP + 0.02]
const leave = (t) => key(t, [5.6, 0], [7.2, 3.4])
const SIZE = 1.2

function Fragment({ i }) {
  const at = falls(i)
  return (
    <Rig pose={(g, t) => {
      const s = t - at
      const drop = Math.min(1, Math.max(0, s / 0.32)) ** 2 // it drops out of the terminal
      const go = key(s, [0.45, 0], [1.5, 1])
      g.visible = s > 0
      g.position.set(-1.75 + 0.2 * (h1(i) - 0.5) + (BED[0] + 1.75) * go + leave(t), 1.5 + (FLOOR - 1.5) * drop + (BED[1] - FLOOR + 0.02) * ss(0.8, 1, go) + 0.12 * Math.sin(go * Math.PI) + hit(s, 0.32, 0.03), 0.05 + 0.4 * (h1(i + 5) - 0.5) * (1 - go) + 0.1 * go)
      g.rotation.y = (h1(i + 9) - 0.5) * 3.4 * (1 - go)
    }}
    >
      <Part name={`frag_${i}`} scale={SIZE} />
    </Rig>
  )
}

export default function Scene() {
  const wait = (t) => key(t, [6.2, -4.4], [7.6, 0])
  return (
    <Shot id="08" lead={0.5} tail={4}>
      {[[-6.6, 4.9, 0.5], [-4.4, 4.2, -0.4]].map(([x, z, turn]) => <Part key={x} name="leafwall" position={[x, 0, z]} rotation={[0, turn, 0]} />)}
      <Platform scale={[1.45, 1, 1]} />
      <Part name="terminal" position={[-1.75, 1.5, 0.05]} scale={0.85} />
      <Part name="bed" position={[BED[0], TOP, BED[2]]} scale={SIZE} />
      {FRAGS.map((i) => <Fragment key={i} i={i} />)}
      <Lamp position={[BED[0], TOP, -0.62]} on={(t) => ss(4.6, 4.8, t)} />
      <Line line={[[-0.4, TOP + 0.03, 0.85], [1.3, TOP + 0.03, 0.85]]} from={4.4} to={4.9} />
      <Gate position={[1.78, TOP, 0.15]} open={(t) => key(t, [4.9, 0], [5.6, 1], [7.4, 1], [8.0, 0])} />
      {/* the record that is not complete */}
      <group position={[-0.2, 0, 1.75]}>
        <Track position={[-0.6, 0.55, 0]} scale={[0.75, 0.58, 0.9]} />
        <Rig pose={(g, t) => { g.position.x = wait(t); g.visible = t > 6.1 }}>
          <Part name="bed" position={[0, 0.62, 0]} />
          {[0, 1, 3, 4].map((i) => <Part key={i} name={`frag_${i}`} position={[0, 0.68, 0]} />)}
        </Rig>
        <Lamp color="amber" position={[0.95, 0.6, 0.35]} scale={1.5} on={(t) => ss(7.5, 7.7, t) * (0.8 + 0.2 * Math.sin(t * 5))} />
      </group>
      {/* the way to the archive, the service line and the scanner */}
      {[2.9, 4.3, 5.7].map((x, i) => (
        <group key={x}>
          <Part name="socket" position={[x, 0.02, -0.4 - i * 0.2]} />
          <Lamp position={[x, 0, -1.1 - i * 0.2]} scale={1.8} on={(t) => ss(7.4 + i * 0.35, 7.6 + i * 0.35, t)} />
          <Line line={[[2.2, 0.03, 0.9], [x, 0.03, 0.9], [x, 0.03, 0.2 - i * 0.2]]} from={7 + i * 0.35} to={7.5 + i * 0.35} width={0.06} />
        </group>
      ))}
      <Pulse line={[[2.2, 0.03, 0.9], [10, 0.03, 1.2]]} from={8.6} to={9.8} />
    </Shot>
  )
}

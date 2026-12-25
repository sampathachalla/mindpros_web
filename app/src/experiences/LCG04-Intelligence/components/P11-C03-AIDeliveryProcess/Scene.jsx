// P11-C03 · frame the task, test it, connect it, and keep measuring.
import { clamp, hit, key, ss } from '../../../LCG03-Capabilities/story/clock'
import { Line, pointOn, Pulse, Trace, lengthOf } from '../../../LCG03-Capabilities/world/light'
import { Arch, Bench, Dial, Hoist, Module, PI, TOP } from '../../../LCG03-Capabilities/world/machines'
import { Lamp, Lit, Part, Rig, Shot } from '../../../LCG03-Capabilities/world/parts'

const Y = TOP + 0.03

// 10A · many routes; the task plate goes in, sources are chosen, the target is set, and the
// restricted tracks close. One test lane stays, and the way to a person stays open.
const LANES = [-0.62, -0.21, 0.21, 0.62]
const CLOSED = [5.4, null, 5.9, null] // the second lane is the test lane, the last one leads to review
const lane = (z) => [[-0.75, Y, 0], [-0.35, Y, 0], [0.05, Y, z], [1.85, Y, z]]

function Define() {
  return (
    <Shot id="10A">
      <Bench scale={[1.45, 1, 1]} />
      <group position={[-1.25, TOP + 0.13, 0]}><Rig pose={(g, t) => { g.rotation.y = 2.4 * key(t, [2.6, 0], [3.0, 0.33], [3.3, 0.33], [3.7, 0.66], [4.0, 0.66], [4.4, 1]) }}><Part name="drum" /></Rig></group>
      <Rig pose={(g, t) => { g.position.set(-1.25, TOP + 0.74 + key(t, [0.8, 1.4], [1.8, 0]) + hit(t, 1.8, 0.012), 0) }}><Part name="card" scale={1.05} /></Rig>
      {[2.6, 3.3, 4.0].map((at, i) => (
        <Rig key={at} pose={(g, t) => { g.position.set(-1.95 - 1.2 * (1 - key(t, [at - 0.7, 0], [at, 1])), TOP + 0.22 + i * 0.16, 0.0); g.visible = t > at - 0.75 }}><Part name="query" scale={0.6} /></Rig>
      ))}
      {LANES.map((z, i) => (
        <group key={z}>
          <Trace lines={[lane(z)]} width={0.045} tint={i === 1 ? 'cool' : i === 3 ? 'amber' : 'copper'} update={(t) => [clamp((t - 0.4 - i * 0.1) / 0.8), CLOSED[i] ? 0.8 * (1 - ss(CLOSED[i], CLOSED[i] + 0.3, t)) : 0.6 + 0.5 * ss(6.2, 6.8, t)]} />
          {CLOSED[i] && <group position={[0.7, TOP, z]} rotation={[0, PI / 2, 0]} scale={0.4}><Part name="shutter" skip="steel" /><Rig pose={(g, t) => { g.position.y = 0.95 * (1 - key(t, [CLOSED[i] - 0.35, 0], [CLOSED[i], 1])) + 0.02 + hit(t, CLOSED[i], 0.03) }}><Part name="shutter" skip="dark" /></Rig></group>}
        </group>
      ))}
      <group position={[2.0, TOP, LANES[1]]}><Rig pose={(g, t) => { g.scale.setScalar(1.15); g.rotation.y = PI / 2 + 0.9 * (1 - key(t, [4.4, 0], [5.2, 1])) }}><Part name="target" /></Rig></group>
      <Part name="contact" position={[2.0, TOP, LANES[3]]} />
      <Lamp color="amber" position={[1.75, TOP, 0.62]} on={(t) => 0.9 * ss(6.2, 6.6, t)} />
      <Dial value={(t) => key(t, [4.4, 0], [5.0, 0.76], [5.3, 0.7])} position={[0.1, TOP + 0.75, -0.75]} scale={0.95} />
      <Pulse line={lane(LANES[1])} from={7.0} to={8.4} />
      <Lamp position={[2.0, TOP, -0.62]} on={(t) => ss(8.3, 8.5, t)} />
    </Shot>
  )
}

// 10B · three samples against their references. One is off, the fixture is set, and the same
// sample runs again.
const TESTS = [-1.15, 0, 1.15]
const visit = (t) => [key(t, [0.9, -2.4], [1.5, TESTS[0]], [1.9, TESTS[0]], [2.3, TESTS[1]], [2.7, TESTS[1]], [3.1, TESTS[2]], [3.5, TESTS[2]], [4.9, TESTS[1]], [5.6, TESTS[1]], [6.4, -2.4]), 1.85 - [1.5, 2.3, 3.1, 5.1].reduce((sum, at) => sum + 0.28 * ss(at - 0.1, at + 0.12, t) * (1 - ss(at + 0.28, at + 0.5, t)), 0)]
const reads = [
  (t) => key(t, [1.6, 0], [2.0, 0.66], [2.2, 0.64]),
  (t) => key(t, [2.4, 0], [2.8, 0.3], [3.0, 0.32], [5.2, 0.32], [5.6, 0.67], [5.8, 0.65]),
  (t) => key(t, [3.2, 0], [3.6, 0.67], [3.8, 0.65]),
]
const DONE = [2.1, 5.7, 3.7]

function Test() {
  return (
    <Shot id="10B">
      <Bench scale={[1.35, 1, 1]} />
      {TESTS.map((x, i) => (
        <group key={x} position={[x, TOP, 0]}>
          <Part name="turntable" position={[0, 0, 0.12]} scale={0.8} />
          <Part name="sample" position={[0, 0.09, 0.12]} scale={1.1} />
          <Dial value={reads[i]} position={[0, 0.7, -0.62]} scale={0.95} />
          {/* the reference mark on every dial */}
          <group position={[0, 0.7, -0.5]}><Trace lines={[[[0.153 * 0.95, 0.29, 0], [0.19 * 0.95, 0.36, 0]].map(([a, b]) => [a, b, 0.02])]} width={0.05} tint="copper" update={() => [1, 1.2]} /></group>
          <Lamp position={[-0.4, 0, 0.62]} on={(t) => ss(DONE[i], DONE[i] + 0.15, t)} />
          {i === 1 && <Lamp color="amber" position={[0.4, 0, 0.62]} on={(t) => ss(2.9, 3.05, t) * (1 - ss(5.6, 5.75, t))} />}
          {i === 1 && <group position={[0.4, 0.02, 0.35]}><Rig pose={(g, t) => { g.rotation.y = -2.2 * key(t, [4.0, 0], [4.7, 1]) }}><Part name="knob" /></Rig></group>}
        </group>
      ))}
      <Hoist position={[0, 0.2, -0.14]} hook={(t) => { const [x, y] = visit(t); return [x, y + 0.1, null] }}>
        <Part name="probe" skip="lens" position={[0, -0.72, 0]} scale={0.9} /><Lit name="probe" position={[0, -0.72, 0]} scale={0.9} on={(t) => ss(1.2, 1.4, t) * (1 - ss(5.7, 6, t))} />
      </Hoist>
      <Line line={[[-1.55, Y, 0.72], [1.55, Y, 0.72]]} from={6.4} to={7.1} tint="cool" gain={1.1} />
    </Shot>
  )
}

// 10C · the tested unit slides into its dock. Approved connectors reach out, one socket stays covered.
const PLUGS = [-0.62, 0, 0.62]
const dock = (t) => key(t, [0.4, 2.3], [1.9, 0.18]) + hit(t, 1.9, 0.012)
const OUT = [[0.9, Y + 0.05, 0.2], [1.5, Y, 0.45], [1.95, Y, 0.45], [2.4, 0.05, 1.0], [7, 0.04, 1.2]]
const ASIDE = [[-0.5, Y + 0.05, 0.2], [-1.1, Y, 0.45], [-1.62, Y, 0.45]]

function Connect() {
  return (
    <Shot id="10C">
      <Bench scale={[1.35, 1, 1]} />
      <Part name="dock" position={[0, TOP, -0.25]} />
      <Rig pose={(g, t) => { g.position.set(0, TOP + 0.17, dock(t)) }}><Module kind="process" scale={[1.5, 1, 1]} /><Part name="collar" position={[0, 0.14, 0]} scale={[1.45, 1, 0.98]} /></Rig>
      {PLUGS.map((x, i) => (
        <group key={x} position={[x * 0.75, TOP + 0.5, 0]}>
          <Rig pose={(g, t) => { g.position.z = -0.78 + 0.32 * key(t, [2.2 + i * 0.4, 0], [2.7 + i * 0.4, 1]); g.rotation.y = PI }}><Part name="plug" scale={0.75} /></Rig>
          <Lamp position={[0, 0.8, -0.72]} on={(t) => ss(2.7 + i * 0.4, 2.85 + i * 0.4, t)} />
        </group>
      ))}
      <Part name="cover" position={[1.02, TOP + 0.55, -0.6]} scale={0.8} />
      <Part name="review" position={[-1.75, TOP, 0.45]} scale={0.62} rotation={[0, PI, 0]} />
      <Pulse line={ASIDE} from={4.4} to={5.2} tint="amber" />
      <Rig pose={(g, t) => { g.position.set(...pointOn(ASIDE, lengthOf(ASIDE) * key(t, [4.4, 0], [5.3, 1]))); g.position.y += 0.1; g.visible = t > 4.4; g.rotation.y = t * 1.2 * (1 - ss(5.2, 5.4, t)) }}><Part name="bead_odd" scale={0.5} /></Rig>
      <Lamp color="amber" position={[-1.75, TOP + 0.02, 0.0]} scale={1.2} on={(t) => ss(5.2, 5.35, t) * (0.85 + 0.15 * Math.sin(t * 5))} />
      <Pulse line={OUT} from={5.7} to={7.6} width={0.1} glow={4} long={0.14} />
      <Line line={OUT.slice(0, 3)} from={5.7} to={6.2} tint="cool" />
      <Lamp position={[1.75, TOP, 0.1]} on={(t) => ss(6.2, 6.35, t)} />
    </Shot>
  )
}

// 10D · results pass the gauges and are recorded. One goes round again after an approval.
const RUN = 1.35 // units per second
const STARTS = [-1.4, 0.1, 1.6, 3.1]
const LOOP = [[0.4, 0, 0], [0.9, 0, -0.35], [0.9, 0, -0.95], [-1.5, 0, -0.95], [-1.9, 0, -0.5], [-1.5, 0, 0]]
const FAULT = 1 // the second one
const along = (t, i) => -3.4 + RUN * (t - STARTS[i])
const place = (t, i) => {
  const at = STARTS[i] + 3.8 / RUN // reaches x = 0.4
  if (i !== FAULT || t < at) return [along(t, i), 0, 0]
  const far = key(t, [at, 0], [at + 0.8, 1.1], [at + 1.4, 1.1], [at + 2.9, lengthOf(LOOP)])
  return far < lengthOf(LOOP) - 0.001 ? pointOn(LOOP, far) : [-1.5 + RUN * (t - at - 2.9), 0, 0]
}

function Measure() {
  const seen = STARTS[FAULT] + 3.8 / RUN
  return (
    <Shot id="10D" tail={6}>
      <Bench scale={[1.75, 1, 1.35]} />
      <Trace lines={[[[-2.4, Y, 0], [2.4, Y, 0]]]} width={0.05} tint="copper" update={() => [1, 0.6]} />
      <Trace lines={[LOOP.map(([x, , z]) => [x, Y, z])]} width={0.04} tint="amber" update={(t) => [clamp((t - seen) / 0.8), 0.8]} />
      {STARTS.map((s, i) => (
        <Rig key={s} pose={(g, t) => { const [x, , z] = place(t, i); g.position.set(x, TOP + 0.03, z); g.visible = x > -2.4 && x < 2.45 }}>
          <Rig pose={(g, t) => { g.visible = i !== FAULT || t > seen + 1.2 }}><Part name="sample" /></Rig>
          <Rig pose={(g, t) => { g.visible = i === FAULT && t <= seen + 1.2 }}><Part name="sample_x" /></Rig>
        </Rig>
      ))}
      <group position={[0, TOP, 0]} rotation={[0, PI / 2, 0]}><Arch scale={0.72} on={(t) => Math.max(...STARTS.map((_, i) => 1 - ss(0.1, 0.45, Math.abs(place(t, i)[0]) + Math.abs(place(t, i)[2]))))} /></group>
      <Dial value={(t) => 0.2 + 0.45 * Math.max(...STARTS.map((_, i) => 1 - ss(0.1, 0.6, Math.abs(place(t, i)[0]) + Math.abs(place(t, i)[2]))))} position={[-1.1, TOP + 1.0, -0.95]} />
      <group position={[1.5, TOP + 0.8, -0.95]}><Rig pose={(g, t) => { g.rotation.z = -1.4 * t }}><Part name="spool" /></Rig></group>
      <Part name="tower" position={[1.5, TOP - 0.1, -1.1]} scale={[0.5, 0.42, 0.5]} />
      <Trace lines={[[[1.9, TOP + 0.62, -0.93], [2.3, TOP + 0.3, -0.7], [2.4, TOP + 0.05, -0.55]]]} width={0.12} update={() => [1, 0.35]} />
      <group position={[0.55, TOP + 0.03, 0.85]}><Rig pose={(g, t) => { g.rotation.z = 0.6 - 1.2 * key(t, [seen + 0.9, 0], [seen + 1.2, 1]) }}><Part name="lever" scale={0.8} /></Rig></group>
      <Lamp color="amber" position={[0.95, TOP, 0.85]} on={(t) => ss(seen, seen + 0.15, t) * (1 - ss(seen + 1.2, seen + 1.35, t))} />
      <Lamp position={[1.3, TOP, 0.85]} on={(t) => ss(seen + 1.25, seen + 1.4, t)} />
      <Pulse line={[[2.4, Y, 0], [3, 0.05, 0.6], [4, 0.05, 2.2], [4, 0.05, 14]]} from={7.2} to={10.5} width={0.16} glow={6} />
    </Shot>
  )
}

export default function Scene() {
  return <><Define /><Test /><Connect /><Measure /></>
}

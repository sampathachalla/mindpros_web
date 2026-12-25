// P03-C02 · six mechanisms, one under each white key. In each of them something
// does not work yet, and is then put right.
import { clamp, hit, key, spin, ss } from '../../story/clock'
import { Line, Pulse, Trace } from '../../world/light'
import { Beam, KeyCap, PI, press } from '../../world/machines'
import { Lamp, Lit, Part, Rig, Shot, Spring } from '../../world/parts'

// The lit track that leads from one key to the next.
const NEXT = [[3.5, 0.05, 0], [5.4, 0.05, 0], [6.2, 0.05, 0.8], [7.8, 0.05, 0.8], [8.6, 0.05, 0], [10.5, 0.05, 0]]
const Onward = ({ from }) => (
  <>
    <Line line={NEXT} from={from} to={from + 1.2} width={0.05} />
    <Pulse line={NEXT} from={from} to={from + 1.2} />
  </>
)

// 02A · three leaves, only one fits the contact. Each press is real: the stem pushes a
// rod, the rod lowers the leaf, and the wrong notch stops on the ridge of the seat.
const LEAVES = [['a', -1.5, 0.44], ['b', 0, 0.58], ['c', 1.5, 0.45]] // place on the slide, way down until it stops
const slide = (t) => key(t, [2.0, 0.75], [2.8, -1.5], [3.9, -1.5], [4.7, 1.5], [5.8, 1.5], [6.5, 0])
const stroke = (t) => press(t, 1.1, 0.72, 0.4, 0.15, 0.4) + press(t, 2.95, 0.59, 0.32, 0.22, 0.35) + press(t, 4.85, 0.58, 0.32, 0.22, 0.35) + key(t, [6.6, 0], [7.05, 0.72])
const leafDown = (t, i) => {
  const [, x, limit] = LEAVES[i]
  return Math.abs(slide(t) + x) < 0.12 ? clamp(stroke(t) - 0.14, 0, limit) : 0
}
const CONTACT = [[-3.3, 0.05, 0], [-1.12, 0.07, 0], [-1.12, 0.66, 0], [-0.4, 0.71, 0], [0.4, 0.71, 0], [1.12, 0.66, 0], [1.12, 0.07, 0], [3.3, 0.05, 0]]

function MissingContact() {
  return (
    <Shot id="02A">
      <Part name="board_a" />
      <Part name="carrier" />
      <Part name="lead" />
      <Part name="lead" rotation={[0, PI, 0]} />
      {[-2.3, 2.3].map((x) => <Part key={x} name="tower" position={[x, 0, -0.42]} />)}
      <Rig pose={(g, t) => { g.position.x = slide(t) }}>
        <Part name="feeder" position={[0, 1.4, 0]} />
        {LEAVES.map(([kind, x], i) => (
          <group key={kind} position={[x, 0, 0]}>
            <Rig pose={(g, t) => { g.position.y = 0.8 - leafDown(t, i) + (kind === 'b' ? hit(t, 7.03, 0.008) : 0) }}><Part name={`leaf_${kind}`} /></Rig>
            <Spring name="spring_s" ends={(t) => [1.65, 2.4 - leafDown(t, i)]} />
          </group>
        ))}
      </Rig>
      <Rig pose={(g, t) => { g.position.y = 3.02 - Math.min(stroke(t), t > 6.5 ? 0.72 : 1) }}><Part name="stem" /></Rig>
      <KeyCap sign="team" height={(t) => 3.86 - stroke(t)} />
      <Pulse line={CONTACT} from={7.1} to={8.4} />
      <Line line={CONTACT} from={7.1} to={8.4} />
      <Lamp position={[3.5, 0, -0.35]} on={(t) => ss(8.2, 8.4, t)} />
      <Lamp color="amber" position={[-3.5, 0, -0.35]} on={(t) => ss(1.5, 1.7, t) * (1 - ss(7.1, 7.3, t))} />
      <Onward from={8.7} />
    </Shot>
  )
}

// 02B · an etched blueprint becomes a key, set by two robot arms. The first press meets a guide that sits a little to the side.
const DRAWING = [
  [[-1.35, 0.11, -0.95], [1.35, 0.11, -0.95], [1.35, 0.11, 0.95], [-1.35, 0.11, 0.95], [-1.35, 0.11, -0.95]],
  [[-0.95, 0.11, -0.95], [-0.95, 0.11, 0.95]], [[0.95, 0.11, -0.95], [0.95, 0.11, 0.95]],
  Array.from({ length: 41 }, (_, i) => [Math.cos((i / 40) * PI * 2) * 0.45, 0.11, Math.sin((i / 40) * PI * 2) * 0.45]),
  [[-1.35, 0.11, 0], [-0.5, 0.11, 0]], [[0.5, 0.11, 0], [1.35, 0.11, 0]],
]
const TIP = [[[0, 0.2, 0], [0, 0, 0]]] // the beam of the etching laser
const pen = (t) => {
  const k = clamp((t - 0.4) / 1.5) * PI * 2
  return [Math.cos(k * 3) * (0.45 + 0.6 * ss(0, PI, k)), Math.sin(k * 3) * (0.45 + 0.4 * ss(0, PI, k))]
}
const stem2 = (t) => 1.42 + key(t, [2.7, 1.9], [3.2, 0]) - press(t, 3.5, 0.07, 0.25, 0.3, 0.25) - press(t, 5.0, 0.47, 0.4, 0.25, 0.4) - press(t, 6.75, 0.4, 0.3, 0.12, 0.3)
const guide = (t) => key(t, [4.15, 0.1], [4.75, 0]) // how far the sleeve sits to the side

function DrawingToKey() {
  const down = (from, high, rest) => (g, t) => { g.position.y = key(t, [from, high], [from + 0.55, rest]) + hit(t, from + 0.55, 0.015) }
  return (
    <Shot id="02B">
      <Part name="board_b" />
      <Part name="plan" />
      <Trace lines={DRAWING} width={0.045} update={(t) => [clamp((t - 0.4) / 1.5), 1 - 0.6 * ss(2, 3, t)]} />
      <Rig pose={(g, t) => { const [x, z] = pen(t); g.position.set(x, 0.12 + key(t, [0, 0.6], [0.4, 0], [1.9, 0], [2.5, 2.6]), z); g.rotation.set(-0.25, 0, -0.35); g.visible = t < 2.6 }}><Part name="stylus" /><Beam line={TIP} width={0.05} glow={2} on={(t) => 1.6 * ss(0.35, 0.45, t) * (1 - ss(1.85, 1.95, t))} /></Rig>
      <Rig pose={down(1.9, 1.1, 0.1)}><Part name="sw_base" /></Rig>
      <Rig pose={(g, t) => { down(2.2, 1.9, 0.18)(g, t); g.position.x = guide(t) }}><Part name="sleeve" /></Rig>
      {[0, PI].map((turn, i) => (
        <group key={turn} rotation={[0, turn, 0]}>
          <Rig pose={(g, t) => { const near = key(t, [3.7, 1.9], [4.1, 0.28], [4.8, 0.28], [5.0, 1.9]); g.position.set(near + (i ? -1 : 1) * guide(t), 0.72, 0); g.visible = t > 3.4 && t < 5.1 }}><Part name="jaw" /></Rig>
        </group>
      ))}
      <Rig pose={(g, t) => { g.position.x = guide(t) }}>
        <Spring wide={1.25} ends={(t) => { const lift = key(t, [2.4, 1.3], [2.95, 0]); return [0.27 + lift, Math.min(stem2(t) - 0.03, 1.4 + lift)] }} />
      </Rig>
      <Rig pose={(g, t) => { g.position.y = stem2(t); g.rotation.z = 0.045 * press(t, 3.6, 1, 0.15, 0.35, 0.2) }}><Part name="stem" /></Rig>
      <Rig pose={down(5.95, 3.0, 0.1)}><Part name="sw_top" /></Rig>
      <KeyCap sign="laptop" height={(t) => stem2(t) + 0.8 + key(t, [6.05, 2.6], [6.6, 0])} />
      <Lamp position={[2.4, 0, 0.2]} color="amber" on={(t) => ss(3.7, 3.8, t) * (1 - ss(5.3, 5.4, t))} />
      <Lamp position={[2.4, 0, -0.3]} on={(t) => ss(5.4, 5.5, t)} />
      <Onward from={7.0} />
    </Shot>
  )
}

// 02C · routine shapes run straight through, the unknown one is led to a person.
const A = (32 * PI) / 180
const down = (far) => [far * Math.cos(A), 0.33, far * Math.sin(A)]
const run = (t, at) => -3.4 + 6.8 * clamp((t - at) / 1.6)
const ROUTINE = [0.5, 1.3, 5.6]
const odd = (t) => {
  const x = key(t, [2.3, -3.4], [3.5, 0.0], [3.9, 0.02])
  return t < 3.9 ? [x, 0.33, 0] : down(key(t, [3.9, 0.02], [5.0, 2.86]))
}

function Unfamiliar() {
  return (
    <Shot id="02C">
      <Part name="board_a" />
      <Part name="junction" />
      <group position={[0, 0, -0.22]}><Rig pose={(g, t) => { g.rotation.y = -0.72 * key(t, [3.2, 0], [3.6, 1], [5.0, 1], [5.4, 0]) + hit(t, 3.6, 0.03) }}><Part name="diverter" /></Rig></group>
      <Part name="review" position={[3.05 * Math.cos(A), 0, 3.05 * Math.sin(A)]} rotation={[0, -A, 0]} />
      {ROUTINE.map((at) => (
        <group key={at}>
          <Rig pose={(g, t) => { const x = run(t, at); g.position.set(x, 0.33, 0); g.rotation.z = -x / 0.17; g.visible = x > -3.39 && x < 3.39 }}><Part name="bead_round" /></Rig>
          <Pulse line={[[-3.4, 0.17, 0], [3.4, 0.17, 0]]} from={at} to={at + 1.6} long={0.16} />
        </group>
      ))}
      <Rig pose={(g, t) => { g.position.set(...odd(t)); g.rotation.set(0.35, t < 3.9 ? 0 : 1.1 * ss(3.9, 5, t), -0.15 * Math.sin(t * 9) * (1 - ss(4.6, 5, t))); g.visible = t > 2.3 }}><Part name="bead_odd" scale={0.82} /></Rig>
      <Lamp color="amber" position={[3.5 * Math.cos(A) + 0.3, 0.3, 3.5 * Math.sin(A) - 0.1]} scale={1.6} on={(t) => ss(4.95, 5.1, t) * (0.8 + 0.2 * Math.sin(t * 5))} />
      {[0.6, -0.6].map((z) => <Lamp key={z} position={[3.3, 0.02, z]} on={(t) => ROUTINE.reduce((sum, at) => sum + ss(at + 1.5, at + 1.6, t) * (1 - ss(at + 2, at + 2.4, t)), 0)} />)}
      <Line line={[down(0.6), down(2.6)].map(([x, , z]) => [x, 0.16, z])} from={3.9} to={4.8} tint="amber" />
      <Onward from={7.0} />
    </Shot>
  )
}

// 02D · one timing controller, three electronic switches. The middle link hangs back, so the
// controller lets the free lanes go first, and all three signals meet in the merge chip.
const way = [ // how far each link has closed, 0 to 1
  (t) => key(t, [1.0, 0], [1.5, 0.22], [3.5, 0.22], [4.3, 1]),
  (t) => key(t, [1.0, 0], [1.3, 0.1], [4.5, 0.1], [5.5, 1]) + 0.02 * Math.sin(t * 60) * ss(1.3, 1.5, t) * (1 - ss(2.2, 2.5, t)),
  (t) => key(t, [1.0, 0], [1.5, 0.22], [3.8, 0.22], [4.6, 1]),
]
const SHUT = [4.3, 5.5, 4.6]
const CLOCK = [Array.from({ length: 61 }, (_, i) => [Math.sin((i / 60) * PI * 2) * 0.33, 0.302, -Math.cos((i / 60) * PI * 2) * 0.33])]
const INTO = [[-0.6, 0.02, 0], [-0.1, 0.02, 0]]
const OUTOF = [[0.95, 0.02, 0], [1.5, 0.02, 0]]

function LateHandoff() {
  const pressed = (t) => 0.5 * key(t, [6.0, 0], [6.35, 1], [6.55, 1], [6.9, 0])
  return (
    <Shot id="02D">
      <Part name="board_b" />
      <Part name="tray" scale={[1, 1.5, 1]} />
      <group position={[0, 0.75, 0]}>
        <group position={[-1.5, 0, 0]}>
          <Part name="timer" />
          {/* the sequence: it runs, halts for the late lane, and then completes */}
          <Trace lines={CLOCK} width={0.13} update={(t) => [key(t, [0.4, 0], [1.5, 0.35], [2.6, 0.35], [4.4, 0.75], [5.5, 1]), 1.2]} />
        </group>
        {way.map((move, i) => (
          <group key={SHUT[i]} position={[0, 0, (i - 1) * 0.8]}>
            <Part name="cell" position={[0.4, 0, 0]} />
            <Rig pose={(g, t) => { g.position.set(0.4, 0.265 + 0.34 * (1 - move(t)) + hit(t, SHUT[i], 0.01), 0) }}><Part name="cell_link" /></Rig>
            <Line line={INTO} from={0.8} to={1.3} width={0.05} />
            <Line line={OUTOF} from={SHUT[i]} to={SHUT[i] + 0.3} width={0.05} tint="cool" gain={1.2} />
            <Pulse line={[[-0.6, 0.03, 0], [1.5, 0.03, 0]]} from={5.5} to={6.0} />
            <Lamp position={[1.15, 0, -0.3]} color={i === 1 ? 'amber' : 'cool'} on={(t) => (i === 1 ? ss(1.4, 1.6, t) * (1 - ss(5.3, 5.5, t)) : ss(4.4, 4.7, t))} />
          </group>
        ))}
        <Part name="merge" position={[2.02, 0, 0]} />
        <Trace lines={[[[1.76, 0.31, -0.34], [2.28, 0.31, -0.34], [2.28, 0.31, 0.34], [1.76, 0.31, 0.34], [1.76, 0.31, -0.34]]]} width={0.05} glow={3} update={(t) => [clamp((t - 5.8) / 0.4), 1.4]} />
      </group>
      <KeyCap sign="links" x={3.0} z={-2.4} height={(t) => 2.35 - pressed(t)} />
      <group position={[3.0, 0, -2.4]}><Rig pose={(g, t) => { g.position.y = 1.51 - pressed(t) }}><Part name="stem" /></Rig><Part name="sw_base" /><Part name="sw_top" /></group>
      <Lamp position={[2.3, 0.75, 1.22]} on={(t) => ss(6.2, 6.3, t)} />
      <Onward from={7.0} />
    </Shot>
  )
}

// 02E · under the wide key: one feed drops, the changeover throws, no rack lamp ever blinks.
const DROP = 3.6
const BUS = { a: [[-3.05, 0.55, 1.55], [2.9, 0.55, 1.55]], b: [[3.05, 0.87, 1.55], [-2.9, 0.87, 1.55]] }

function SecondFeed() {
  const arm = (t) => key(t, [DROP + 0.25, 1.38], [DROP + 0.55, -1.38]) + hit(t, DROP + 0.55, 0.05)
  return (
    <Shot id="02E">
      <Part name="board_a" />
      <Part name="racks" />
      <Lit name="leds" color="mint" strength={4} on={() => 1} />
      {[-1.25, 0, 1.25].map((x, i) => (
        <group key={x} position={[x, 1.86, 0.1]} scale={0.82}>
          <Part name="fan" />
          <Rig pose={(g, t) => { g.rotation.z = -9 * spin(t, 0.5 + i * 0.35, 1.6) }}><Part name="rotor" /></Rig>
        </group>
      ))}
      <Part name="busbar" position={[0, 0.33, 1.55]} />
      <Part name="busbar" position={[0, 0.65, 1.55]} />
      <Part name="feed_a" />
      <Part name="feed_b" />
      <Trace lines={[BUS.a]} width={0.07} tint="copper" update={(t) => [clamp((t - 0.7) / 0.8), 1.1 * (1 - ss(DROP - 0.05, DROP + 0.05, t))]} />
      <Trace lines={[BUS.b]} width={0.07} tint="copper" update={(t) => [clamp((t - DROP - 0.5) / 0.35), 1.1]} />
      <group position={[-2.7, 0, 0.2]}>
        <Part name="relay" />
        <Rig pose={(g, t) => { g.position.y = 0.3; g.rotation.z = arm(t) }}><Part name="relay_arm" position={[0, 0, 0.1]} /></Rig>
        <Lamp position={[-0.5, 0.54, -0.3]} on={(t) => 1 - ss(DROP - 0.05, DROP + 0.05, t)} />
        <Lamp position={[0.5, 0.54, -0.3]} on={(t) => ss(DROP + 0.5, DROP + 0.6, t)} />
      </group>
      <KeyCap wide sign="servers" z={-0.4} height={() => 3.1} />
      <Onward from={6.8} />
    </Shot>
  )
}

// 02F · four checks. The secure chip floats into the verification socket, four optical heads
// read one mark each, in order; only then does it move on into the output port.
const MARKS = [1.05, 0.35, -0.35, -1.05]
const CHECK = [2.9, 3.4, 3.9, 4.4]
const chipX = (t) => key(t, [0.4, -4.4], [2.6, 0], [4.9, 0], [5.3, 0.33])
const reading = (t, i) => ss(CHECK[i] - 0.15, CHECK[i], t) * (1 - ss(CHECK[i] + 0.3, CHECK[i] + 0.42, t))

function FourChecks() {
  return (
    <Shot id="02F">
      <Part name="board_b" />
      <Part name="verifier" />
      <Rig pose={(g, t) => { g.position.set(chipX(t) + hit(t, 2.6, 0.012) + hit(t, 5.3, 0.008), 0.03 + 0.14 * (1 - key(t, [2.3, 0], [2.75, 1])), 0) }}>
        <Part name="securechip" />
        {MARKS.map((x, i) => <Part key={x} name={`mark_${i}`} position={[x, 0.315, 0.02]} rotation={[-PI / 2, 0, 0]} />)}
        {MARKS.map((x, i) => <Trace key={x} lines={[[[x - 0.26, 0.33, -0.25], [x + 0.26, 0.33, -0.25], [x + 0.26, 0.33, 0.25], [x - 0.26, 0.33, 0.25], [x - 0.26, 0.33, -0.25]]]} width={0.035} update={(t) => [clamp((t - CHECK[i]) / 0.3), 1.2]} />)}
      </Rig>
      {MARKS.map((x, i) => (
        <group key={x} position={[x, 0, 0]}>
          <Rig pose={(g, t) => { g.position.y = 0.82 - 0.12 * reading(t, i) }}>
            <Part name="eye" />
            {/* the reading light sweeps over the mark */}
            <Rig pose={(g, t) => { g.rotation.x = 0.4 - 0.8 * clamp((t - CHECK[i] + 0.1) / 0.4) }}><Beam line={[[[0, 0, 0], [0, -0.42, 0]]]} width={0.16} glow={2.5} on={(t) => 1.5 * reading(t, i)} /></Rig>
          </Rig>
          <Lamp position={[0, 1.46, -0.2]} on={(t) => ss(CHECK[i] + 0.25, CHECK[i] + 0.4, t)} />
        </group>
      ))}
      <Part name="port" position={[2.08, 0.25, 0]} />
      <Lit name="port_ring" position={[2.55, 0.25, 0]} on={(t) => ss(5.3, 5.5, t)} />
      <Line line={[[-1.4, 0.05, 0.62], [1.75, 0.05, 0.62], [2.1, 0.05, 0.62]]} from={4.9} to={5.3} tint="cool" />
      <Pulse line={[[2.6, 0.25, 0], [4.4, 0.3, 0], [5.6, 0.9, -1.2], [8, 2.2, -5]]} from={5.5} to={6.2} glow={5} />
    </Shot>
  )
}

export default function Scene() {
  return (
    <>
      <MissingContact />
      <DrawingToKey />
      <Unfamiliar />
      <LateHandoff />
      <SecondFeed />
      <FourChecks />
    </>
  )
}
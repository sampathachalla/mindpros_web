// P07-C02 · four regions of one board, each put in order before it works.
import { clamp, hit, key, ss } from '../../../LCG03-Capabilities/story/clock'
import { Line, Pulse, Trace } from '../../../LCG03-Capabilities/world/light'
import { Beam, Meter, Module, PI } from '../../../LCG03-Capabilities/world/machines'
import { Lamp, Part, Rig, Shot } from '../../../LCG03-Capabilities/world/parts'

const ALL = { lead: 60, tail: 60 } // all regions stay in the picture of the whole board

// 07A · the processor works, but its pulse ends at a gap. The four steps are joined
// first, then the same pulse runs again and arrives.
const STEPS = [-2.4, -0.8, 0.8, 2.4]
const FOLD = [4.0, 4.8, 5.6]
const WAY = [[0, 0.3, -0.7], [0, 0.05, -0.35], [-2.4, 0.05, -0.35], [-2.4, 0.05, 0.3], [-2.4, 0.24, 0.7]]
const END = [...WAY, [-1.95, 0.24, 1.2]]
const FULL = [...WAY, [-2.4, 0.24, 1.2], [2.4, 0.24, 1.2], [3.6, 0.05, 1.2]]

function Workflow() {
  return (
    <Shot id="07A" {...ALL}>
      <group position={[0, 0, -1.9]}>
        <Part name="proc" />
        {[-1.6, 1.6].map((x) => <Part key={x} name="ram" position={[x, 0, 0]} rotation={[0, PI / 2, 0]} />)}
        <Trace lines={[[[-0.8, 0.28, 0.8], [0.8, 0.28, 0.8], [0.8, 0.28, -0.8], [-0.8, 0.28, -0.8], [-0.8, 0.28, 0.8]]]} width={0.05} update={(t) => [1, (0.25 + 0.85 * ss(0.6, 1, t)) * (1 - 0.7 * ss(3.2, 3.8, t)) + 0.6 * ss(6.6, 7, t)]} />
      </group>
      {STEPS.map((x, i) => (
        <group key={x} position={[x, 0, 1.2]}>
          <Part name="node" /><Part name={`sign_${i}`} shadow={false} />
          <Lamp position={[0, 0, 0.72]} on={(t) => (i === 0 ? ss(4.0, 4.2, t) : ss(FOLD[i - 1] + 0.5, FOLD[i - 1] + 0.65, t))} />
          {i < 3 && <group position={[0.42, 0.2, 0]}><Rig pose={(g, t) => { g.rotation.z = 1.25 * (1 - key(t, [FOLD[i], 0], [FOLD[i] + 0.5, 1])) + Math.abs(hit(t, FOLD[i] + 0.5, 0.03)) }}><Part name="bridge" scale={[0.86, 1, 1]} /></Rig></group>}
        </group>
      ))}
      <Lamp color="amber" position={[-1.6, 0, 1.75]} on={(t) => ss(2.6, 2.75, t) * (1 - ss(4.3, 4.5, t))} />
      <Pulse line={END} from={1.3} to={2.6} />
      <Pulse line={FULL} from={7.0} to={9.0} glow={4} />
      <Line line={FULL} from={7.0} to={9.0} width={0.05} />
      <Lamp position={[3.85, 0, 1.2]} scale={1.5} on={(t) => ss(9, 9.15, t)} />
    </Shot>
  )
}

// 07B · strong modules pass an empty connector. The idle output is traced back to it.
const EMPTY = 0.45
const BACK = [[2.9, 0.05, 1.3], [2.9, 0.05, 0.2], [EMPTY, 0.05, 0.2], [EMPTY, 0.2, -0.3]]
const FORTH = [...BACK].reverse()

function SpecificFit() {
  const fit = (t) => key(t, [4.6, 0], [5.3, 1], [5.8, 1], [6.3, 2])
  return (
    <Shot id="07B" {...ALL}>
      <Part name="bank" position={[0, 0, -0.8]} />
      {[-1.35, -0.45, 1.35].map((x) => <Part key={x} name="plug" position={[x, 0.17, -0.1]} />)}
      {[['process', 0.5], ['test', 1.2], ['comms', 1.9]].map(([kind, at]) => (
        <Rig key={kind} pose={(g, t) => { const x = key(t, [at, -4.6], [at + 2.6, 4.8]); g.position.set(x, 0.03, 1.7); g.visible = x > -4.55 && x < 4.75 }}><Module kind={kind} position={[0, 0.2, 0]} /><Part name="cart" /></Rig>
      ))}
      <Lamp color="amber" position={[2.9, 0, 1.6]} scale={1.5} on={(t) => ss(0.3, 0.5, t) * (1 - ss(6.5, 6.7, t))} />
      <Pulse line={BACK} from={2.6} to={3.5} tint="amber" />
      <Rig pose={(g, t) => { g.position.set(EMPTY, 0.75 + key(t, [3.2, 1.6], [3.7, 0], [4.4, 0], [4.8, 1.6]), -0.2); g.visible = t > 3.1 && t < 4.9 }}><Meter value={(t) => key(t, [3.7, 0], [4.2, 0.5])} scale={0.7} /></Rig>
      <Rig pose={(g, t) => { const k = fit(t); g.position.set(EMPTY, 0.17 + 0.5 * (1 - clamp(k)), key(k, [0, 2.6], [1, 0.75], [2, -0.1]) + hit(t, 6.3, 0.01)); g.visible = t > 4.4 }}><Part name="plug" /></Rig>
      <Pulse line={FORTH} from={6.4} to={7.1} />
      <Line line={FORTH} from={6.4} to={7.1} width={0.05} />
      <Lamp position={[3.25, 0, 1.6]} scale={1.5} on={(t) => ss(7.0, 7.15, t)} />
      {[-1.6, -0.9, 1.7].map((x) => <Part key={x} name="can" position={[x, 0, -1.9]} />)}
    </Shot>
  )
}

// 07C · a transparent multilayer circuit diagram slides over the board, its marks line up, and the feed follows the recorded route.
const [FAILS, OVER] = [1.0, 4.3]
const FIRST = [[-1.5, 0.05, 0.1], [-0.6, 0.05, -0.3], [0.6, 0.05, -0.3], [1.5, 0.05, 0.1]]
const OTHER = [[-1.5, 0.05, 0.1], [-0.9, 0.05, 0.75], [0.9, 0.05, 0.75], [1.5, 0.05, 0.1]]
const up = (line, y) => line.map(([x, , z]) => [x, y, z])
// one layer for the first route, one for the second, one for notes
const MAP = [up(FIRST, 0.04), up(OTHER, 0.12), [[-1.6, 0.12, -0.9], [1.6, 0.12, -0.9]], [[-1.6, 0.2, 1.05], [0.4, 0.2, 1.05]], [[-1.2, 0.04, -1.05], [-1.2, 0.04, 0.9]], [[1.2, 0.2, -1.05], [1.2, 0.2, 0.6]], ...[-1.5, 1.5].map((x) => [[x - 0.16, 0.06, 0.1], [x, 0.06, -0.06], [x + 0.16, 0.06, 0.1], [x, 0.06, 0.26], [x - 0.16, 0.06, 0.1]])]
const NOTE = [[[1.0, 0.2, 0.95], [1.12, 0.2, 1.05], [1.38, 0.2, 0.78]]]

function TheMap() {
  const slide = (t) => [key(t, [1.8, 4.6], [3.0, 0.12], [3.4, 0.0]), 0.55 + key(t, [3.4, 0.25], [3.7, 0]) + hit(t, 3.7, 0.01)]
  return (
    <Shot id="07C" {...ALL}>
      <Part name="bundle" position={[0, 0, -0.2]} />
      {[-1.5, 1.5].map((x) => <Part key={x} name="chip" position={[x, 0, 0.1]} />)}
      {[-1.8, 1.8].flatMap((x) => [-1.25, 1.25].map((z) => <Part key={`${x}${z}`} name="regpin" position={[x, 0.18, z]} scale={[1, 1, 1]} />))}
      <Trace lines={[FIRST]} width={0.07} tint="copper" update={(t) => [1, t < FAILS ? 1 : (1 - ss(OVER - 0.4, OVER, t)) * (Math.sin(t * 31) * Math.sin(t * 17) > 0 ? 0.9 : 0.12)]} />
      <Trace lines={[OTHER]} width={0.07} tint="copper" update={(t) => [clamp((t - OVER - 0.3) / 0.7), 1.2]} />
      <Pulse line={OTHER} from={5.2} to={6.0} />
      <group position={[0, 0, 0.1]} scale={0.55}><Part name="relay" /><Rig pose={(g, t) => { g.position.y = 0.3; g.rotation.z = key(t, [OVER, 1.38], [OVER + 0.3, -1.38]) + hit(t, OVER + 0.3, 0.05) }}><Part name="relay_arm" position={[0, 0, 0.1]} /></Rig></group>
      <Rig pose={(g, t) => { const [x, y] = slide(t); g.position.set(x, y, 0); g.visible = t > 1.7 }}>
        <Part name="mapframe" /><Part name="map" />
        <Trace lines={MAP} width={0.022} update={(t) => [1, 0.35 + 0.35 * ss(3.6, 4, t)]} />
        <Trace lines={[up(OTHER, 0.125)]} width={0.035} update={(t) => [clamp((t - 3.7) / 0.6), 1.2]} />
        <Trace lines={NOTE} width={0.035} tint="copper" update={(t) => [clamp((t - 6.2) / 0.9), 1.4]} />
        <Rig pose={(g, t) => {
          const k = clamp((t - 6.2) / 0.9) * 2
          const i = Math.min(1, Math.floor(k))
          const [a, b] = [NOTE[0][i], NOTE[0][i + 1]]
          const lift = key(t, [5.4, 2.4], [6.1, 0], [7.2, 0], [7.9, 2.4])
          g.position.set(a[0] + (b[0] - a[0]) * (k - i), 0.2 + lift, a[2] + (b[2] - a[2]) * (k - i))
          g.rotation.set(0.35, 0, -0.4)
          g.visible = t > 5.4 && t < 7.9
        }}
        >
          <Part name="stylus" scale={0.8} /><Beam line={[[[0, 0.16, 0], [0, 0, 0]]]} width={0.05} glow={2} on={(t) => 1.6 * ss(6.05, 6.15, t) * (1 - ss(7.1, 7.2, t))} />
        </Rig>
      </Rig>
      <Lamp color="amber" position={[2.3, 0, 0.5]} scale={1.4} on={(t) => ss(FAILS, FAILS + 0.1, t) * (1 - ss(OVER + 0.9, OVER + 1, t))} />
      <Lamp position={[2.3, 0, 0.9]} scale={1.4} on={(t) => ss(OVER + 0.9, OVER + 1.05, t)} />
    </Shot>
  )
}

// 07D · the slot stays empty until contacts, modules, gauges and output are all ready.
const READY = [1.3, 2.1, 2.9, 3.7]

function BeforeAward() {
  const cart = (t) => key(t, [4.6, -5.2], [6.0, 0]) + hit(t, 6.0, 0.01)
  return (
    <Shot id="07D" {...ALL}>
      <Part name="authslot" position={[0, 0, 0.9]} />
      <Rig pose={(g, t) => { g.position.set(cart(t), 0.13, 0.9); g.visible = t > 4.5 }}>
        <Part name="securechip" />
        {[1.05, 0.35, -0.35, -1.05].map((x, i) => <Part key={x} name={`mark_${i}`} position={[x, 0.315, 0.02]} rotation={[-PI / 2, 0, 0]} />)}
      </Rig>
      {/* contacts align */}
      {[-0.32, 0, 0.32].map((z, i) => <Rig key={z} pose={(g, t) => { const off = 1 - key(t, [0.6 + i * 0.1, 0], [READY[0] - 0.1, 1]); g.position.set(-1.9 + off * [0.3, -0.25, 0.35][i], 0, -1.1 + z); g.rotation.y = off * [0.4, -0.3, 0.5][i] }}><Part name="contact" /></Rig>)}
      {/* modules are staged */}
      {['process', 'plan'].map((kind, i) => (
        <group key={kind} position={[-0.95 + i * 0.85, 0, -1.1]}><Part name="socket" scale={0.72} /><Rig pose={(g, t) => { g.position.y = 0.04 + key(t, [READY[0] + i * 0.15, 1.8], [READY[1] - 0.2 + i * 0.15, 0]) + hit(t, READY[1] - 0.2 + i * 0.15, 0.01) }}><Module kind={kind} scale={0.8} /></Rig></group>
      ))}
      {/* the gauge is set */}
      <Meter value={(t) => key(t, [READY[1], 0.05], [READY[2] - 0.2, 0.72], [READY[2], 0.66])} position={[0.95, 0.62, -1.1]} scale={0.85} />
      {/* the output is connected */}
      <Part name="node" position={[2.6, 0, -1.1]} />
      <group position={[1.75, 0.2, -1.1]}><Rig pose={(g, t) => { g.rotation.z = 1.2 * (1 - key(t, [READY[2] + 0.1, 0], [READY[3] - 0.1, 1])) }}><Part name="bridge" scale={0.8} /></Rig></group>
      {READY.map((at, i) => <Lamp key={at} position={[-1.9 + i * 1.5, 0, -0.35]} scale={1.3} on={(t) => ss(at, at + 0.15, t)} />)}
      <Line line={[[-1.9, 0.04, -0.1], [2.6, 0.04, -0.1], [2.6, 0.04, 0.9], [1.95, 0.04, 0.9]]} from={3.7} to={4.6} />
      <Pulse line={[[1.6, 0.4, 0.9], [2.6, 0.2, 0.6], [2.6, 0.25, -1.1], [2.6, 0.3, -4], [2.2, 1.2, -12]]} from={6.3} to={8.4} width={0.12} glow={6} />
    </Shot>
  )
}

export default function Scene() {
  return <><Workflow /><SpecificFit /><TheMap /><BeforeAward /></>
}

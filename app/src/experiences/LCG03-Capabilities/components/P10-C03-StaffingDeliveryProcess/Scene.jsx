// P10-C03 · from an empty station to a tested, connected and re-inspected module.
import { clamp, hit, key, spin, ss } from '../../story/clock'
import { Line, Pulse, Trace } from '../../world/light'
import { Bench, Dial, Gear, Hoist, Module, PI, Socket, TOP } from '../../world/machines'
import { Lamp, Lit, Part, Rig, Shot } from '../../world/parts'

// 05A · the empty station defines the job; the profile is cut into a blank plate.
const PROFILE = [
  [[-0.21, 0, -0.21], [0.21, 0, -0.21], [0.21, 0, 0.21], [-0.21, 0, 0.21], [-0.21, 0, -0.21]],
  ...[-0.42, 0.42].map((x) => Array.from({ length: 25 }, (_, i) => [x + Math.cos((i / 24) * PI * 2) * 0.09, 0, Math.sin((i / 24) * PI * 2) * 0.09])),
]
const [CUT, CUT_END] = [5.6, 8.2]
const cutter = (t) => {
  const k = clamp((t - CUT) / (CUT_END - CUT)) * 3
  const line = k < 1 ? PROFILE[1] : k < 2 ? PROFILE[0] : PROFILE[2]
  const far = (k < 3 ? k % 1 : 1) * (line.length - 1)
  const i = Math.min(line.length - 2, Math.floor(far))
  return [0, 2].map((j) => line[i][j] + (line[i + 1][j] - line[i][j]) * (far - i))
}
const PLATE = [1.05, TOP + 0.02, 0.1]
const plate = (t) => key(t, [8.9, 0], [10.4, 1.9])

function Clarify() {
  const jaw = (t) => key(t, [2.6, 1.0], [3.4, 0.2], [4.8, 0.2], [5.3, 1.0]) + hit(t, 3.4, 0.01)
  const probe = (t) => [key(t, [0.4, -1.8], [1.3, -1.35], [2.3, -0.15], [2.8, -0.75], [4.8, -0.75], [5.4, PLATE[0] - 0.42]), 2.35]
  return (
    <Shot id="05A">
      <Bench scale={[1.35, 1, 1]} />
      <group position={[-0.75, TOP, 0]} scale={0.85}>
        <Part name="mount" />
        {[0, PI].map((turn) => (
          <group key={turn} rotation={[0, turn, 0]} position={[0, 0.3, 0]}><Rig pose={(g, t) => { g.position.x = jaw(t) }}><Part name="jaw" scale={0.7} /></Rig></group>
        ))}
      </group>
      <Dial value={(t) => key(t, [3.4, 0], [4.2, 0.68], [4.5, 0.62], [4.8, 0.64])} position={[-0.75, TOP + 0.75, -0.75]} scale={0.9} />
      <Lamp color="amber" position={[-1.75, TOP, -0.5]} on={(t) => 1 - ss(8.3, 8.6, t)} />
      <Hoist position={[0, 0, -0.26]} hook={(t) => { const [x, y] = probe(t); const [cx] = cutter(t); return [t > CUT - 0.1 ? PLATE[0] + cx * ss(CUT - 0.1, CUT, t) - 0.42 * (1 - ss(CUT - 0.1, CUT, t)) : x, y - key(t, [CUT - 0.5, 0], [CUT, 1.0], [CUT_END, 1.0], [CUT_END + 0.4, 0]), null] }}>
        <Rig pose={(g, t) => { g.visible = t < 5.1 }}><Part name="probe" skip="lens" position={[0, -0.72, 0]} scale={0.9} /><Lit name="probe" position={[0, -0.72, 0]} scale={0.9} on={(t) => ss(0.9, 1.1, t) * (1 - ss(2.4, 2.6, t))} /></Rig>
        <Rig pose={(g, t) => { g.visible = t >= 5.1; g.position.z = t > CUT ? cutter(t)[1] + 0.1 : 0 }}><group position={[0, -0.36, 0]} scale={0.5}><Part name="cutter" skip="steel" /><Rig pose={(g, t) => { g.rotation.y = 40 * spin(t, CUT - 0.4, 0.3) }}><Part name="cutter" skip="dark" /></Rig></group></Rig>
      </Hoist>
      <Trace lines={[[[-1.35, TOP + 0.36, 0.45], [-0.15, TOP + 0.36, 0.45]]]} width={0.08} update={(t) => [clamp((t - 1.3) / 1), 1.2 * (1 - ss(2.5, 2.8, t))]} />
      <Rig pose={(g, t) => { g.position.set(PLATE[0] + plate(t), PLATE[1], PLATE[2]) }}>
        <Rig pose={(g, t) => { g.visible = t < CUT_END }}><Part name="blank" /></Rig>
        <Rig pose={(g, t) => { g.visible = t >= CUT_END }}><Part name="template" /></Rig>
        {[1, 0, 2].map((n, i) => <group key={n} position={[0, 0.086, 0]}><Line line={PROFILE[n]} from={CUT + (i * (CUT_END - CUT)) / 3} to={CUT + ((i + 1) * (CUT_END - CUT)) / 3} off={9} width={0.03} gain={1.4} /></group>)}
      </Rig>
      <Lamp position={[1.75, TOP, -0.5]} on={(t) => ss(8.3, 8.6, t)} />
    </Shot>
  )
}

// 05B · all of them fit the plate. Under the load wheel and a timed handoff two hold.
const FIELD = [['process', -1.35, true], ['test', -0.45, false], ['plan', 0.45, true], ['comms', 1.35, false]]
const wheelX = (t) => key(t, [2.2, -2.3], [4.6, 2.3])
const pressed = (t, x) => 1 - ss(0.15, 0.6, Math.abs(wheelX(t) - x))
const tested = (x) => 2.2 + 2.4 * (0.5 + x / 6.2)

function Evaluate() {
  return (
    <Shot id="05B">
      <Bench scale={[1.35, 1, 1]} />
      <Part name="shelf" position={[0, 0, -1.9]} />
      {FIELD.map(([kind, x, holds], i) => {
        const fail = (t) => (holds ? 0 : ss(tested(x), tested(x) + 0.25, t))
        const back = (t) => (holds ? 0 : key(t, [5.0 + i * 0.12, 0], [6.4 + i * 0.12, 1]))
        const on = (t) => key(t, [5.4, 0], [6.8, holds ? 1 : 0])
        return (
          <group key={kind}>
            <Part name="socket" position={[x, TOP, 0]} scale={0.78} />
            <Lamp position={[x, TOP, 0.62]} on={(t) => (holds ? ss(4.7, 4.9, t) : 0)} />
            <Rig pose={(g, t) => {
              const drop = key(t, [0.4 + i * 0.2, 1.2], [1.3 + i * 0.2, 0])
              g.position.set(x, TOP + 0.05 + drop + 1.05 * Math.sin(back(t) * PI) * 0.6 + 0.24 * back(t) + (holds ? 0.3 * on(t) : 0) - 0.02 * pressed(t, x) - 0.06 * fail(t) * (1 - back(t)) + hit(t, 1.3 + i * 0.2, 0.01), -1.9 * back(t))
              g.rotation.z = (i === 1 ? -1 : 1) * 0.14 * fail(t) * (1 - back(t))
              g.scale.setScalar(0.92)
            }}
            >
              <Module kind={kind} />
            </Rig>
          </group>
        )
      })}
      <Rig pose={(g, t) => { g.position.set(wheelX(t), TOP + 1.27, 0); g.rotation.z = -wheelX(t) / 0.54; g.visible = t > 1.6 && t < 5.2 }}><Part name="load" /></Rig>
      <Hoist position={[0, 0.35, -0.6]} hook={(t) => [wheelX(t), TOP + 1.27 - 0.35 + 0.62, null]} />
      <Dial value={(t) => 0.15 + 0.7 * Math.max(...FIELD.map(([, x]) => pressed(t, x)))} position={[2.35, TOP + 0.7, -0.4]} />
    </Shot>
  )
}

// 05C · the two that held, at the same angle, each beside its test strip.
const chosen = (t) => [key(t, [4.9, -0.9], [6.4, -3.2]), TOP + 0.1 + key(t, [4.5, 0], [5.0, 0.55])]

function Share() {
  return (
    <Shot id="05C">
      <Bench scale={[1.35, 1, 1]} />
      {[['process', -0.9, 2.6], ['plan', 0.9, -2.2]].map(([kind, x, turn], i) => (
        <group key={kind} position={[x, TOP, 0]}>
          <Rig pose={(g, t) => { g.rotation.y = -0.35 + turn * (1 - key(t, [0.6, 0], [2.4, 1])) }}>
            <Part name="turntable" />
            {i === 1 && <Module kind={kind} position={[0, 0.1, 0]} />}
          </Rig>
          {i === 0 && <Rig pose={(g, t) => { const [a, b] = chosen(t); g.position.set(a - x, b - TOP, 0); g.rotation.y = -0.35 + turn * (1 - key(t, [0.6, 0], [2.4, 1])) }}><Module kind={kind} /></Rig>}
          <Rig pose={(g, t) => { g.position.set(0.72 - 0.1 * i, 0.72 * (key(t, [2.4, 0], [2.9, 1]) - 1) + 0.0, 0.15); g.visible = t > 2.4 }}><Part name="teststrip" rotation={[0, -0.35, 0]} /></Rig>
          <Lamp position={[-0.45, 0, 0.6]} on={(t) => ss(2.9 + i * 0.2, 3.1 + i * 0.2, t) * (i === 0 ? 1 : 1 - 0.7 * ss(4.4, 4.6, t))} />
        </group>
      ))}
      <Hoist
        position={[0, 0, -0.26]}
        hook={(t) => {
          const [x, y] = chosen(t)
          return t < 4.5 ? [key(t, [3.0, 1.6], [3.9, -0.9]), key(t, [3.7, 2.6], [4.3, y + 0.8]), key(t, [4.2, 1.0], [4.5, 0.76])] : [x, y + 0.8, 0.76]
        }}
      />
    </Shot>
  )
}

// 05D · docked, connected, adjusted, and inspected again after it has worked.
const dockY = (t) => TOP + 0.05 + key(t, [0.3, 1.3], [1.3, 0])

function Accountable() {
  const work = (t) => 1.6 * spin(t, 2.6, 0.8)
  return (
    <Shot id="05D" tail={3.5}>
      <Bench scale={[1.35, 1, 1]} />
      {[-1.4, 0, 1.4].map((x, i) => (
        <group key={x} position={[x, TOP, 0]}>
          <Part name="socket" />
          {i !== 1 && <Module kind={i ? 'test' : 'comms'} position={[0, 0.05, 0]} />}
          {i !== 1 && <Part name="collar" position={[0, 0.16, 0]} />}
        </group>
      ))}
      <Rig pose={(g, t) => { g.position.y = dockY(t) + hit(t, 1.3, 0.012) }}><Module kind="process" /></Rig>
      <Rig pose={(g, t) => { g.position.y = TOP + 0.16 + key(t, [1.3, 0.8], [1.8, 0]); g.visible = t > 1.2 }}><Part name="collar" /></Rig>
      <Hoist position={[0, 0, -0.26]} hook={(t) => [0, dockY(t) + 0.8 + key(t, [1.5, 0], [2.1, 1.1]), key(t, [1.3, 0.76], [1.5, 1])]} />
      {[-0.7, 0.7].map((x) => <Line key={x} line={[[x - 0.18, TOP + 0.2, 0.2], [x + 0.18, TOP + 0.2, 0.2]]} from={1.9} to={2.3} gain={1.4} />)}
      <Dial value={(t) => key(t, [2.2, 0], [2.8, 0.86], [3.3, 0.84], [3.9, 0.6], [6, 0.61])} position={[0, TOP + 0.95, -0.95]} />
      <group position={[0.7, TOP + 0.02, 0.58]}><Rig pose={(g, t) => { g.rotation.y = -2.4 * key(t, [3.2, 0], [3.9, 1]) }}><Part name="knob" /></Rig></group>
      <group position={[2.35, 1.35, -1]}><Gear name="gear_m" turn={work} /></group>
      <Rig pose={(g, t) => { g.position.set(key(t, [4.4, -1.75], [5.3, 0], [5.8, 0], [6.6, 1.75]), TOP + 0.02, 0.98); g.rotation.y = PI }}><Part name="carriage" skip="lens" /><Lit name="carriage" on={(t) => ss(5.2, 5.4, t) * (1 - ss(5.8, 6, t))} /></Rig>
      {/* the guide the inspection carriage runs on, fixed to the front of the bench */}
      <Part name="plate" position={[0, TOP - 0.05, 0.95]} scale={[4.1, 0.6, 0.2]} />
      <Part name="strip" position={[0, TOP + 0.005, 0.98]} scale={[4, 0.6, 1]} />
      <Lamp position={[-0.7, TOP, 0.62]} on={(t) => ss(5.7, 5.85, t)} />
      <Lamp color="amber" position={[-0.7, TOP, -0.62]} on={(t) => ss(2.7, 2.8, t) * (1 - ss(3.8, 4, t))} />
      <Socket position={[-3, 0.02, 0.6]} />
      <Pulse line={[[1.8, TOP + 0.05, 0.5], [2.1, 0.1, 0.9], [4, 0.04, 1.4], [16, 0.04, 1.4], [44, 0.04, 1.4]]} from={5.9} to={8.2} long={0.12} width={0.14} glow={6} />
    </Shot>
  )
}

export default function Scene() {
  return <><Clarify /><Evaluate /><Share /><Accountable /></>
}

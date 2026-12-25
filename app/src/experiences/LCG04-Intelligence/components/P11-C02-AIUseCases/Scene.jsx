// P11-C02 · archive, service line and document scanner.
import { clamp, hit, key, ss } from '../../../LCG03-Capabilities/story/clock'
import { Line, Pulse, Trace } from '../../../LCG03-Capabilities/world/light'
import { Arch, Gate, PI, Platform, Switch, TOP, Track } from '../../../LCG03-Capabilities/world/machines'
import { Lamp, Part, Rig, Shot } from '../../../LCG03-Capabilities/world/parts'

// 09A · only matching shelves open. Every plate of the answer keeps its line to its source.
const [COLS, ROWS] = [[-1.0875, -0.3625, 0.3625, 1.0875], [0.05, 0.71, 1.37, 2.03]]
const RACK = [-1.05, 0.1, -1.0]
const MATCH = [[1, 3, 3.6], [3, 2, 4.4], [0, 1, 5.2]] // column, row, when it opens
const FRAME = [1.75, 1.62, 0.15]
const cell = (c, r) => [RACK[0] + COLS[c], RACK[1] + ROWS[r], RACK[2]]
const query = (t) => [key(t, [0.6, -3.4], [2.2, RACK[0] - 0.36], [3.0, RACK[0] - 0.36], [3.9, RACK[0] + 1.08], [4.8, RACK[0] - 1.08], [6.4, RACK[0] - 1.08], [7.4, 1.2]), key(t, [2.2, 2.4], [3.0, 2.4], [3.9, 1.74], [4.8, 1.08], [6.4, 1.08], [7.4, 0.9])]

function Archive() {
  return (
    <Shot id="09A">
      <Part name="archive" position={RACK} />
      {COLS.flatMap((_, c) => ROWS.map((__, r) => {
        const [x, y, z] = cell(c, r)
        const at = MATCH.find(([a, b]) => a === c && b === r)?.[2]
        return (
          <group key={`${c}${r}`} position={[x, y, z]}>
            <Part name="source" />
            <Rig pose={(g, t) => { g.position.set(0, 0.24, 0.43); g.rotation.x = at ? -1.25 * key(t, [at - 0.5, 0], [at, 1]) : 0; g.position.y = 0.24 + (at ? 0.24 * key(t, [at - 0.5, 0], [at, 1]) : 0) }}><Part name="lockbar" scale={0.95} /></Rig>
          </group>
        )
      }))}
      <Rig pose={(g, t) => { const [x, y] = query(t); g.position.set(x, y, 0.02); g.visible = t > 0.6 && t < 7.3; g.rotation.x = 0.1 * Math.sin(t * 3) }}><Part name="query" /></Rig>
      <Trace lines={[[[-3.4, 0.7, 0], [0.4, 0.7, 0]]]} width={0.03} tint="copper" update={(t) => [clamp(t / 1.2), 0.5]} />
      <Platform position={[FRAME[0], 0, FRAME[2]]} scale={[0.75, 1, 0.9]} />
      <Part name="frame" position={FRAME} />
      {MATCH.map(([c, r, at], i) => {
        const from = cell(c, r)
        const to = [FRAME[0] - 0.56 + i * 0.56, FRAME[1] - 0.18, FRAME[2] + 0.02]
        return (
          <group key={at}>
            <Rig pose={(g, t) => {
              const out = key(t, [at, 0], [at + 0.5, 1])
              const go = key(t, [at + 0.5, 0], [at + 1.5, 1])
              g.visible = t > at
              g.position.set(from[0] + (to[0] - from[0]) * go, from[1] + 0.05 + (to[1] - from[1] - 0.05) * go + 0.2 * Math.sin(go * PI), from[2] + 0.9 * out + (to[2] - from[2] - 0.9) * go)
            }}
            >
              <Part name="card" />
            </Rig>
            <Line line={[[from[0], from[1] + 0.24, from[2] + 0.42], [from[0], from[1] + 0.24, from[2] + 0.75], [to[0], to[1] + 0.42, to[2] + 0.1], [to[0], to[1] + 0.34, to[2] + 0.04]]} from={at + 1.3} to={at + 1.9} tint="cool" width={0.018} gain={1.1} />
          </group>
        )
      })}
      <Lamp position={[FRAME[0] + 0.75, TOP, 0.55]} on={(t) => ss(7.1, 7.3, t)} />
      {/* a second question without enough evidence stops at the review gate */}
      <Track position={[-1.9, 0.56, 1.1]} scale={[0.55, 0.9, 0.5]} />
      <Gate position={[-0.95, 0.54, 1.1]} scale={0.62} open={() => 0} />
      <Rig pose={(g, t) => { g.position.set(key(t, [7.8, -4], [9.2, -1.55]) + hit(t, 9.2, 0.01), 0.8, 1.1); g.visible = t > 7.7 }}><Part name="query" /></Rig>
      <Lamp color="amber" position={[-0.6, 0.56, 1.1]} scale={1.3} on={(t) => ss(9.1, 9.25, t) * (0.8 + 0.2 * Math.sin(t * 5))} />
    </Shot>
  )
}

// The paper track of the scanner: sheets still need rollers. moved(t) is how far the paper has come.
const ROLLERS = Array.from({ length: 17 }, (_, i) => -2.4 + i * 0.3)
const DECK = 1.02
function PaperTrack({ moved }) {
  return (
    <>
      <Part name="conveyor" position={[0, 0.95, 0]} />
      {ROLLERS.map((x) => <group key={x} position={[x, 0.95, 0]}><Rig pose={(g, t) => { g.rotation.z = -moved(t) / 0.07 }}><Part name="roller" /></Rig></group>)}
    </>
  )
}

// 09B · the routine request runs through, the second one waits for an approval.
const LANE = [0.05, 0.05]
const capsule = [
  (t) => key(t, [0.3, -3.6], [1.3, -1.2], [1.6, -1.2], [2.3, -0.1], [2.7, -0.1], [4.2, 3.6]),
  (t) => key(t, [2.0, -3.6], [3.0, -1.2], [3.3, -1.2], [4.0, -0.1], [4.4, -0.1], [5.0, 0.85], [6.6, 0.85], [7.8, 3.6]),
]
const strip = [2.4, 4.1]
const PASS = 6.1

function ServiceLine() {
  return (
    <Shot id="09B">
      <Track position={[0, 0.95, 0]} />
      <group position={[-1.2, 0.86, 0]} rotation={[0, PI / 2, 0]}><Arch scale={1.28} on={(t) => Math.max(...[1.3, 3.0].map((at) => ss(at - 0.1, at, t) * (1 - ss(at + 0.3, at + 0.45, t))))} /></group>
      <Part name="magazine" position={[-0.1, 1.95, 0]} />
      {[-0.55, 0.35].map((x) => <Part key={x} name="tower" position={[x, 0, -0.95]} scale={[0.5, 1.2, 0.5]} />)}
      {capsule.map((x, i) => (
        <Rig key={strip[i]} pose={(g, t) => { g.position.set(x(t), DECK + 0.215, LANE[i]); g.visible = x(t) > -3.55 && x(t) < 3.55 }}>
          <Rig pose={(g, t) => { g.rotation.x = 0.04 * Math.sin(x(t) * 21) }}><Part name="capsule" /></Rig>
          <Rig pose={(g, t) => { g.position.y = 0.21 + key(t, [strip[i], 0.62], [strip[i] + 0.25, 0]); g.visible = t > strip[i] }}><Part name="context" /></Rig>
        </Rig>
      ))}
      <Gate position={[1.55, 0.92, 0]} open={(t) => key(t, [2.8, 0], [3.2, 1], [4.2, 1], [4.6, 0], [PASS + 0.2, 0], [PASS + 0.7, 1])} />
      <Lamp color="amber" position={[1.55, DECK + 0.05, -0.75]} scale={1.5} on={(t) => ss(4.9, 5.05, t) * (1 - ss(PASS + 0.1, PASS + 0.3, t))} />
      <Lamp position={[1.85, DECK + 0.05, -0.75]} scale={1.5} on={(t) => Math.max(ss(3, 3.1, t) * (1 - ss(4.3, 4.5, t)), ss(PASS + 0.1, PASS + 0.3, t))} />
      <group position={[0.75, DECK, 0.95]}><Part name="tower" position={[0, -DECK, 0]} scale={[0.6, DECK / 2, 0.6]} /><Switch on={(t) => ss(PASS - 0.2, PASS, t)} color="mint" /></group>
      <Line line={[[1.9, DECK + 0.02, 0.72], [2.55, DECK + 0.02, 0.72]]} from={7.6} to={8} tint="cool" gain={1.2} />
      <Pulse line={[[2.6, DECK, 0], [3.4, 0.04, 0.6], [7, 0.04, 0.8]]} from={7.8} to={8.8} />
    </Shot>
  )
}

// 09C · fields lift out of the sheets into matching slots. Two records disagree on one value.
const sheetX = (i) => (t) => key(t, [0.3 + i * 0.75, -3.6], [1.9 + i * 0.75, -0.2], [2.3 + i * 0.75, 0.15], [3.6 + i * 0.75, 3.6])
const JIG = [0.95, 2.05, -0.75]
const LEAN = 0.95
const slot = (n, off = 0) => {
  const [x, z] = [(n % 3) * 0.5 - 0.5, n < 3 ? -0.22 : 0.22]
  return [JIG[0] + x + off, JIG[1] - z * Math.sin(LEAN) + 0.06 * Math.cos(LEAN), JIG[2] + z * Math.cos(LEAN) + 0.06 * Math.sin(LEAN)]
}
const TILES = [[0, 2.4], [1, 2.6], [2, 3.1], [3, 3.35], [4, 3.9]]

function Tile({ name = 'tile', at, land, end, after }) {
  return (
    <Rig pose={(g, t) => {
      const go = key(t, [at, 0], [land, 1])
      const p = after?.(t) ?? end
      g.visible = t > at - 0.05
      g.position.set(...[0.1, DECK + 0.05, 0.1].map((v, j) => v + (p[j] - v) * go))
      g.position.y += 0.3 * Math.sin(go * PI)
      g.rotation.x = LEAN * go
    }}
    >
      <Part name={name} />
    </Rig>
  )
}

function Documents() {
  // Both values stay side by side until a person decides; then one is seated.
  const seat = (t) => key(t, [6.3, 0], [6.9, 1])
  const lifted = (side) => { const p = slot(5, side * 0.17); return [p[0], p[1] + 0.2, p[2] + 0.28] }
  return (
    <Shot id="09C">
      <PaperTrack moved={(t) => 0.9 * t} />
      <group position={[-1.0, 0.86, 0]} rotation={[0, PI / 2, 0]}><Arch scale={1.28} on={(t) => ss(0.8, 1, t) * (1 - 0.7 * ss(4.4, 4.8, t))} /></group>
      <Part name="optic" position={[-1.0, 1.5, 0]} scale={0.8} />
      <Trace lines={[[[-1.0, DECK + 0.03, -0.5], [-1.0, DECK + 0.03, 0.5]]]} width={0.09} glow={1.5} update={(t) => [1, ss(0.9, 1.1, t) * (1 - ss(4.2, 4.5, t))]} />
      {[0, 1, 2].map((i) => (
        <Rig key={i} pose={(g, t) => { const x = sheetX(i)(t); g.position.set(x, DECK, 0); g.rotation.y = [0.05, -0.04, 0.03][i]; g.visible = x > -3.55 && x < 3.55 }}><Part name="sheet" scale={[1.15, 1, 1.05]} /><Part name={`form_${i}`} shadow={false} scale={[1.15, 1, 1.05]} /></Rig>
      ))}
      <group position={JIG} rotation={[LEAN, 0, 0]}><Part name="jig" /></group>
      {[-0.6, 0.6].map((x) => <Part key={x} name="tower" position={[JIG[0] + x, 0, JIG[2] - 0.35]} scale={[0.45, 0.93, 0.45]} />)}
      {TILES.map(([n, at]) => <Tile key={n} at={at} land={at + 0.9} end={slot(n)} />)}
      <Tile at={4.0} land={4.9} end={lifted(-1)} after={(t) => lifted(-1).map((v, j) => v + (slot(5)[j] - v) * seat(t))} />
      <Tile name="tile_b" at={4.2} land={5.1} end={lifted(1)} after={(t) => lifted(1).map((v, j) => v + ([JIG[0] + 1.25, DECK + 0.9, JIG[2] + 0.5][j] - v) * seat(t))} />
      <Lamp color="amber" position={[JIG[0] + 1.0, 2.35, JIG[2]]} scale={1.6} on={(t) => ss(5.0, 5.2, t) * (1 - ss(6.3, 6.5, t))} />
      <Lamp position={[JIG[0] - 1.0, 2.35, JIG[2]]} scale={1.6} on={(t) => ss(6.9, 7.05, t)} />
      <Trace lines={[[[JIG[0] - 0.82, 2.42, JIG[2] - 0.22], [JIG[0] + 0.82, 2.42, JIG[2] - 0.22]]]} width={0.04} update={(t) => [clamp((t - 6.9) / 0.5), 1.1]} />
      <Part name="tower" position={[2.5, 0, -1.1]} scale={[0.8, 0.65, 0.8]} />
      <Part name="membank" position={[2.5, 1.3, -1.1]} scale={0.95} />
    </Shot>
  )
}

export default function Scene() {
  return <><Archive /><ServiceLine /><Documents /></>
}

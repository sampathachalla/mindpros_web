// P09-C03 · the need finds direction: each arrow key takes us inside to one question. Up: the
// goal. Left: the expertise. Right: time and place. Down: the limits. Then all
// four press together and their light forms one document.
import { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { clock, ease, mix, pop, spring, ss, story } from '../../story/clock'
import { KEY, sceneTime } from '../../story/keys'
import { Stage } from '../../world/Inside'
import { Trace } from '../../world/light'
import { Part } from '../../world/models'
import { arc, COOL, curve, grow, WARM } from '../../world/shapes'

const [goalTime, crewTime, placeTime, limitTime] = ['UP', 'LEFT', 'RIGHT', 'DOWN'].map(sceneTime)

// Everything of one arrow stands on its stage inside the keyboard.
function OnArrow({ id, time, from, to, children }) {
  const group = useRef(null)
  useFrame(() => grow(group.current, pop(time(clock.T), from, to)))
  return <Stage id={id}><group ref={group}>{children}</group></Stage>
}

// A part whose place, turn and size come from the clock. move(group, seconds since `from`, T)
function Moving({ time, from, move, ...props }) {
  const group = useRef(null)
  useFrame(() => {
    const T = time(clock.T)
    move(group.current, T - from, T)
  })
  return <Part ref={group} {...props} />
}

// Up: a landscape with a path of light that climbs to a flag.
const { trail, trees } = story.land
const TRAIL = [trail.map(([x, y, z]) => [x, y + 0.015, z])]
const SUMMIT = trail.at(-1)

function Goal() {
  return (
    <OnArrow id="UP" time={goalTime} from={74.5} to={78.2}>
      <Part name="land" position={[0, 0.05, 0]} />
      <group position={[0, 0.05, 0]}>
        {trees.map(([x, y, z, s]) => <Part key={x} name="tree" position={[x, y, z]} scale={s * 0.7} />)}
        <Trace lines={TRAIL} width={0.016} base={0.9} update={(T) => [ss(75.4, 77.2, goalTime(T)), 1.1]} />
        <Moving name="flag" time={goalTime} from={76.9} position={SUMMIT} move={(g, x, T) => {
          grow(g, 0.75 * ease(x / 0.5))
          g.rotation.y = 0.12 * Math.sin(T * 2.4)
        }} />
      </group>
    </OnArrow>
  )
}

// Left: the key is a toolbox; the right person and the tools come forward.
const CREW = [[-0.42, -0.18], [0, -0.28], [0.42, -0.18]]
const TOOLS = [ // [part, size, from x y z, to x y]
  ['gear_a', 0.65, -0.62, 0.62, 0.05, -0.27, 0.34],
  ['gear_b', 0.62, -0.5, 0.5, 0.12, -0.15, 0.47],
  ['laptop', 0.65, 0.6, 0.3, 0.25, 0.02, 0.06],
  ['wrench', 0.6, 0.62, 0.6, 0, 0.27, 0.22],
  ['driver', 0.6, 0.48, 0.62, -0.1, 0.38, 0.2],
]

function Expertise() {
  return (
    <OnArrow id="LEFT" time={crewTime} from={78.5} to={82.2}>
      <Part name="tray" scale={[1.25, 0.8, 1.2]} />
      {CREW.map(([x, z], i) => (
        <Moving key={x} name="person" look={i === 1 ? undefined : 'cool'} time={crewTime} from={78.5} move={(g, s) => {
          grow(g, 0.95 * spring((s - 0.5 - i * 0.15) / 0.8) * (i === 1 ? 1 : 1 - 0.25 * ss(2, 2.6, s)))
          g.position.set(x * (1 + (i === 1 ? 0 : 0.35 * ss(1.9, 2.6, s))), 0.04, z + (i === 1 ? 0.3 * ss(1.8, 2.6, s) : -0.12 * ss(1.9, 2.6, s)))
        }} />
      ))}
      {TOOLS.map(([name, size, x0, y0, z0, x1, y1], i) => (
        <Moving key={name} name={name} time={crewTime} from={78.5} move={(g, s, T) => {
          const k = ss(1.9, 2.8, s)
          grow(g, size * spring((s - 0.8 - i * 0.12) / 0.8))
          g.position.set(mix(x0, x1, k), mix(y0, y1, k) + Math.sin(T * 2 + i) * 0.012, mix(z0, name === 'laptop' ? 0.42 : 0.3, k))
          if (name === 'gear_a') g.rotation.z = T
          if (name === 'gear_b') g.rotation.z = -T * 1.6
          if (name === 'wrench') g.rotation.z = -0.5
          if (name === 'driver') g.rotation.z = -0.75
        }} />
      ))}
    </OnArrow>
  )
}

// Right: a calendar opens, a clock, a place, an office and a home.
const COMMUTE = [arc([0.2, 0.4, 0.3], [0.66, 0.26, 0.3], 0.18, 20)]

function TimeAndPlace() {
  return (
    <OnArrow id="RIGHT" time={placeTime} from={82.5} to={86.2}>
      <Moving name="calendar" time={placeTime} from={82.5} position={[-0.18, 0.03, -0.15]} scale={0.88} move={(g, s) => { g.rotation.x = -1.5 * (1 - spring((s - 0.1) / 1.1)) }} />
      <Clock />
      <Moving name="marker" time={placeTime} from={82.5} move={(g, s) => {
        grow(g, 0.8 * spring((s - 1.3) / 0.7))
        g.position.set(0.42, 0.04 + 0.5 * (1 - ease((s - 1.3) / 0.35)), -0.18)
      }} />
      <Moving name="office" time={placeTime} from={82.5} position={[0.2, 0.03, 0.3]} move={(g, s) => grow(g, 0.42 * spring((s - 1.8) / 0.8))} />
      <Moving name="home" time={placeTime} from={82.5} position={[0.66, 0.03, 0.3]} move={(g, s) => grow(g, 0.5 * spring((s - 2) / 0.8))} />
      <Trace lines={COMMUTE} width={0.016} update={(T) => [ss(84.8, 85.4, placeTime(T)), 1]} />
    </OnArrow>
  )
}

function Clock() {
  const face = useRef(null)
  const short = useRef(null)
  const long = useRef(null)
  useFrame(() => {
    const s = placeTime(clock.T) - 82.5
    grow(face.current, 0.7 * spring((s - 0.8) / 0.8))
    long.current.rotation.z = -s * 3
    short.current.rotation.z = -s * 0.25 - 1
  })
  return (
    <group ref={face} position={[-0.18, 0.95, -0.12]} rotation={[0, 0.15, 0]}>
      <Part name="clock" />
      <Part name="hand_short" ref={short} position={[0, 0, 0.004]} />
      <Part name="hand_long" ref={long} position={[0, 0, 0.012]} />
    </group>
  )
}

// Down: clear walls close around a server. Protection, not a cage.
const WALLS = [ // [part, x, y, z]
  ['case_front', 0, 0, 0.5],
  ['case_front', 0, 0, -0.5],
  ['case_side', 0.5, 0, 0],
  ['case_side', -0.5, 0, 0],
  ['case_lid', 0, 0.9, 0],
]
// Two rounded squares of light on the desk around it.
const boundary = (r) => [Array.from({ length: 49 }, (_, i) => {
  const a = (i / 48) * Math.PI * 2
  const soft = (v) => Math.sqrt(Math.abs(v)) * Math.sign(v)
  return [soft(Math.cos(a)) * r, 0.04, soft(Math.sin(a)) * r]
})]
const INNER = boundary(0.6)
const OUTER = boundary(0.72)

function Limits() {
  return (
    <OnArrow id="DOWN" time={limitTime} from={86.5} to={90.2}>
      <Part name="server" scale={0.78} position={[0, 0.03, 0]} />
      <group scale={0.84}>
        {WALLS.map(([name, x, y, z], i) => (
          <Moving key={`${x}${y}${z}`} name={name} time={limitTime} from={87 + i * 0.1} move={(g, s) => {
            const k = ease(s / 0.5)
            g.visible = k > 0.02
            g.position.set(x, y + (1 - k) * 0.95, z)
            g.scale.y = Math.max(0.02, k)
          }} />
        ))}
        <Moving name="case" only="signal" time={limitTime} from={87.2} move={(g, s) => {
          const k = ss(0, 0.8, s)
          g.visible = k > 0.01
          g.scale.y = Math.max(0.01, k)
        }} />
      </group>
      <Moving name="lock" time={limitTime} from={88} position={[0, 0.3, 0.46]} move={(g, s) => grow(g, 0.8 * spring(s / 0.7))}>
        <Moving name="shackle" time={limitTime} from={88} move={(g, s) => g.position.set(0, 0.24 + 0.06 * (1 - ss(0.3, 0.5, s)), 0)} />
      </Moving>
      {[0, 1, 2].map((i) => (
        <Moving key={i} name="sheet" time={limitTime} from={88.6 + i * 0.14} position={[0.68 + i * 0.05, 0.06 + i * 0.05, 0.32 - i * 0.13]} rotation={[0, -0.35, 0]} move={(g, s) => grow(g, 0.47 * spring(s / 0.7))} />
      ))}
      <Trace lines={INNER} width={0.014} tint={WARM} update={(T) => [ss(89, 89.6, limitTime(T)), 1]} />
      <Trace lines={OUTER} width={0.014} tint={COOL} update={(T) => [ss(89.15, 89.75, limitTime(T)), 1]} />
    </OnArrow>
  )
}

// All four press as one; four streams become the document that goes to Enter.
const MEET = [5.5, 1.2, 2.18]
const STREAMS = ['UP', 'LEFT', 'RIGHT', 'DOWN'].map((id) => {
  const { x, z } = KEY[id]
  return curve([[x, 0.75, z], [(x + 5.5) / 2, 1.24, (z + 2.23) / 2], MEET], 20)
})

function Document() {
  const sheet = useRef(null)
  useFrame(() => {
    const { T } = clock
    const go = ss(92.9, 94.1, T)
    grow(sheet.current, T < 94.2 ? 1.7 * spring((T - 91) / 0.7) * mix(1, 0.4, go) : 0)
    sheet.current.position.set(mix(5.5, KEY.ENTER.x, go), mix(1.25, 0.32, go), mix(2.03, KEY.ENTER.z, go))
    sheet.current.rotation.x = mix(-0.42, -1.5, go)
  })
  return <Part name="sheet" look="light" ref={sheet} />
}

export default function Guidance() {
  return (
    <>
      <Goal />
      <Expertise />
      <TimeAndPlace />
      <Limits />
      <Trace lines={STREAMS} width={0.04} update={(T) => [ss(90.5, 91.1, T), 1 - ss(91.4, 91.9, T)]} />
      <Document />
    </>
  )
}

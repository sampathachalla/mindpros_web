// P09-C04 · the visitor takes over: Enter opens into its layers, small signs at
// the edge answer each filled field, and only a prepared draft presses Enter and
// folds an envelope on it. At the end one line of light joins the five areas.
import { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { clock, mix, pop, ss, story } from '../../story/clock'
import { form } from '../../story/form'
import { enterOpen, heightOf, KEY, TOP } from '../../story/keys'
import { Glows, Trace } from '../../world/light'
import { Part } from '../../world/models'
import { arc, grow } from '../../world/shapes'

const { x: X, z: Z } = KEY.ENTER
const LAYERS = [['enter_base', 0.3, 0.62], ['enter_plate', 0.38, 0.98], ['enter_frame', 0.42, 1.24]] // [part, closed, open]
const SPRINGS = [-0.6, 0, 0.6]

function Layers() {
  const layers = useRef([])
  const springs = useRef(null)
  useFrame(() => {
    const open = enterOpen(clock.T)
    LAYERS.forEach(([, closed, wide], i) => {
      layers.current[i].visible = open > 0.01
      layers.current[i].position.y = mix(closed, wide, open)
    })
    springs.current.visible = open > 0.01
    springs.current.scale.y = 0.03 + open * 0.32
  })
  return (
    <>
      {LAYERS.map(([name], i) => <Part key={name} name={name} position={[X, 0, Z]} ref={(el) => { layers.current[i] = el }} />)}
      <group ref={springs} position={[X, 0.3, Z]}>
        {SPRINGS.map((x) => <Part key={x} name="spring" position={[x, 0, 0]} />)}
      </group>
    </>
  )
}

// A sign grows when its field is filled in and goes when the form closes.
function Sign({ field, x, y, size, children }) {
  const group = useRef(null)
  const shown = useRef(0)
  useFrame((_, delta) => {
    const goal = form.filled[field] ? 1 : 0
    shown.current += (goal - shown.current) * (1 - Math.exp(-Math.min(0.1, delta) * 9))
    grow(group.current, size * shown.current * ss(101, 101.8, clock.T) * (1 - ss(113, 113.4, clock.T)))
  })
  return <group ref={group} position={[X + x, y, Z + 0.15]}>{children}</group>
}

const VOICE = [0.3, 0.55, 0.85, 0.6, 1, 0.7, 0.9, 0.5, 0.35]

// The finished message folds shut on the pressed key.
function Envelope() {
  const all = useRef(null)
  const flap = useRef(null)
  useFrame(() => {
    const { T } = clock
    grow(all.current, form.drafted ? pop(T, 114.15, 200, 0.4) * 1.3 : 0)
    all.current.position.y = TOP + 0.05 + heightOf(KEY.ENTER, T, form.drafted)
    flap.current.rotation.x = -Math.PI * 0.94 * (1 - ss(114.35, 115, T))
  })
  return (
    <group ref={all} position={[X, TOP, Z + 0.31]} rotation={[-Math.PI / 2, 0, 0]}>
      <Part name="envelope" />
      <group position={[0, 0.475, 0]}><Part name="flap" ref={flap} /></group>
    </group>
  )
}

const POINTS = story.recall.map(([, x, y, z]) => [x, y, z])
const HOPS = [0, 1, 2, 3].map((i) => [arc(POINTS[i], POINTS[i + 1], 1.5, 30)])
// Without a draft the line of light stops before Enter.
const reached = (i) => i < 4 || form.drafted
function areaLight(T, put) {
  story.recall.forEach(([at], i) => {
    if (reached(i)) put(i, POINTS[i], 2.2, ss(at - 0.1, at + 0.15, T) * (0.4 + 0.8 * Math.exp(-Math.max(0, T - at) * 2)))
  })
}

export default function ContactForm() {
  return (
    <>
      <Layers />
      <Sign field="name" x={-2.2} y={2.9} size={0.9}><Part name="person" /></Sign>
      <Sign field="email" x={2.2} y={3} size={0.7}>
        <Part name="envelope" rotation={[0, -0.25, 0]}>
          <Part name="flap" position={[0, 0.475, 0]} />
        </Part>
      </Sign>
      <Sign field="phone" x={-2.2} y={2.1} size={1}>
        {VOICE.map((v, i) => <Part key={v} name="wavebar" position={[(i - 4) * 0.062, 0, 0]} scale={[1, v, 1]} />)}
      </Sign>
      <Sign field="service" x={2.2} y={2.2} size={1}><Part name="service" /></Sign>
      <Envelope />
      {HOPS.map((lines, i) => (
        <Trace key={story.recall[i][0]} lines={lines} width={0.035} base={0.8} update={(T) => [ss(119.2 + i, 120.2 + i, T), reached(i + 1) ? 1.1 : 0]} />
      ))}
      <Glows count={story.recall.length} update={areaLight} />
    </>
  )
}

// P09-C02 · the world opens a door: F5 to F8 press in turn, and each takes us inside
// the keyboard, where its picture made of light plays: a call, a letter, a contract, people.
import { useLayoutEffect, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { clock, ease, pop, spring, ss } from '../../story/clock'
import { KEY, sceneTime } from '../../story/keys'
import { Stage } from '../../world/Inside'
import { Trace } from '../../world/light'
import { Part } from '../../world/models'
import { along, arc, COOL, curve, grow, WARM } from '../../world/shapes'

const ROW = ['F5', 'F6', 'F7', 'F8'].map((id) => KEY[id])
const [callTime, mailTime, contractTime, talentTime] = ['F5', 'F6', 'F7', 'F8'].map(sceneTime)

// Phone: it rings and warm rings go out; after a pause cool rings come back.
const RING = [Array.from({ length: 65 }, (_, i) => [Math.cos((i / 64) * Math.PI * 2), 0, Math.sin((i / 64) * Math.PI * 2)])]
const RINGS = [0, 0.22, 0.44].flatMap((late) => [
  { start: 52.75 + late, lasts: 1.25, tint: WARM },
  { start: 54.35 + late, lasts: 1.15, tint: COOL, back: true },
])

function Ring({ start, lasts, tint, back }) {
  const ring = useRef(null)
  const progress = (T) => (callTime(T) - start) / lasts
  useFrame(() => {
    const x = progress(clock.T)
    ring.current.scale.setScalar(0.44 + 1.7 * (back ? 1 - ss(0, 1, x) : ease(x)))
  })
  return (
    <group ref={ring} position={[0, 0.45, 0]}>
      <Trace
        lines={RING}
        width={0.018}
        tint={tint}
        base={1}
        update={(T) => {
          const x = progress(T)
          if (x <= 0 || x >= 1) return [0, 0]
          return [1, 1.1 * (back ? ss(0, 0.35, x) * (1 - ss(0.88, 1, x)) : ss(0, 0.06, x) * (1 - ss(0.35, 1, x)))]
        }}
      />
    </group>
  )
}

function Phone() {
  const phone = useRef(null)
  useFrame(() => {
    const T = callTime(clock.T)
    grow(phone.current, pop(T, 52.4, 56.2))
    phone.current.rotation.z = 0.75 + 0.07 * Math.sin((T - 52.7) * 38) * ss(52.7, 52.8, T) * (1 - ss(53.7, 54, T))
  })
  return <Part name="phone" look="light" ref={phone} position={[0, 0.5, 0]} />
}

// Mail: the flap opens, a letter slides up and back, the flap closes.
function Mail() {
  const all = useRef(null)
  const flap = useRef(null)
  const letter = useRef(null)
  useFrame(() => {
    const T = mailTime(clock.T)
    const x = T - 56.3
    grow(all.current, pop(T, 56.35, 60.3) * 0.8)
    const open = ss(0.15, 0.75, x) * (1 - ss(2.1, 2.7, x))
    flap.current.rotation.x = -Math.PI * 0.94 * open
    flap.current.position.z = -0.035 * open
    letter.current.position.y = 0.02 + 0.27 * ss(0.6, 1.25, x) * (1 - ss(1.5, 2.1, x))
  })
  return (
    <group ref={all} position={[0, 0.06, 0]} rotation={[-0.3, 0, 0]}>
      <Part name="envelope" look="light" />
      <group position={[0, 0.475, 0]}><Part name="flap" look="light" ref={flap} /></group>
      <Part name="letter" look="light" ref={letter} position={[0, 0.02, -0.02]} />
    </group>
  )
}

// Government: the building lifts apart and locks together, and a document
// enters through three closing rings.
const PATH = curve([[-1.5, 1.5, 1.28], [-0.86, 1.36, 0.96], [-0.3, 1.16, 0.56], [-0.02, 1, 0.22]].map(([x, y, z]) => [x, y - 0.69, z]))
const LAYERS = [['gov_steps', 0, 0, 0], ['gov_columns', 0, 0.3, 0.4], ['gov_roof', 0.42, 0.62, 0.95]] // [part, height, lift, locks after]

function Gate({ index }) {
  const place = useRef(null)
  const ring = useRef(null)
  const at = 24 + index * 6
  useLayoutEffect(() => {
    const { parent, position } = place.current
    parent.updateWorldMatrix(true, false)
    place.current.lookAt(parent.localToWorld(position.clone().set(...PATH[at + 1])))
  }, [at])
  useFrame(() => grow(ring.current, pop(contractTime(clock.T), 62 + index * 0.12, 64.2, 0.3) * (0.17 - 0.016 * index)))
  return (
    <group ref={place} position={PATH[at]}>
      <group rotation={[Math.PI / 2, 0, 0]}><Part name="ring" ref={ring} /></group>
    </group>
  )
}

function Government() {
  const all = useRef(null)
  const layers = useRef([])
  const paper = useRef(null)
  useFrame(() => {
    const T = contractTime(clock.T)
    const x = T - 60.3
    grow(all.current, pop(T, 60.3, 64.3) * 0.95)
    LAYERS.forEach(([, height, lift, after], i) => {
      const apart = ss(0.05, 0.4, x) * (1 - ease((x - 0.5 - after * 0.75) / 0.4))
      layers.current[i].position.y = height + lift * apart
    })
    const k = ss(2, 3.5, x)
    grow(paper.current, k < 0.995 ? ss(1.7, 2, x) * 0.52 * (1 - 0.55 * k) : 0)
    paper.current.position.set(...along(PATH, k))
  })
  return (
    <>
      <group ref={all} rotation={[0, -0.12, 0]}>
        {LAYERS.map(([name], i) => <Part key={name} name={name} look="light" ref={(el) => { layers.current[i] = el }} />)}
      </group>
      <Part name="sheet" look="light" ref={paper} rotation={[-0.2, 0.5, 0]} />
      {[0, 1, 2].map((i) => <Gate key={i} index={i} />)}
      <Trace lines={[PATH]} width={0.014} update={(T) => [ss(62, 62.85, contractTime(T)), 1 - ss(63.9, 64.3, contractTime(T))]} />
    </>
  )
}

// Talent: four people rise around the first, linked by light.
const AROUND = [[-0.4, -0.14], [-0.25, 0.2], [0.25, 0.2], [0.4, -0.14]]
const crown = AROUND.map(([x, z]) => [x, 0.3, z])
const FRIENDS = [
  ...crown.map((p) => arc([0, 0.42, 0], p, 0.1, 14)),
  ...crown.slice(1).map((p, i) => arc(crown[i], p, 0.05, 10)),
]

function Talent() {
  const all = useRef(null)
  const others = useRef([])
  useFrame(() => {
    const T = talentTime(clock.T)
    const x = T - 64.3
    grow(all.current, pop(T, 64.4, 68.3))
    AROUND.forEach(([px, pz], i) => {
      grow(others.current[i], 0.72 * spring((x - 0.7 - i * 0.17) / 0.8))
      others.current[i].rotation.y = Math.atan2(-px, -pz) * ss(1.6, 2.2, x)
    })
  })
  return (
    <>
      <group ref={all}>
        <Part name="person" look="light" />
        <Part name="ring" scale={0.17} position={[0, 0.012, 0]} />
        {AROUND.map(([x, z], i) => <Part key={x} name="person" look="cool" position={[x, 0, z]} ref={(el) => { others.current[i] = el }} />)}
      </group>
      <Trace lines={FRIENDS} width={0.012} update={(T) => [ss(66, 67.2, talentTime(T)), 1 - ss(67.4, 67.8, talentTime(T))]} />
    </>
  )
}

// Light runs under the keys from all four to the arrows.
const ONWARD = ROW.map((key, i) => curve([
  [key.x, 0.12, -2.3],
  [key.x + 0.3, 0.1, -1.86],
  [3.6, 0.1, -1.75 + i * 0.06],
  [4 + i * 0.07, 0.1, 1.2],
  [5.5, 0.12, 2.22],
]))

export default function Channels() {
  return (
    <>
      <Stage id="F5">
        <Phone />
        {RINGS.map((ring) => <Ring key={ring.start} {...ring} />)}
      </Stage>
      <Stage id="F6"><Mail /></Stage>
      <Stage id="F7"><Government /></Stage>
      <Stage id="F8"><Talent /></Stage>
      <Trace lines={ONWARD} width={0.05} update={(T) => [ss(69.9, 72, T), 1 - ss(73, 74.5, T)]} />
    </>
  )
}

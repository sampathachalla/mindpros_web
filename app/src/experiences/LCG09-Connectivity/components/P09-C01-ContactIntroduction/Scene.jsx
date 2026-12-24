// P09-C01 · the need finds words: letters leave the keys and gather around the
// Signal, one specialist becomes a team, a network and a city.
import { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { clamp, clock, ease, h1, mix, pop, ss, story } from '../../story/clock'
import { KEY, TOP } from '../../story/keys'
import { Glows, Trace } from '../../world/light'
import { Letter, Part } from '../../world/models'
import { arc, COOL, grow, WARM } from '../../world/shapes'

const HEART = [-3.75, 2.05, 0.126] // where the words gather
const TYPED = [10.5, 10.95, 11.7, 12, 12.25, 12.5, 13.3, 13.5, 13.68, 13.86]
const CLOUD = [...'WENEEDHELPSTARTWITHTHENEED'].map((char, i) => ({ char, at: i < 10 ? TYPED[i] + 0.05 : 12.6 + (i - 10) * 0.09 }))

function orbit(i, T) {
  const k = ss(14.2, 16, T)
  const turn = i * 2.4 + T * (0.35 + 0.9 * k)
  const r = mix(1 + h1(i) * 1.3, 0.75 + 0.35 * (i % 3), k)
  return [
    HEART[0] + Math.cos(turn) * r,
    HEART[1] + mix((h1(i + 9) - 0.5) * 1.5, ((i % 3) - 1) * 0.24, k) + Math.sin(T * 0.9 + i) * 0.05,
    HEART[2] + Math.sin(turn) * r,
  ]
}

function Cloud() {
  const letters = useRef([])
  useFrame(({ camera }) => {
    const { T } = clock
    CLOUD.forEach(({ char, at }, i) => {
      const letter = letters.current[i]
      const x = T - at
      letter.visible = x > 0 && T < 17
      if (!letter.visible) return
      const out = ease(x / 1.8)
      const home = ss(16.1, 16.8, T)
      const p = [KEY[char].x, 0.8, KEY[char].z].map((v, j) => mix(mix(v, orbit(i, T)[j], out), HEART[j], home))
      letter.position.set(p[0], p[1] + Math.sin(clamp(x / 1.8) * Math.PI) * 0.2, p[2])
      letter.quaternion.copy(camera.quaternion)
      letter.scale.setScalar(0.3 + 0.12 * h1(i))
      letter.material.opacity = 0.9 * ss(0, 0.15, x) * (1 - ss(16.2, 16.9, T))
    })
  })
  return CLOUD.map(({ char }, i) => <Letter key={`${char}${i}`} char={char} ref={(el) => { letters.current[i] = el }} />)
}

// The four words in front of the camera: [word, from, to, where it goes].
const WORDS = [
  ['SPECIALIST', 16, 18, [-3.5, 1.35, 0.726]],
  ['DELIVERY TEAM', 19.1, 21.9, [-3.5, 1.4, 0.726]],
  ['AI USE CASE', 22.2, 24.9, [-3.55, 1.2, 0.526]],
  ['INFRASTRUCTURE', 25.4, 28.2, [-8.1, 1.4, 2.72]],
]
const AWAY = 3.2 // distance from the camera

function Word({ index }) {
  const [word, from, to, end] = WORDS[index]
  const letters = useRef([])
  const last = index === 3
  const scale = last ? 0.27 : 0.34
  const wide = [...word].map((c) => (story.letters[c] ?? 0.24) + 0.08)
  const total = wide.reduce((a, b) => a + b, 0)
  const slots = wide.map((w, i) => (wide.slice(0, i).reduce((a, b) => a + b, w / 2) - total / 2) * scale)
  useFrame(({ camera }) => {
    const { T } = clock
    const show = T > from && T < to + 1.8
    const m = camera.matrixWorld.elements // right, up and back of the camera
    letters.current.forEach((letter, i) => {
      if (!letter) return
      letter.visible = show
      if (!show) return
      const start = index === 0 ? HEART : [end[0] + (h1(i * 3 + index) - 0.5) * 4, 1 + h1(i + index) * 1.6, 0.726 + (h1(i * 7 + index) - 0.5) * 3]
      const come = ss(from + i * 0.035, from + 0.55 + i * 0.035, T)
      const go = ss(to - 0.15 + i * 0.03, to + 0.5 + i * 0.03 + (last ? 1 : 0), T)
      const p = start.map((v, j) => {
        const slot = m[12 + j] - m[8 + j] * AWAY + m[4 + j] * 0.62 + m[j] * slots[i]
        return mix(mix(v, slot, come), end[j], go)
      })
      letter.position.set(p[0], p[1] + (last ? Math.sin(go * Math.PI) * 0.8 : 0), p[2])
      letter.quaternion.copy(camera.quaternion)
      letter.scale.setScalar(scale * (1 - go * 0.75))
      letter.material.opacity = come * (1 - ss(0.75, 1, go))
    })
  })
  return [...word].map((char, i) => char !== ' ' && (
    <Letter key={slots[i]} char={char} ref={(el) => { letters.current[i] = el }} />
  ))
}

const PEOPLE = story.people.map((id, i) => ({ key: KEY[id], at: i ? 19.2 + i * 0.22 : 18.15 }))
const FIRST = PEOPLE[0].key

function People() {
  const people = useRef([])
  useFrame(() => {
    const { T } = clock
    PEOPLE.forEach(({ key, at }, i) => {
      const person = people.current[i]
      grow(person, pop(T, at, 22.7, 0.4) * 1.25)
      person.rotation.y = i
        ? Math.atan2(FIRST.x - key.x, FIRST.z - key.z) * ss(19.5, 21, T)
        : -1.1 * ss(19, 19.5, T) * (1 - ss(20, 20.6, T))
    })
  })
  return PEOPLE.map(({ key }, i) => (
    <Part key={key.id} name="person" look={i ? 'cool' : undefined} position={[key.x, TOP, key.z]} ref={(el) => { people.current[i] = el }} />
  ))
}

const { nodes, edges } = story
const TEAM = [[0, 1], [0, 2], [0, 3], [0, 4], [1, 5], [3, 5], [2, 6], [4, 6], [1, 4], [2, 3]].map(([a, b]) => arc(nodes[a], nodes[b], 0.1, 10))
const NETWORK = edges.map(([a, b]) => [nodes[a], nodes[b]])
const nodeTint = (i) => (i % 4 === 1 ? COOL : WARM)
function nodeLight(T, put) {
  if (T < 22 || T > 25.9) return
  nodes.forEach(([x, y, z], i) => {
    const late = h1(i) * 0.9
    put(i, [x, y - ss(25, 25.8, T) * 0.6, z], 0.5 + 0.12 * Math.sin(T * 4 + i), 0.9 * ss(22.2 + late, 22.6 + late, T) * (1 - ss(25.1, 25.8, T)))
  })
}

export default function Introduction() {
  return (
    <>
      <Cloud />
      {WORDS.map(([word], i) => <Word key={word} index={i} />)}
      <People />
      <Trace lines={TEAM} width={0.02} update={(T) => [ss(20.2, 21.4, T), 1 - ss(22.3, 22.8, T)]} />
      <Trace lines={NETWORK} width={0.016} tint={[0.75, 0.55, 0.45]} update={(T) => [ss(22.3, 23.8, T), 1 - ss(25, 25.7, T)]} />
      <Glows count={nodes.length} tint={nodeTint} update={nodeLight} />
    </>
  )
}

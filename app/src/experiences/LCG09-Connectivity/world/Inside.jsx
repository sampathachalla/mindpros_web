// LCG09 · the world inside the keyboard: lines of light on the circuit board, and
// the stage on it where the scene of one key plays.
import { useMemo } from 'react'
import { clamp, h1, ss } from '../story/clock'
import { DIVE } from '../story/keys'
import { Trace } from './light'
import { COOL } from './shapes'

export const BOARD = -0.332 // just above the board
const SIZE = 1.5 // the scenes are modelled for the top of a key

// Two rings of light around [x, z]; circuit lines leave them in all directions.
function draw(x, z, radius) {
  const rings = [radius * 0.7, radius].map((r) => Array.from({ length: 65 }, (_, i) => [x + Math.cos((i / 64) * Math.PI * 2) * r, BOARD, z + Math.sin((i / 64) * Math.PI * 2) * r]))
  const rays = Array.from({ length: 44 }, (_, i) => {
    const a = Math.round((i / 44) * 8) * (Math.PI / 4) // boards only know eight directions
    const start = (i / 44) * Math.PI * 2
    const [x0, z0] = [x + Math.cos(start) * radius, z + Math.sin(start) * radius]
    const one = 0.35 + h1(i + 80) * 1.1
    const b = a + (h1(i + 90) > 0.5 ? 1 : -1) * (Math.PI / 4)
    const two = 0.4 + h1(i + 100) * 1.4
    const p = [x0 + Math.cos(a) * one, z0 + Math.sin(a) * one]
    const q = [p[0] + Math.cos(b) * two, p[1] + Math.sin(b) * two]
    const far = 1.5 + h1(i + 110) * 5
    return [[x0, z0], p, q, [q[0] + Math.cos(a) * far, q[1] + Math.sin(a) * far]].map(([px, pz]) => [clamp(px, -11, 11), BOARD, clamp(pz, -2.9, 3.05)])
  })
  return { rings, warm: rays.filter((_, i) => i % 3 === 0), cool: rays.filter((_, i) => i % 3 !== 0) }
}

export function BoardLight({ x, z, radius, from, to }) {
  const { rings, warm, cool } = useMemo(() => draw(x, z, radius), [x, z, radius])
  const rayLight = (T) => [ss(from, from + 1.8, T), 0.7 * (1 - ss(to, to + 1.2, T))]
  return (
    <>
      <Trace lines={rings} width={0.012} tint={COOL} base={0.9} update={(T) => [ss(from, from + 0.7, T), 1 - ss(to, to + 1, T)]} />
      <Trace lines={warm} width={0.009} update={rayLight} />
      <Trace lines={cool} width={0.009} tint={COOL} update={rayLight} />
    </>
  )
}

// The stage of one key: its children stand on the board, 0 0 0 is its middle.
export function Stage({ id, children }) {
  const { at, stage } = DIVE[id]
  return (
    <>
      <BoardLight x={stage[0]} z={stage[2]} radius={1.05} from={at - 0.1} to={at + 3.3} />
      <group position={stage} scale={SIZE}>{children}</group>
    </>
  )
}
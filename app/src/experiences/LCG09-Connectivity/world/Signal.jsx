// LCG09 · the Signal: one small warm light that carries the need across the keyboard.
import { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { clamp, clock, level, mix, signalAt, ss } from '../story/clock'
import { Glows } from './light'

const TAIL = 14

function shine(T, put) {
  const head = signalAt(T)
  const size = level('size', T)
  if (size < 0.012) return
  put(0, head, size, 1.1)
  if (T < 1.8) return
  for (let i = 1; i <= TAIL; i += 1) {
    const p = signalAt(Math.max(0, T - i * 0.035))
    const moved = clamp((Math.hypot(...p.map((v, j) => v - head[j])) * 3) / Math.max(size, 0.1))
    put(i, p, size * (0.63 - 0.03 * i), moved * 0.35 * (1 - i / TAIL))
  }
}

export default function Signal() {
  const lamp = useRef(null)
  useFrame(() => {
    const { T } = clock
    const at = signalAt(T)
    lamp.current.position.set(...at)
    // Close under the keys the same light would blind, so it is held back there.
    lamp.current.intensity = level('signal', T) * mix(0.8, 3, ss(0.2, 1, at[1]))
  })
  return (
    <>
      <pointLight ref={lamp} color="#ffbd73" distance={7} decay={2} />
      <Glows count={TAIL + 1} update={shine} />
    </>
  )
}

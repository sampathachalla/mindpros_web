// P07-C01 · inside the DGX Spark: through the mesh, past the fins, down to a dark
// board. Scattered flashes find a rhythm and become four paths to four regions.
import { clamp, h1, ss } from '../../../LCG03-Capabilities/story/clock'
import { Line, Trace } from '../../../LCG03-Capabilities/world/light'
import { Lamp, Part, Shot } from '../../../LCG03-Capabilities/world/parts'

const PATHS = [[-6, -2.2], [6, -2.8], [6, 3.0], [-6, 3.2]].map(([x, z]) => [[Math.sign(x) * 0.7, 0.05, Math.sign(z) * 0.7], [Math.sign(x) * 1.6, 0.05, z], [x * 0.62, 0.05, z]])
// Short pieces of track that flash: first anywhere, then together with the paths.
const FLASHES = Array.from({ length: 46 }, (_, i) => {
  const [x, z] = [(h1(i) - 0.5) * 22, (h1(i + 60) - 0.5) * 16]
  const long = 0.5 + h1(i + 120)
  return h1(i + 7) > 0.5 ? [[x, 0.04, z], [x + long, 0.04, z]] : [[x, 0.04, z], [x, 0.04, z + long]]
})
const GROUPS = [0, 1, 2, 3, 4].map((n) => FLASHES.filter((_, i) => i % 5 === n))
const DRESS = [
  ['can', -0.9, -5.5], ['can', -0.4, -5.5], ['can', 0.1, -5.5], ['can', 0.6, -5.5], ['coil', -2.0, 7.0], ['coil', -1.4, 7.0], ['coil', 1.4, 7.0], ['coil', 2.0, 7.0],
  ['chip', 0, 0], ['chip', 10.6, 0], ['chip', -10.6, 0], ['can', 10.8, 3.2], ['can', 10.8, 3.8], ['can', -10.8, 3.2], ['coil', -10.8, -4], ['coil', 10.8, -4], ['coil', 10.8, -4.7], ['can', -10.8, 4.0],
]

export default function Scene() {
  return (
    <Shot id="06" lead={0.2} tail={60}>
      <Part name="board_d" />
      {[9, -9.9].map((z) => <Part key={z} name="mesh" position={[0, 1.6, z]} />)}
      {[-8.8, 8.8].map((x) => <Part key={x} name="mesh" position={[x, 1.6, -9.9]} />)}
      {[-3.4, 3.4].map((x) => <Part key={x} name="fins" position={[x, 0, 8.0]} scale={[0.95, 0.8, 0.6]} />)}
      {[-5.5, 5.5].map((x) => <Part key={x} name="fins" position={[x, 0, -8.6]} scale={[1.6, 1, 0.8]} />)}
      {DRESS.map(([name, x, z]) => <Part key={`${name}${x}${z}`} name={name} position={[x, 0, z]} />)}
      {GROUPS.map((lines, n) => (
        <Trace
          key={lines[0][0][0]}
          lines={lines}
          width={0.07}
          update={(t) => {
            const wild = h1(Math.floor(t * 9) + n * 13) > 0.62 ? 1 : 0.05
            const calm = Math.max(0, Math.sin(t * 3.2 - n * 0.5)) ** 3
            return [1, (wild * (1 - ss(5.2, 6.4, t)) + calm * 0.5 * ss(5.2, 6.4, t)) * (1 - 0.8 * ss(8, 9.4, t))]
          }}
        />
      ))}
      {PATHS.map((line, i) => (
        <group key={line[2][0] + line[2][2]}>
          <Line line={line} from={5.8 + i * 0.35} to={6.9 + i * 0.35} width={0.09} gain={1.1} />
          <Trace lines={[line]} width={0.13} glow={i === 0 ? 3 : 0} update={(t) => { const k = clamp(((t - 7 - i * 0.2) % 2.4) / 1.1); return t < 7 + i * 0.2 || t > 14 ? [0, 0] : [k, 1.3 * (1 - ss(0.9, 1, k)), Math.max(0, k - 0.3)] }} />
          <Lamp position={[line[2][0], 0, line[2][2] + 0.4]} scale={1.8} on={(t) => ss(6.9 + i * 0.35, 7.1 + i * 0.35, t)} />
        </group>
      ))}
    </Shot>
  )
}

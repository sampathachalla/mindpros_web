// P05-C02 · the 3D part: Texas in machined blocks on its plaza.
import { useLayoutEffect, useMemo, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { Sparkles } from '@react-three/drei'
import { clock, mix, rng, ss, story } from '../../story/clock'
import { During, LightPart } from '../../world/Light'
import { Part, useModel } from '../../world/models'

const [TX, TY, TZ] = story.tex
const STEP = 0.4

function inside(x, y) {
  const outline = story.texas
  let hit = false
  for (let i = 0, j = outline.length - 1; i < outline.length; j = i, i += 1) {
    const [a, b] = outline[i]
    const [d, e] = outline[j]
    if (b > y !== e > y && x < ((d - a) * (y - b)) / (e - b) + a) hit = !hit
  }
  return hit
}

// Where every block starts on the floor, where it belongs, and its own timing.
function layOut() {
  const random = rng(77)
  const blocks = []
  for (let x = -7; x < 7; x += STEP) {
    for (let y = -7; y < 7; y += STEP) {
      if (inside(x, y)) {
        const angle = random() * 2 * Math.PI
        const reach = 4 + random() * 13
        const [u, v, w] = [random(), random(), random()]
        const out = [x, y, 0.6 * (v - 0.5)]
        const length = Math.hypot(...out) || 1
        blocks.push({
          home: [TX + x, TY + y, TZ],
          floor: [TX + Math.cos(angle) * reach, 0.1, TZ + Math.sin(angle) * reach],
          out: out.map((c) => c / length),
          u,
          v,
          depth: 0.3 + w * w * 1.1,
        })
      }
    }
  }
  return blocks
}

function Texas() {
  const { nodes } = useModel('world')
  const blocks = useMemo(() => layOut(), [])
  const mesh = useRef(null)
  const place = useRef(null)
  const material = useRef(null)

  useLayoutEffect(() => {
    const colour = material.current.color.clone()
    blocks.forEach(({ v }, i) => {
      const light = 0.12 + 0.9 * v ** 3
      mesh.current.setColorAt(i, colour.setRGB(0.32 * light + 0.05, 0.62 * light + 0.07, light + 0.1))
    })
    mesh.current.instanceColor.needsUpdate = true
  }, [blocks])

  useFrame(() => {
    const { t } = clock
    if (t < 14.5 || t > 25.2) return
    const built = ss(17.2, 20, t)
    const burst = ss(22.7, 23.9, t) ** 2
    const p = place.current
    blocks.forEach(({ home, floor, out, u, v, depth }, i) => {
      const k = ss(u * 0.6, u * 0.6 + 0.4, built)
      const lift = Math.sin(k * Math.PI)
      const size = mix(0.16, 0.36, k) * (1 - 0.75 * Math.sqrt(burst))
      p.position.set(
        mix(floor[0], home[0], k) + lift * (v - 0.5) * 8 + out[0] * burst * (14 + 12 * v),
        mix(floor[1], home[1], k) + lift * 2 + out[1] * burst * (14 + 12 * v),
        mix(floor[2], home[2], k) + lift * (u - 0.5) * 8 + out[2] * burst * (14 + 12 * v) + burst * (u - 0.5) * 20,
      )
      p.rotation.set((1 - k) * v * 3 + burst * v * 4, (1 - k) * u * 3 + burst * u * 4, 0)
      p.scale.set(size, size, mix(size, depth, k) * (1 - 0.6 * burst))
      p.updateMatrix()
      mesh.current.setMatrixAt(i, p.matrix)
    })
    mesh.current.instanceMatrix.needsUpdate = true
  })

  return (
    <>
      <group ref={place} visible={false} />
      <instancedMesh ref={mesh} args={[nodes.k_block.geometry, undefined, blocks.length]} frustumCulled={false}>
        <meshStandardMaterial ref={material} roughness={0.34} metalness={0.55} />
      </instancedMesh>
    </>
  )
}

export default function Scene() {
  return (
    <During from={14.5} to={25.2}>
      <Texas />
      <LightPart
        name="texas_border"
        uGold={1}
        uFlow={0}
        uFlat={1}
        update={(m, t) => {
          m.uReveal = 9
          m.uHead = ss(18.4, 20.4, t) * 1.01
          m.uGain = 1.5 * (1 - ss(22.6, 23.1, t))
        }}
      />
      <group position={[TX, 0, TZ]}>
        <Part name="k_plaza" surface="slab" />
        <Part name="k_plaza_line" surface="rim" />
        <Part name="k_plaza_gold" surface="gold" />
      </group>
      <pointLight color="#7cc0ff" intensity={420} distance={40} decay={2} position={[TX - 6, 14, TZ + 12]} />
      <Sparkles count={140} scale={[44, 18, 30]} position={[TX, 9, TZ]} size={22} speed={0.25} opacity={0.4} color="#9fd8ff" />
    </During>
  )
}

// LCG07 · the government district: a machined miniature on polished black. The
// same city is the picture on the vertical monitor, the Introduction and,
// standing on the operations table, the Delivery scene.
import { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { Grid, Sparkles } from '@react-three/drei'
import { clock, CUT, mix, ss, story } from '../story/clock'
import { During, LightPart } from './Light'
import { Part } from './models'

const [plotX, plotZ, plotHalf] = story.plot
const delivery = (t) => t >= CUT.table

// The gold wave that spreads from the finished project over the whole city.
const waveAt = (t) => (delivery(t) ? ss(40.2, 43.2, t) * 150 : 0)
const litAt = (t) => (delivery(t) ? mix(0.35, 1, ss(40.3, 43, t)) : 0.95)
const cityLight = (gain) => (m, t) => {
  m.uWave = waveAt(t)
  m.uGain = gain * litAt(t)
}

function Buildings() {
  return (
    <>
      <Part name="city_glass" surface="glass" />
      <Part name="city_graphite" surface="graphite" />
      <Part name="city_silver" surface="silver" />
      <Part name="city_slab" surface="slab" />
      <Part name="city_rim" surface="rim" />
      <LightPart name="city_windows" uFlat={1} uFlow={0} update={cityLight(1.5)} />
    </>
  )
}

function Ground() {
  const disc = useRef(null)
  useFrame(() => {
    const { t } = clock
    // On the table the floor ends at its rim; it grows again as the table leaves.
    const r = delivery(t) ? mix(63.2, 400, ss(41.2, 43, t)) : 400
    disc.current?.scale.set(r, r, 1)
  })
  return (
    <>
      <mesh ref={disc} rotation-x={-Math.PI / 2} renderOrder={1}>
        <circleGeometry args={[1, 128]} />
        <meshStandardMaterial color="#04070c" roughness={0.38} metalness={0.7} transparent opacity={0.87} />
      </mesh>
      <Grid
        args={[88, 88]}
        position={[0, 0.02, 0]}
        cellSize={1}
        cellThickness={0.5}
        cellColor="#0b1622"
        sectionSize={8}
        sectionThickness={0.7}
        sectionColor="#10283c"
        fadeDistance={150}
        fadeStrength={1.5}
      />
    </>
  )
}

// The empty plot: a dark well with a thin gold edge, always in sight.
function Plot() {
  return (
    <>
      <mesh rotation-x={-Math.PI / 2} position={[plotX, 0.04, plotZ]} renderOrder={2}>
        <planeGeometry args={[plotHalf * 2 - 0.4, plotHalf * 2 - 0.4]} />
        <meshBasicMaterial color="#010203" />
      </mesh>
      <LightPart
        name="plot_edge"
        uGold={1}
        update={(m, t) => { m.uGain = delivery(t) ? 1.6 * (1 - 0.6 * ss(39, 40, t)) : 0.9 + 1.4 * ss(10.6, 11.4, t) * (1 - ss(12.6, 14, t)) }}
      />
    </>
  )
}

export default function City() {
  const group = useRef(null)
  useFrame(() => {
    if (group.current) group.current.visible = clock.t < 18 || delivery(clock.t)
  })
  return (
    <group ref={group}>
      <Buildings />
      <group scale={[1, -1, 1]}><Buildings /></group>
      <Ground />
      <Plot />
      <LightPart name="city_streets" update={cityLight(0.85)} />
      <During from={0} to={100}>
        <Sparkles count={260} scale={[104, 20, 104]} position={[0, 11, 0]} size={26} speed={0.25} opacity={0.35} color="#9fd8ff" />
      </During>
    </group>
  )
}

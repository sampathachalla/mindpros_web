// LCG07 · the government district: glass, stone, concrete and brick
// buildings round a civic hall (build_buildings.py). The same city is the picture on the vertical monitor, the Introduction and,
// standing on the operations table, the Delivery scene.
import { useMemo, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { Sparkles } from '@react-three/drei'
import { clock, CUT, mix, ss, story } from '../story/clock'
import details from '../story/details.json'
import Details from './Details'
import { During, LightPart } from './Light'
import Logo from './Logo'
import { useSurfaceTextures } from './materials'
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

// mirror: the copy under the wet streets, without the fine parts.
const PLAIN = new Set(['trim', 'roof', 'shop'])
function Buildings({ mirror = false }) {
  const cast = mirror ? { castShadow: false, receiveShadow: false } : {}
  return (
    <>
      {details.city.filter(([, surface]) => !mirror || !PLAIN.has(surface)).map(([name, surface]) => (
        <Part key={name} name={name} surface={surface} {...cast} />
      ))}
      <Part name="hall_silver" surface="silver" {...cast} />
      <Part name="hall_graphite" surface="graphite" {...cast} />
      <Part name="hall_rim" surface="rim" />
      <LightPart name="city_windows" uFlat={1} uRoom={1} uFlow={0} update={cityLight(2.7)} />
    </>
  )
}

const RADIUS = 62.8 // the drawn ground, as in build_detail.py

// Wet asphalt, pavements and crossings, with pools of light under the lamps,
// and dark water around the district.
function Ground() {
  const water = useRef(null)
  const t = useSurfaceTextures()
  const [asphalt, waves] = useMemo(() => [40, 260].map((n) => {
    const texture = t.stone_normal.clone()
    texture.repeat.set(n, n)
    return texture
  }), [t.stone_normal])
  useFrame((state) => {
    waves.offset.y = (state.clock.elapsedTime * 0.03) % 1
    // On the table the ground ends at its rim; the water comes back as the table leaves.
    if (water.current) water.current.opacity = delivery(clock.t) ? ss(41.4, 43.2, clock.t) : 1
  })
  return (
    <>
      <mesh rotation-x={-Math.PI / 2} position-y={0.012} renderOrder={1} receiveShadow>
        <circleGeometry args={[RADIUS, 128]} />
        <meshStandardMaterial map={t.ground} lightMap={t.ground_pool} lightMapIntensity={6} roughnessMap={t.ground_rough} metalness={0} normalMap={asphalt} normalScale={0.25} transparent opacity={0.86} />
      </mesh>
      <mesh rotation-x={-Math.PI / 2} position-y={-0.01} renderOrder={1}>
        <ringGeometry args={[RADIUS - 0.1, 420, 128]} />
        <meshStandardMaterial ref={water} color="#050c16" roughness={0.16} metalness={0.35} normalMap={waves} normalScale={0.5} transparent />
      </mesh>
    </>
  )
}

// Dusk over the district: city glow, thin cloud and far towers.
function Sky() {
  const t = useSurfaceTextures()
  return (
    <mesh rotation-y={-Math.PI / 2} renderOrder={-1}>
      <sphereGeometry args={[480, 48, 24]} />
      <meshBasicMaterial map={t.sky} side={1} fog={false} depthWrite={false} />
    </mesh>
  )
}

// The empty plot: levelled ground with a thin gold edge, always in sight.
function Plot() {
  const t = useSurfaceTextures()
  return (
    <>
      <mesh rotation-x={-Math.PI / 2} position={[plotX, 0.04, plotZ]} renderOrder={2} receiveShadow>
        <planeGeometry args={[plotHalf * 2 - 0.4, plotHalf * 2 - 0.4]} />
        <meshStandardMaterial color="#3a4048" roughness={0.95} roughnessMap={t.stone_rough} normalMap={t.stone_normal} />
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
      <group scale={[1, -1, 1]}><Buildings mirror /></group>
      <Details />
      <Sky />
      <Ground />
      <Plot />
      <Logo />
      <LightPart name="city_streets" update={cityLight(0.6)} />
      <During from={0} to={100}>
        <Sparkles count={260} scale={[104, 20, 104]} position={[0, 11, 0]} size={26} speed={0.25} opacity={0.35} color="#9fd8ff" />
      </During>
    </group>
  )
}

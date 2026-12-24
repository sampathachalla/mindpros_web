// LCG07 · the vertical monitor (DSP-002, Sculta and Blender) on the desk. Its
// screen shows the live city. Beside it, only as background and with its own
// dashboard on, stands the main monitor of LCG05 with the webcam on top.
import { useLayoutEffect, useMemo, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { useTexture } from '@react-three/drei'
import { clock, CUT, ss } from '../story/clock'
import { DESK_Y } from './director'
import { useModel } from './models'

const YAW = 0.32 // the vertical monitor is turned towards the chair
const SLATS = 90
const DASHBOARD = `${import.meta.env.BASE_URL}cinematic/phase00/screens/main.webp`

// The approved desk's materials come with the models. Two did not survive the
// export: clear glass, and the dark violet coating on the lens.
const clear = <meshPhysicalMaterial color="#ffffff" roughness={0.04} metalness={0} transparent opacity={0.03} depthWrite={false} />
const coating = <meshPhysicalMaterial color="#06050c" roughness={0.22} metalness={0} specularIntensity={0.35} specularColor="#8a7cff" />

function Model({ name, skip }) {
  const { nodes } = useModel(name)
  const meshes = useMemo(() => Object.values(nodes).filter((n) => n.isMesh && !skip.test(n.name)), [nodes, skip])
  return meshes.map((n) => (
    /Glass/.test(n.material.name)
      ? <mesh key={n.uuid} geometry={n.geometry}>{clear}</mesh>
      : /Coating/.test(n.material.name)
        ? <mesh key={n.uuid} geometry={n.geometry}>{coating}</mesh>
        : <mesh key={n.uuid} geometry={n.geometry} material={n.material} />
  ))
}

const NOT_GLASS = /MP_Mon_Glass/
const NOT_LIVE = /main_screen|cam_indicator/

function setUp(texture) {
  texture.flipY = false // the screen's own texture coordinates come from the GLB
  texture.colorSpace = 'srgb'
}

function MainMonitor() {
  const { nodes } = useModel('desk')
  const dashboard = useTexture(DASHBOARD, setUp)
  const light = useRef(null)
  useFrame(() => {
    const on = ss(49.4, 50.6, clock.t)
    light.current?.color.setRGB(0.05 + 5 * on, 0.05 + 2.7 * on, 0.05 + 0.75 * on)
  })
  return (
    <>
      <Model name="desk" skip={NOT_LIVE} />
      <mesh geometry={nodes.main_screen.geometry}><meshBasicMaterial map={dashboard} color={[1.5, 1.5, 1.5]} fog={false} /></mesh>
      <mesh geometry={nodes.cam_indicator.geometry}><meshBasicMaterial ref={light} fog={false} /></mesh>
    </>
  )
}

// The dark slat wall and the desk top behind the monitors.
function Room() {
  const slats = useRef(null)
  const place = useRef(null)
  useLayoutEffect(() => {
    for (let i = 0; i < SLATS; i += 1) {
      place.current.position.set((i - SLATS / 2) * 0.034, 0.35, -0.27)
      place.current.updateMatrix()
      slats.current.setMatrixAt(i, place.current.matrix)
    }
    slats.current.instanceMatrix.needsUpdate = true
  }, [])
  return (
    <group rotation-y={-YAW}>
      <group ref={place} visible={false} />
      <instancedMesh ref={slats} args={[undefined, undefined, SLATS]} frustumCulled={false}>
        <boxGeometry args={[0.022, 1.9, 0.02]} />
        <meshStandardMaterial color="#1b1c1f" roughness={0.6} metalness={0.2} />
      </instancedMesh>
      <mesh position={[0, 0.35, -0.285]}>
        <planeGeometry args={[4, 2]} />
        <meshStandardMaterial color="#050608" roughness={0.9} />
      </mesh>
      <mesh position={[0, -0.42, 0.2]} rotation-x={-Math.PI / 2}>
        <planeGeometry args={[4, 1]} />
        <meshStandardMaterial color="#0b0d11" roughness={0.35} metalness={0.4} />
      </mesh>
    </group>
  )
}

export default function Desk({ ref, picture }) {
  const screen = useRef(null)
  const glass = useRef(null)
  useFrame(() => {
    const { t, T } = clock
    // The picture arrives whole and only then shows its pixels again.
    if (screen.current) screen.current.uPixels = t >= CUT.desk ? ss(CUT.desk, CUT.desk + 0.7, t) : 1
    if (glass.current) glass.current.opacity = 0.1 * (t < 20 ? 1 - ss(3, 5, T) : ss(45, 47, t))
  })
  return (
    <group ref={ref} position-y={DESK_Y}>
      <group position-z={-0.0142}><Model name="monitor" skip={NOT_GLASS} /></group>
      <mesh>
        <planeGeometry args={[0.39375, 0.7]} />
        <screenMaterial ref={screen} uMap={picture} />
      </mesh>
      <mesh position-z={0.001}>
        <planeGeometry args={[0.394, 0.7]} />
        <meshStandardMaterial ref={glass} color="#0a0d12" roughness={0.08} metalness={0.9} transparent opacity={0.1} depthWrite={false} />
      </mesh>
      <MainMonitor />
      <Room />
      <pointLight color="#dbe9ff" intensity={1.6} distance={3} position={[-0.5, 0.7, 0.9]} />
      <pointLight color="#fff4e6" intensity={1.8} distance={3} position={[0.9, 0.8, 1]} />
    </group>
  )
}

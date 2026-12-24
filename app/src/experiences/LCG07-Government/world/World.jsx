// LCG07 · the live 3D world behind the text: one canvas for the whole group.
// Order in every frame: the camera and the parts take their places from the
// clocks, the city is drawn once for the vertical monitor's screen, then the
// visitor's own view is drawn. Loaded lazily by GovernmentStage.
import { Suspense, useLayoutEffect, useRef } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { Environment, Lightformer, PerspectiveCamera, useFBO } from '@react-three/drei'
import { Bloom, DepthOfField, EffectComposer, SMAA, ToneMapping, Vignette } from '@react-three/postprocessing'
import { ToneMappingMode } from 'postprocessing'
import { clock, rng, story } from '../story/clock'
import City from './City'
import Desk from './Desk'
import { PIXEL_PITCH, pixelFieldPosition, viewAt } from './director'
import { GoldLight } from './Light'
import Introduction from '../components/P05-C01-GovernmentIntroduction/Scene'
import Contract from '../components/P05-C02-FeaturedContract/Scene'
import Credentials from '../components/P05-C03-ProcurementCredentials/Scene'
import Delivery from '../components/P05-C04-GovernmentDeliveryProcess/Scene'

const BG = '#020409'
const MIPMAPS = 1008 // three's LinearMipmapLinearFilter, for clean pixels at any distance
const [COLS, ROWS] = [69, 41]

// Glowing three-part pixels between the monitor's glass and the city.
function PixelField({ ref, picture }) {
  const blocks = useRef(null)
  const place = useRef(null)
  useLayoutEffect(() => {
    const random = rng(9)
    let i = 0
    for (let x = 0; x < COLS; x += 1) {
      for (let y = 0; y < ROWS; y += 1) {
        const depth = 1.2 + random() * 2.6
        for (let part = -1; part <= 1; part += 1) {
          place.current.position.set((x - (COLS - 1) / 2 + part * 0.31) * PIXEL_PITCH, (y - (ROWS - 1) / 2) * PIXEL_PITCH, -depth / 2)
          place.current.scale.set(0.26 * PIXEL_PITCH, 0.8 * PIXEL_PITCH, depth)
          place.current.updateMatrix()
          blocks.current.setMatrixAt(i, place.current.matrix)
          i += 1
        }
      }
    }
    blocks.current.instanceMatrix.needsUpdate = true
  }, [])
  return (
    <group ref={ref} position={pixelFieldPosition}>
      <group ref={place} visible={false} />
      <instancedMesh ref={blocks} args={[undefined, undefined, COLS * ROWS * 3]} frustumCulled={false}>
        <boxGeometry />
        <pixelMaterial uMap={picture} uPitch={PIXEL_PITCH} side={2} />
      </instancedMesh>
    </group>
  )
}

function Director({ dof, onReady }) {
  const { size } = useThree()
  const world = useRef(null)
  const desk = useRef(null)
  const field = useRef(null)
  const wall = useRef(null)
  const shown = useRef('')
  const drawn = useRef(0)
  const picture = useFBO(720, 1280, { samples: 4, generateMipmaps: true, minFilter: MIPMAPS })

  useLayoutEffect(() => {
    wall.current.lookAt(...story.wall.look)
    wall.current.updateMatrixWorld()
    field.current.quaternion.copy(wall.current.quaternion)
  }, [])

  useFrame(({ camera }) => {
    const v = viewAt(clock.T, clock.t, size.width / size.height)
    shown.current = v.view
    camera.position.set(...v.pos)
    camera.lookAt(...v.look)
    camera.fov = v.fov
    camera.near = v.near
    camera.far = v.far
    camera.updateProjectionMatrix()
    camera.updateMatrixWorld()
    if (dof.current) {
      dof.current.mainCamera = camera // near and far change with the view
      dof.current.target?.set(...v.look)
      dof.current.bokehScale = v.view === 'pixels' ? 0 : 2.2
    }
  }, -1)

  // After the parts have moved, before the visitor's view is drawn.
  useFrame(({ gl, scene }) => {
    const { current: view } = shown
    desk.current.visible = false
    field.current.visible = false
    world.current.visible = true
    if (view !== 'world') {
      gl.setRenderTarget(picture)
      gl.render(scene, wall.current)
      gl.setRenderTarget(null)
    }
    desk.current.visible = view === 'desk'
    field.current.visible = view === 'pixels'
    world.current.visible = view !== 'desk'
    // Ready once pictures have really been drawn, not only loaded.
    drawn.current += 1
    if (drawn.current === 4) onReady()
  }, 0.5)

  return (
    <>
      <PerspectiveCamera ref={wall} manual aspect={9 / 16} fov={story.wall.fov} near={1} far={700} position={story.wall.pos} />
      <group ref={world}>
        <City />
        <GoldLight />
        <Introduction />
        <Contract />
        <Credentials />
        <Delivery />
      </group>
      <PixelField ref={field} picture={picture.texture} />
      <Desk ref={desk} picture={picture.texture} />
    </>
  )
}

// Studio softboxes for the reflections in metal and glass (no download).
function Studio() {
  return (
    <Environment resolution={256} frames={1} environmentIntensity={1.15}>
      <Lightformer form="rect" intensity={1.6} color="#cfe4ff" position={[0, 6, 2]} rotation={[Math.PI / 2, 0, 0]} scale={[9, 3, 1]} />
      <Lightformer form="rect" intensity={3} color="#8fc6ff" position={[-6, 2.5, 1]} rotation={[0, Math.PI / 2, 0]} scale={[1, 5, 1]} />
      <Lightformer form="rect" intensity={1.6} color="#e8f1ff" position={[6, 3, 2]} rotation={[0, -Math.PI / 2, 0]} scale={[0.6, 5, 1]} />
      <Lightformer form="rect" intensity={0.7} color="#4f8fd0" position={[0, 1.5, -6]} scale={[12, 1.2, 1]} />
    </Environment>
  )
}

export default function World({ active, light, onReady }) {
  const dof = useRef(null)
  return (
    <Canvas
      frameloop={active ? 'always' : 'never'}
      dpr={light ? 1 : [1, 1.5]}
      gl={{ antialias: false, powerPreference: 'high-performance' }}
      camera={{ fov: story.desk.fov, near: 0.004, far: 700, position: [0, 1000, 1.4] }}
    >
      <color attach="background" args={[BG]} />
      <fogExp2 attach="fog" args={[BG, 0.0085]} />
      <Studio />
      <hemisphereLight args={['#8fb4e6', '#0a1420', 1.3]} />
      <directionalLight color="#a9ccff" intensity={3} position={[-50, 75, 60]} />
      <Suspense fallback={null}>
        <Director dof={dof} onReady={onReady} />
      </Suspense>
      <EffectComposer multisampling={0}>
        {light ? null : <DepthOfField ref={dof} target={[0, 1000, 0]} worldFocusRange={26} bokehScale={2.2} />}
        <Bloom mipmapBlur luminanceThreshold={0.6} luminanceSmoothing={0.35} intensity={0.75} />
        <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
        <Vignette offset={0.3} darkness={0.55} />
        <SMAA />
      </EffectComposer>
    </Canvas>
  )
}

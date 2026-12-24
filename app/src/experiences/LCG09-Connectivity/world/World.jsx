// LCG09 · the live 3D world behind the text: one canvas for the whole group.
// Everything takes its place from the clock. Loaded lazily by ConnectivityStage.
import { Suspense, useRef } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { Environment, Lightformer } from '@react-three/drei'
import { Bloom, DepthOfField, EffectComposer, N8AO, SMAA, ToneMapping, Vignette } from '@react-three/postprocessing'
import { ToneMappingMode } from 'postprocessing'
import { cameraAt, clock, level, mix, pop, ss } from '../story/clock'
import { KEY } from '../story/keys'
import Introduction from '../components/P09-C01-ContactIntroduction/Scene'
import Presence from '../components/P09-C05-GlobalPresence/Scene'
import Channels from '../components/P09-C02-ContactChannels/Scene'
import Guidance from '../components/P09-C03-InquiryGuidance/Scene'
import ContactForm from '../components/P09-C04-ContactForm/Scene'
import Keyboard from './Keyboard'
import Signal from './Signal'

const RAD = Math.PI / 180
const WIDE = 1.7 // narrower pictures open the view instead of cutting the sides

// A soft light over the subject of the scene: [x, y, z, strength].
function subject(T) {
  if (T > 16 && T < 29) return [-5.25, 3.2, 2.93, 0.9 * pop(T, 16.5, 29)]
  if (T > 33.5 && T < 49) return [-8.85, 1.5, 3.42, 0.3 * pop(T, 33.6, 49)]
  if (T > 52 && T < 71) return [mix(KEY.F5.x, KEY.F8.x, ss(56, 65, T)) - 0.9, 2.5, -1.2, pop(T, 52.4, 71)]
  if (T > 74 && T < 90.5) {
    const i = Math.min(3, Math.max(0, Math.floor((T - 74.2) / 4)))
    const key = KEY[['UP', 'LEFT', 'RIGHT', 'DOWN'][i]]
    return [key.x - 0.9, 2.6, key.z + 1.2, 1.3 * pop(T, 74.2, 90.4)]
  }
  if (T > 97 && T < 118) return [0.95, 2.8, 3.13, 1.1 * pop(T, 97, 118)]
  return [0, 3, 0, 0]
}

function Director({ dof, onReady }) {
  const sky = useRef(null)
  const key = useRef(null)
  const lamp = useRef(null)
  const drawn = useRef(0)
  useFrame(({ camera, scene, size }) => {
    const { T } = clock
    const [x, y, z, tx, ty, tz, aperture, fov] = cameraAt(T)
    const far = Math.hypot(x - tx, y - ty, z - tz)
    // The hand that holds the camera.
    const sway = (a, b) => (Math.sin(T * a) + Math.sin(T * a * 1.7 + b)) * 0.006 * Math.min(1, far / 3)
    camera.position.set(x + sway(0.7, 1), y + sway(0.9, 2), z)
    camera.lookAt(tx, ty, tz)
    const open = Math.min(2.4, Math.max(1, (WIDE * size.height) / size.width))
    camera.fov = (2 * Math.atan(Math.tan((fov / 2) * RAD) * open)) / RAD
    camera.updateProjectionMatrix()
    camera.updateMatrixWorld()
    if (dof.current) {
      dof.current.target?.set(tx, ty, tz)
      dof.current.bokehScale = aperture * 1.2
      dof.current.cocMaterial.worldFocusRange = Math.max(0.5, far * 0.55)
    }
    const room = level('room', T)
    sky.current.intensity = 0.55 * room
    key.current.intensity = 0.9 * room
    scene.environmentIntensity = 0.55 * room
    const [lx, ly, lz, strength] = subject(T)
    lamp.current.position.set(lx, ly, lz)
    lamp.current.intensity = 8 * strength
    // Ready once pictures have really been drawn, not only loaded.
    drawn.current += 1
    if (drawn.current === 5) onReady()
  }, -1)
  return (
    <>
      <hemisphereLight ref={sky} args={['#9db8e0', '#0b1220', 0]} />
      <directionalLight ref={key} color="#bcd2ff" position={[-9, 14, -7]} intensity={0} />
      <pointLight ref={lamp} color="#d6e4ff" distance={9} decay={2} intensity={0} />
    </>
  )
}

export default function World({ active, light, onReady }) {
  const dof = useRef(null)
  return (
    <Canvas
      frameloop={active ? 'always' : 'never'}
      dpr={light ? 1 : [1, 1.5]}
      gl={{ antialias: false, powerPreference: 'high-performance' }}
      camera={{ fov: 30, near: 0.03, far: 80 }}
    >
      <color attach="background" args={['#010203']} />
      <Suspense fallback={null}>
        <Environment resolution={256} frames={1} environmentIntensity={0}>
          <Lightformer form="rect" intensity={2.2} color="#cfe0ff" position={[0, 7, -3]} rotation={[Math.PI / 2, 0, 0]} scale={[10, 3, 1]} />
          <Lightformer form="rect" intensity={2.4} color="#86b4ff" position={[-7, 2.5, 0]} rotation={[0, Math.PI / 2, 0]} scale={[6, 2, 1]} />
          <Lightformer form="rect" intensity={1.2} color="#dfe9ff" position={[7, 3, -2]} rotation={[0, -Math.PI / 2, 0]} scale={[5, 1, 1]} />
        </Environment>
        <Director dof={dof} onReady={onReady} />
        <Keyboard />
        <Signal />
        <Introduction />
        <Presence />
        <Channels />
        <Guidance />
        <ContactForm />
      </Suspense>
      <EffectComposer multisampling={0}>
        {light ? null : <N8AO halfRes quality="performance" aoRadius={0.45} distanceFalloff={0.5} intensity={2.4} color="#010203" />}
        {light ? null : <DepthOfField ref={dof} target={[0, 0, 0]} worldFocusRange={2} bokehScale={2} />}
        <Bloom mipmapBlur luminanceThreshold={0.65} luminanceSmoothing={0.35} intensity={0.8} />
        <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
        <Vignette offset={0.3} darkness={0.6} />
        <SMAA />
      </EffectComposer>
    </Canvas>
  )
}

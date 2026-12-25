// LCG03 + LCG04 · the live 3D world behind the text: one canvas for both groups.
// Everything takes its place from the clock. Loaded lazily by InteriorStage.
import { Suspense, useLayoutEffect, useRef } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { Environment, Lightformer } from '@react-three/drei'
import { Bloom, DepthOfField, EffectComposer, N8AO, SMAA, ToneMapping, Vignette } from '@react-three/postprocessing'
import { ToneMappingMode } from 'postprocessing'
import { clock, setAt, veilAt } from '../story/clock'
import { placeChoices } from '../ui/choices'
import SixCapabilities from '../components/P03-C02-SixCoreCapabilities/Scene'
import StaffingIntroduction from '../components/P10-C01-StaffingIntroduction/Scene'
import StaffingModels from '../components/P10-C02-StaffingModels/Scene'
import StaffingProcess from '../components/P10-C03-StaffingDeliveryProcess/Scene'
import Insights from '../../LCG04-Intelligence/components/P07-C01-InsightsIntroduction/Scene'
import Perspectives from '../../LCG04-Intelligence/components/P07-C02-TechnologyPerspectives/Scene'
import AIIntroduction from '../../LCG04-Intelligence/components/P11-C01-AIServicesIntroduction/Scene'
import AIUseCases from '../../LCG04-Intelligence/components/P11-C02-AIUseCases/Scene'
import AIProcess from '../../LCG04-Intelligence/components/P11-C03-AIDeliveryProcess/Scene'
import { aim, MOOD } from './camera'
import Desk from './Desk'
import { pulseLight } from './light'
import { Case, Hall, Place } from './places'

function Director({ dof, light, onReady }) {
  const sky = useRef(null)
  const main = useRef(null)
  const goal = useRef(null)
  const rim = useRef(null)
  const beam = useRef(null)
  const fog = useRef(null)
  const drawn = useRef(0)
  useLayoutEffect(() => {
    main.current.target = goal.current
    rim.current.target = goal.current
    pulseLight.ref = beam.current
    return () => { pulseLight.ref = null }
  }, [])
  useFrame(({ camera, scene, size }) => {
    const { T } = clock
    const { far, blur, target } = aim(camera, size, T, light)
    const mood = MOOD[setAt(T).set]
    const seen = 1 - veilAt(T)
    const away = Math.max(far * 1.5, 1.5)
    const from = (way) => way.map((v, i) => target[i] + v * away)
    goal.current.position.set(...target)
    main.current.position.set(...from(mood.key[0]))
    main.current.intensity = mood.key[1] * away * away * seen
    main.current.color.set(mood.key[2])
    rim.current.position.set(...from(mood.rim[0]))
    rim.current.intensity = mood.rim[1] * seen
    rim.current.color.set(mood.rim[2])
    sky.current.intensity = mood.sky * seen
    scene.environmentIntensity = mood.env * (0.15 + 0.85 * seen)
    fog.current.color.set(mood.fog[0])
    fog.current.near = far * mood.fog[1]
    fog.current.far = far * mood.fog[2] + 4
    // The brightest pulse of this frame takes the travelling light (light.jsx).
    beam.current.intensity = 0
    pulseLight.strength = 0
    if (dof.current) {
      dof.current.target?.set(...target)
      dof.current.bokehScale = blur * 1.5
      dof.current.cocMaterial.worldFocusRange = far * 0.62
    }
    placeChoices(T, camera, size)
    // Ready once pictures have really been drawn, not only loaded.
    drawn.current += 1
    if (drawn.current === 5) onReady()
  }, -1)
  return (
    <>
      <fog ref={fog} attach="fog" args={['#030405', 5, 30]} />
      <object3D ref={goal} />
      <hemisphereLight ref={sky} args={['#cfe0ff', '#14100c', 0]} />
      <spotLight ref={main} angle={0.5} penumbra={0.75} decay={2} intensity={0} castShadow={!light} shadow-mapSize={[2048, 2048]} shadow-bias={-0.0004} shadow-normalBias={0.02} shadow-radius={5} />
      <directionalLight ref={rim} intensity={0} />
      <pointLight ref={beam} distance={7} decay={1.6} intensity={0} />
    </>
  )
}

export default function World({ active, light, onReady }) {
  const dof = useRef(null)
  return (
    <Canvas
      shadows={!light}
      frameloop={active ? 'always' : 'never'}
      dpr={light ? 1 : [1, 1.5]}
      gl={{ antialias: false, powerPreference: 'high-performance' }}
      camera={{ fov: 28, near: 0.03, far: 90 }}
    >
      <color attach="background" args={['#020304']} />
      <Suspense fallback={null}>
        {/* a product studio: one long soft box, two strips, a warm kicker, and black in between */}
        <Environment resolution={256} frames={1}>
          <Lightformer form="rect" intensity={3.2} color="#ffffff" position={[-1, 6, 2]} rotation={[Math.PI / 2, 0, 0.3]} scale={[9, 2.4, 1]} />
          <Lightformer form="rect" intensity={2.6} color="#dbe8ff" position={[-7, 2.4, 1]} rotation={[0, Math.PI / 2, 0]} scale={[7, 0.9, 1]} />
          <Lightformer form="rect" intensity={2.2} color="#ffe2c2" position={[7, 1.8, 2]} rotation={[0, -Math.PI / 2, 0]} scale={[5, 0.6, 1]} />
          <Lightformer form="rect" intensity={1.6} color="#a9ccff" position={[2, 3, -7]} scale={[10, 0.7, 1]} />
          <Lightformer form="rect" intensity={0.25} color="#8fa6c4" position={[0, 2, 8]} rotation={[0, Math.PI, 0]} scale={[14, 5, 1]} />
        </Environment>
        <Director dof={dof} light={light} onReady={onReady} />
        <Desk />
        <Place set="codex"><Case /><SixCapabilities /></Place>
        <Place set="work"><Hall /><StaffingIntroduction /><StaffingModels /><StaffingProcess /><AIIntroduction /><AIUseCases /><AIProcess /></Place>
        <Place set="dgx"><Insights /><Perspectives /></Place>
      </Suspense>
      <EffectComposer multisampling={0}>
        {light ? null : <N8AO halfRes quality="performance" aoRadius={0.5} distanceFalloff={0.6} intensity={2.6} color="#020203" />}
        {light ? null : <DepthOfField ref={dof} target={[0, 0, 0]} worldFocusRange={4} bokehScale={1.5} />}
        <Bloom mipmapBlur luminanceThreshold={0.9} luminanceSmoothing={0.3} intensity={0.55} />
        <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
        <Vignette offset={0.28} darkness={0.55} />
        <SMAA />
      </EffectComposer>
    </Canvas>
  )
}

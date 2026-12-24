// P06-C05 · Client delivery capabilities (LCG02). Live 3D draft of the graphics
// card, moved by the scroll position. The rendered pictures replace it once the
// movement is approved; its framing is the framing those pictures will have.
import { Suspense, useEffect, useMemo, useRef } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { Environment, Lightformer, useGLTF } from '@react-three/drei'
import { AgXToneMapping, Color } from 'three'
import { getScrollState, onProgress } from '../../../../core/scrolling/ScrollManager'
import { cameraAt, card, dataRun, dieGlow, flash, offset, spin } from './motion'
import { sceneConfig } from './scene.config'

const SRC = `${import.meta.env.BASE_URL}cinematic/LCG02/P06-C05/draft_v001/card.glb`
const DRACO = `${import.meta.env.BASE_URL}draco/`
const BLUE = new Color(0.06, 0.34, 1)
const RAD = Math.PI / 180

// Three soft light panels, mirrored in the metal.
function Reflections() {
  return (
    <Environment resolution={256} frames={1}>
      <Lightformer form="rect" intensity={2.2} color="#cfe0ff" scale={[5, 1.2, 1]} position={[-1, 2.5, 4]} target={[0, 0, 0]} />
      <Lightformer form="rect" intensity={1.4} color="#fff4e8" scale={[1, 4, 1]} position={[4, -3, 2]} target={[0, 0, 0]} />
      <Lightformer form="rect" intensity={1.8} color="#8fbaff" scale={[4, 1, 1]} position={[1, 4, 1.5]} target={[0, 0, 0]} />
    </Environment>
  )
}

// The picture is 16:9 (2:3 on phones) and covers the stage, like the rendered pictures.
function frameCamera(cam, view, { width, height }, phone) {
  const ratio = phone ? 2 / 3 : 16 / 9
  const fullW = Math.max(width, height * ratio)
  const fullH = fullW / ratio
  const focal = phone ? 0.5 : sceneConfig.focal.x
  const x = (fullW - width) * focal + (phone ? 0 : view.shift * fullW)
  const y = (fullH - height) * 0.5 + (phone ? view.up * fullH : 0)
  cam.fov = (2 * Math.atan(phone ? 18 / (72 * view.phone) : (18 * 9) / 16 / 72)) / RAD
  cam.up.set(0, 0, 1)
  cam.position.set(...view.eye.map((v) => v / 1000))
  cam.lookAt(...view.aim.map((v) => v / 1000))
  cam.near = 0.05
  cam.far = 6
  cam.aspect = ratio
  cam.setViewOffset(fullW, fullH, x, y, width, height)
}

// Blue light that has run a distance outwards from the processor.
function dataLight(material, run) {
  material.emissiveIntensity = 2.6
  material.onBeforeCompile = (s) => {
    s.uniforms.uRun = run
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec2 vPlace;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvPlace = position.xz;')
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec2 vPlace;\nuniform float uRun;')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance *= smoothstep(0.0, 0.012, uRun * 0.15 - distance(vPlace, vec2(-0.002, 0.0)));')
  }
}

function Card({ phone, still }) {
  const { scene } = useGLTF(SRC, DRACO)
  const { invalidate } = useThree()
  const root = useRef(null)
  const now = useRef(still ?? getScrollState(sceneConfig.sceneId).progress)
  const goal = useRef(now.current)

  // Own materials for every part, so one part can light up alone.
  const { model, parts, run } = useMemo(() => {
    const copy = scene.clone(true)
    const light = { value: 0 }
    const list = copy.children.map((o) => {
      const glow = []
      o.traverse((m) => {
        if (!m.isMesh) return
        m.frustumCulled = false // made ready before it slides into view
        m.material = m.material.clone()
        m.material.emissive = BLUE.clone()
        m.material.emissiveIntensity = 0
        if (m.material.name.startsWith('HG_Data')) dataLight(m.material, light)
        else glow.push(m.material)
      })
      return { o, name: o.name, home: o.position.clone(), glow }
    })
    return { model: copy, parts: list, run: light }
  }, [scene])

  useEffect(() => {
    invalidate()
    if (still !== undefined) return undefined
    return onProgress(sceneConfig.sceneId, (p) => {
      goal.current = p
      invalidate()
    })
  }, [still, invalidate])

  useFrame(({ camera, size }, delta) => {
    const gap = goal.current - now.current
    const jump = Math.abs(gap) < 0.0002 || Math.abs(gap) > 0.12
    now.current = jump ? goal.current : now.current + gap * (1 - Math.exp(-14 * Math.min(delta, 0.05)))
    const t = now.current
    if (t !== goal.current) invalidate()
    frameCamera(camera, cameraAt(t), size, phone)
    const { x, turn } = card(t)
    root.current.position.x = x / 1000
    root.current.rotation.z = -turn * RAD
    run.value = dataRun(t)
    for (const { o, name, home, glow } of parts) {
      const [dx, dy, dz] = offset(name, t)
      o.position.set(home.x + dx / 1000, home.y + dz / 1000, home.z - dy / 1000) // the file is y up
      if (name.endsWith('rotor')) o.rotation.y = spin(t) * RAD
      const light = Math.max(flash(name, t) * 0.55, name === 'graphics_chip_die' ? dieGlow(t) * 1.2 : 0)
      for (const m of glow) m.emissiveIntensity = light
    }
  })

  return (
    <group ref={root}>
      <primitive object={model} rotation={[Math.PI / 2, 0, 0]} />
    </group>
  )
}

export default function CardModel({ phone, still }) {
  return (
    <Canvas
      className="absolute inset-0"
      frameloop="demand"
      dpr={[1, 1.5]}
      gl={{ antialias: true, alpha: true, powerPreference: 'high-performance' }}
      camera={{ manual: true }}
      onCreated={({ gl }) => {
        gl.toneMapping = AgXToneMapping
        gl.toneMappingExposure = 1.5
      }}
    >
      <Reflections />
      <directionalLight position={[-0.9, 0.7, 1.2]} intensity={2.4} color="#cfe0ff" />
      <directionalLight position={[0.8, -1.1, 0.9]} intensity={2.2} color="#fff6ec" />
      <directionalLight position={[1.4, 0.5, 0.35]} intensity={1.6} color="#9fc4ff" />
      <Suspense fallback={null}>
        <Card phone={phone} still={still} />
      </Suspense>
    </Canvas>
  )
}

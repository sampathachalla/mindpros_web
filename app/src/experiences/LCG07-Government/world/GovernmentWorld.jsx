// LCG07 · The live 3D draft: the monitor's glass comes apart and the camera
// goes through it to the board. All motion comes from motion.js. Loaded lazily;
// any WebGL error falls back to the still wallpaper.
import { Component, useLayoutEffect, useMemo, useRef } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { Environment, Lightformer, Line } from '@react-three/drei'
import { Bloom, EffectComposer, SMAA, ToneMapping } from '@react-three/postprocessing'
import { ToneMappingMode } from 'postprocessing'
import { AdditiveBlending, CanvasTexture, Object3D, SRGBColorSpace } from 'three'
import { getScrollState } from '../../../core/scrolling/ScrollManager'
import { idleSeconds, lightAt, SEGMENTS } from '../facade'
import { COLORS } from '../group.config'
import { outline, PARTS, PLACES, ribbon, seeded, SIGNAL, TRACES } from './board'
import { BOARD, cameraAt, fovAt, GLASS, looksAt, planesAt, shiftAt, toGlass } from './motion'

const BACKGROUND = '#030914'
const LINE_POINTS = SEGMENTS.flatMap(([x0, y0, x1, y1]) => [[...toGlass(x0, y0), 0], [...toGlass(x1, y1), 0]])
const LIGHTS = lightAt(0)
const SPARKS = 220
const EDGE = 0.018 // width of the monitor's edge

class WorldBoundary extends Component {
  constructor(props) {
    super(props)
    this.state = { failed: false }
  }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  componentDidCatch() {
    this.props.onFail?.()
  }

  render() {
    return this.state.failed ? null : this.props.children
  }
}

function drawn(width, height, draw) {
  const canvas = document.createElement('canvas')
  canvas.width = width
  canvas.height = height
  draw(canvas.getContext('2d'))
  const texture = new CanvasTexture(canvas)
  texture.colorSpace = SRGBColorSpace
  texture.anisotropy = 8
  return texture
}

// The two lines of the idle screen, in the wallpaper's place and size.
const drawLettering = () => drawn(1152, 512, (ctx) => {
  const font = getComputedStyle(document.documentElement).getPropertyValue('--font-display') || 'sans-serif'
  ctx.scale(2, 2)
  ctx.textAlign = 'center'
  ctx.letterSpacing = '5px'
  ctx.fillStyle = COLORS.white
  ctx.font = `600 50px ${font}`
  ctx.fillText('GOVERNMENT', 288, 168)
  ctx.letterSpacing = '0px'
  ctx.fillStyle = COLORS.silver
  ctx.font = `28px ${font}`
  ctx.fillText('Technology Services', 288, 216)
})

const drawGlow = () => drawn(64, 64, (ctx) => {
  const gradient = ctx.createRadialGradient(32, 32, 0, 32, 32, 32)
  gradient.addColorStop(0, '#fff3d6')
  gradient.addColorStop(0.25, 'rgba(230, 183, 94, 0.8)')
  gradient.addColorStop(1, 'rgba(230, 183, 94, 0)')
  ctx.fillStyle = gradient
  ctx.fillRect(0, 0, 64, 64)
})

// Sparks leave the lines of the building and drift towards the visitor.
function makeSparks() {
  const random = seeded(11)
  const start = new Float32Array(SPARKS * 3)
  const speed = new Float32Array(SPARKS * 3)
  for (let i = 0; i < SPARKS; i += 1) {
    const [x0, y0, x1, y1] = SEGMENTS[Math.floor(random() * SEGMENTS.length)]
    const along = random()
    const [x, y] = toGlass(x0 + (x1 - x0) * along, y0 + (y1 - y0) * along)
    start.set([x, y, 0.01], i * 3)
    speed.set([(random() - 0.5) * 0.3, (random() - 0.35) * 0.3, random() * 0.45], i * 3)
  }
  return { start, speed }
}

function Building({ name, refs, glow }) {
  return (
    <group>
      <Line
        ref={(el) => { refs.current[`${name}Lines`] = el }}
        points={LINE_POINTS}
        segments
        worldUnits
        lineWidth={0.0042}
        color={COLORS.gold}
        transparent
        depthWrite={false}
      />
      {LIGHTS.map((_, i) => (
        <mesh key={i} ref={(el) => { refs.current[`${name}Light${i}`] = el }} position-z={0.006}>
          <planeGeometry args={[0.07, 0.07]} />
          <meshBasicMaterial map={glow} transparent depthWrite={false} blending={AdditiveBlending} toneMapped={false} />
        </mesh>
      ))}
    </group>
  )
}

// One pane: a faint sheet with a brighter edge.
function Pane() {
  const edge = useMemo(() => {
    const w = GLASS.width / 2
    const h = GLASS.height / 2
    return [[-w, -h, 0], [w, -h, 0], [w, h, 0], [-w, h, 0], [-w, -h, 0]]
  }, [])
  return (
    <>
      <mesh>
        <boxGeometry args={[GLASS.width, GLASS.height, 0.006]} />
        <meshPhysicalMaterial color="#9db8dc" transparent opacity={0.07} roughness={0.08} clearcoat={1} depthWrite={false} />
      </mesh>
      <Line points={edge} worldUnits lineWidth={0.005} color={COLORS.silver} transparent opacity={0.5} depthWrite={false} />
    </>
  )
}

function MonitorEdge() {
  const { width: w, height: h } = GLASS
  return [
    [0, (h + EDGE) / 2, w + 2 * EDGE, EDGE],
    [0, -(h + EDGE) / 2, w + 2 * EDGE, EDGE],
    [-(w + EDGE) / 2, 0, EDGE, h],
    [(w + EDGE) / 2, 0, EDGE, h],
  ].map(([x, y, sx, sy]) => (
    <mesh key={`${x},${y}`} position={[x, y, -0.01]}>
      <boxGeometry args={[sx, sy, 0.05]} />
      <meshStandardMaterial color="#10151d" metalness={0.7} roughness={0.4} />
    </mesh>
  ))
}

function Board({ refs }) {
  const parts = useRef(null)
  const { traces, places, signal } = useMemo(() => ({
    traces: ribbon(TRACES, 0.005),
    places: ribbon([PLACES.processor, ...PLACES.modules, ...PLACES.nodes].map(outline), 0.004),
    signal: ribbon([SIGNAL], 0.014),
  }), [])

  useLayoutEffect(() => {
    const o = new Object3D()
    PARTS.forEach(({ x, y, w, h, d }, i) => {
      o.position.set(x, y, d / 2)
      o.scale.set(w, h, d)
      o.updateMatrix()
      parts.current.setMatrixAt(i, o.matrix)
    })
    parts.current.instanceMatrix.needsUpdate = true
    parts.current.computeBoundingSphere()
  }, [])

  return (
    <group position={[0, BOARD.y, BOARD.z]}>
      <mesh position-z={-0.02}>
        <boxGeometry args={[BOARD.width + 0.02, BOARD.height + 0.02, 0.034]} />
        <meshStandardMaterial color="#5f6f84" metalness={0.9} roughness={0.35} />
      </mesh>
      <mesh position-z={-0.012}>
        <boxGeometry args={[BOARD.width, BOARD.height, 0.024]} />
        <meshStandardMaterial color="#071427" metalness={0.2} roughness={0.55} />
      </mesh>
      <mesh geometry={traces} position-z={0.002}>
        <meshStandardMaterial color="#24466f" metalness={0.6} roughness={0.4} />
      </mesh>
      <mesh geometry={places} position-z={0.002}>
        <meshStandardMaterial color="#5d6f88" metalness={0.8} roughness={0.35} />
      </mesh>
      <mesh geometry={signal} position-z={0.004} ref={(el) => { refs.current.signal = el }}>
        <meshBasicMaterial color={[2.2, 1.5, 0.6]} toneMapped={false} />
      </mesh>
      <instancedMesh ref={parts} args={[null, null, PARTS.length]}>
        <boxGeometry />
        <meshStandardMaterial color="#8794a6" metalness={0.7} roughness={0.4} />
      </instancedMesh>
    </group>
  )
}

// Moves everything to the frame the page is scrolled to.
function Director({ sceneId, frameAt, stacked, refs, sparks }) {
  const { camera, scene, size } = useThree()
  const shown = useRef(null)

  useFrame((_, dt) => {
    const r = refs.current
    const wanted = frameAt(getScrollState(sceneId).progress)
    shown.current = shown.current === null ? wanted : shown.current + (wanted - shown.current) * (1 - Math.exp(-dt * 7))
    const f = shown.current
    const look = looksAt(f)

    for (const [name, { x, z }] of Object.entries(planesAt(f))) r[name].position.set(x, 0, z)
    for (const name of ['lettering', 'panel', 'frontLines', 'innerLines']) {
      r[name].material.opacity = look[name]
      r[name].visible = look[name] > 0
    }
    lightAt(idleSeconds()).forEach((light, i) => {
      const [x, y] = toGlass(light.x, light.y)
      for (const name of ['front', 'inner']) {
        const el = r[`${name}Light${i}`]
        el.position.x = x
        el.position.y = y
        el.material.opacity = light.alpha * look[`${name}Lines`]
      }
    })

    const life = look.sparks
    r.sparks.visible = life > 0 && life < 1
    if (r.sparks.visible) {
      const at = r.sparks.geometry.attributes.position
      for (let i = 0; i < at.array.length; i += 1) at.array[i] = sparks.start[i] + sparks.speed[i] * life
      at.needsUpdate = true
      r.sparks.material.opacity = Math.min(1, life * 8) * (1 - life) ** 1.5
    }

    // Six indices make one piece of the ribbon.
    const pieces = r.signal.geometry.index.count / 6
    r.signal.geometry.setDrawRange(0, Math.round(pieces * look.signal) * 6)
    scene.fog.far = look.fogFar
    scene.fog.near = look.fogFar * 0.8

    const { x, y, z } = cameraAt(f)
    const shift = shiftAt(f, stacked)
    camera.position.set(x, y, z)
    camera.fov = fovAt(size.width / size.height)
    camera.setViewOffset(size.width, size.height, -shift.x * size.width, -shift.y * size.height, size.width, size.height)
    camera.updateProjectionMatrix()
  })
  return null
}

function World(props) {
  const refs = useRef({})
  const { lettering, glow, sparks, sparkPositions } = useMemo(() => {
    const made = makeSparks()
    return { lettering: drawLettering(), glow: drawGlow(), sparks: made, sparkPositions: made.start.slice() }
  }, [])
  const keep = (name) => (el) => { refs.current[name] = el }

  return (
    <>
      <Board refs={refs} />
      <MonitorEdge />
      <group ref={keep('inner')}>
        <Pane />
        <Building name="inner" refs={refs} glow={glow} />
      </group>
      <group ref={keep('middle')}>
        <Pane />
      </group>
      <group ref={keep('front')}>
        <mesh ref={keep('panel')} position-z={-0.004}>
          <planeGeometry args={[GLASS.width, GLASS.height]} />
          <meshBasicMaterial color={COLORS.midnight} transparent depthWrite={false} toneMapped={false} />
        </mesh>
        <Pane />
        <Building name="front" refs={refs} glow={glow} />
        <mesh ref={keep('lettering')} position={[0, 0.6, 0.006]}>
          <planeGeometry args={[0.9, 0.4]} />
          <meshBasicMaterial map={lettering} transparent depthWrite={false} toneMapped={false} />
        </mesh>
      </group>
      <points ref={keep('sparks')} frustumCulled={false}>
        <bufferGeometry>
          <bufferAttribute attach="attributes-position" args={[sparkPositions, 3]} />
        </bufferGeometry>
        <pointsMaterial map={glow} size={0.022} transparent depthWrite={false} blending={AdditiveBlending} toneMapped={false} />
      </points>
      <Director {...props} refs={refs} sparks={sparks} />
    </>
  )
}

// frameAt turns the scene's scroll progress into a frame of the group timeline.
export default function GovernmentWorld({ active, onFail, className, ...props }) {
  return (
    <WorldBoundary onFail={onFail}>
      <div className={className} aria-hidden="true">
        <Canvas
          frameloop={active ? 'always' : 'never'}
          dpr={[1, 1.5]}
          gl={{ antialias: false, powerPreference: 'high-performance' }}
          camera={{ fov: 30, near: 0.02, far: 30, position: [0, 0, 3.42] }}
        >
          <color attach="background" args={[BACKGROUND]} />
          <fog attach="fog" args={[BACKGROUND, 3.6, 4.5]} />
          <Environment resolution={128} frames={1} environmentIntensity={0.7}>
            <Lightformer form="rect" intensity={2} position={[0, 4, 3]} rotation={[Math.PI / 2, 0, 0]} scale={[6, 3, 1]} />
            <Lightformer form="rect" intensity={2.5} color="#9fc0ff" position={[-5, 1, 1]} rotation={[0, Math.PI / 2, 0]} scale={[1, 5, 1]} />
          </Environment>
          <directionalLight position={[1.5, 2.5, 2]} intensity={1.6} color="#fff6e8" />
          <World {...props} />
          <EffectComposer multisampling={0}>
            <Bloom mipmapBlur luminanceThreshold={0.8} luminanceSmoothing={0.2} intensity={0.45} />
            <ToneMapping mode={ToneMappingMode.NEUTRAL} />
            <SMAA />
          </EffectComposer>
        </Canvas>
      </div>
    </WorldBoundary>
  )
}

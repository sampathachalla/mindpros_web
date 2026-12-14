import { Suspense, memo, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { Environment, Lightformer, useTexture } from '@react-three/drei'
import {
  ACESFilmicToneMapping,
  AdditiveBlending,
  BufferAttribute,
  BufferGeometry,
  CanvasTexture,
  DoubleSide,
  SRGBColorSpace,
  Vector3,
} from 'three'
import { PILLARS } from './heroScenes'
import coreChipUrl from '../../../../assets/hero/core-chip.webp'
import talentServersUrl from '../../../../assets/hero/talent-servers.webp'

useTexture.preload([coreChipUrl, talentServersUrl])

const GL = {
  antialias: true,
  alpha: true,
  premultipliedAlpha: false,
  powerPreference: 'high-performance',
}
const DPR = [1, 1.35]
const CAMERA = { fov: 30, position: [0, 0.02, 12], near: 0.1, far: 60 }
const SEGMENTS = 18
const RIBBON = 0.03

const NODES = [
  { id: 'talent', story: 0, position: [-1.22, 0.72, 0], port: [0.56, -0.02, 0.04], label: [0, 0.6, 0], socket: [-0.42, 0.08, 0.18] },
  { id: 'build', story: 1, position: [1.22, 0.72, 0], port: [-0.56, -0.02, 0.04], label: [0, 0.6, 0], socket: [0.42, 0.08, 0.18] },
  { id: 'operate', story: 2, position: [-1.22, -0.74, 0], port: [0.56, 0.04, 0.04], label: [0, -0.6, 0], socket: [-0.42, -0.16, 0.18] },
  { id: 'govern', story: 3, position: [1.22, -0.74, 0], port: [-0.56, 0.04, 0.04], label: [0, -0.6, 0], socket: [0.42, -0.16, 0.18] },
]

function Seam() {
  return (
    <meshStandardMaterial
      color="#c5ddf5"
      emissive="#2f74b8"
      emissiveIntensity={0.22}
      roughness={0.38}
      metalness={0.06}
    />
  )
}

function Ground() {
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.36, 0]} renderOrder={0}>
      <circleGeometry args={[0.42, 24]} />
      <meshBasicMaterial color="#020617" transparent opacity={0.28} depthWrite={false} />
    </mesh>
  )
}

// Soft radial glow shared by every rendered model (built once, lazily).
let glowTexture = null
function getGlowTexture() {
  if (glowTexture) return glowTexture
  const size = 128
  const canvas = document.createElement('canvas')
  canvas.width = size
  canvas.height = size
  const context = canvas.getContext('2d')
  const gradient = context.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2)
  gradient.addColorStop(0, 'rgba(255,255,255,1)')
  gradient.addColorStop(0.45, 'rgba(255,255,255,0.35)')
  gradient.addColorStop(1, 'rgba(255,255,255,0)')
  context.fillStyle = gradient
  context.fillRect(0, 0, size, size)
  glowTexture = new CanvasTexture(canvas)
  return glowTexture
}

const DEPTH_LAYERS = 8

function prepareTexture(texture) {
  texture.colorSpace = SRGBColorSpace
  texture.anisotropy = 4
  texture.needsUpdate = true
}

// A rendered illustration turned into a 3D object: a lit front face, a stack
// of darkened copies behind it that read as solid thickness when the rig turns,
// and a glow that brightens and lifts the model when its node is active.
function RenderModel({ src, width, depth = 0.07, isHot, base = 0, phase = 0 }) {
  const texture = useTexture(src, prepareTexture)
  const face = useRef(null)
  const glow = useRef(null)
  const body = useRef(null)
  const mix = useRef(base)
  const glowMap = useMemo(() => getGlowTexture(), [])

  const aspect = texture.image ? texture.image.width / texture.image.height : 1
  const height = width / aspect

  useFrame((state, delta) => {
    const target = Math.max(base, isHot() ? 1 : 0)
    mix.current += (target - mix.current) * Math.min(1, delta * 3.2)
    const m = mix.current
    if (face.current) face.current.material.color.setScalar(0.72 + 0.28 * m)
    if (glow.current) glow.current.material.opacity = 0.1 + 0.42 * m
    if (body.current) {
      body.current.position.y = Math.sin(state.clock.elapsedTime * 0.9 + phase) * 0.014 * m
      body.current.position.z = 0.06 * m
    }
  })

  return (
    <group>
      <Ground />
      <group ref={body}>
        <mesh ref={glow} position={[0, 0, -depth - 0.05]} scale={[width * 1.45, height * 1.45, 1]} renderOrder={0} raycast={() => null}>
          <planeGeometry />
          <meshBasicMaterial
            map={glowMap}
            color="#3b8cff"
            transparent
            opacity={0.1}
            depthWrite={false}
            blending={AdditiveBlending}
            toneMapped={false}
          />
        </mesh>
        {Array.from({ length: DEPTH_LAYERS }, (_, index) => {
          const layer = DEPTH_LAYERS - index
          const shade = 0.18 + (index / DEPTH_LAYERS) * 0.22
          return (
            <mesh key={layer} position={[0, 0, (-depth * layer) / DEPTH_LAYERS]} renderOrder={1} raycast={() => null}>
              <planeGeometry args={[width, height]} />
              <meshBasicMaterial
                map={texture}
                color={[shade, shade, shade * 1.25]}
                transparent
                alphaTest={0.5}
                depthWrite={false}
                toneMapped={false}
              />
            </mesh>
          )
        })}
        <mesh ref={face} renderOrder={2}>
          <planeGeometry args={[width, height]} />
          <meshBasicMaterial map={texture} transparent alphaTest={0.02} depthWrite={false} toneMapped={false} />
        </mesh>
      </group>
    </group>
  )
}

// Every discipline node uses the same server render; each lights up on its own story beat.
function ServerShape({ node, focusRef, hoverRef }) {
  return (
    <RenderModel
      src={talentServersUrl}
      width={1.15}
      phase={node.story * 1.3}
      isHot={() => focusRef.current === node.story || focusRef.current >= 4 || hoverRef.current === node.id}
    />
  )
}

function Core({ focusRef }) {
  return (
    <group>
      <RenderModel
        src={coreChipUrl}
        width={0.92}
        depth={0.09}
        base={0.45}
        phase={2.8}
        isHot={() => focusRef.current >= 4}
      />
      {NODES.map((node) => (
        <mesh key={node.id} position={node.socket} userData={{ seam: true, socket: node.id }}>
          <boxGeometry args={[0.07, 0.07, 0.05]} />
          <Seam />
        </mesh>
      ))}
    </group>
  )
}

function easeSeam(object, target, time, pulse) {
  if (!object) return
  object.traverse((child) => {
    if (!child.userData?.seam || !child.material) return
    let next = target
    if (pulse && child.userData.lamp) {
      next = 0.25 + 0.6 * (0.5 + 0.5 * Math.sin(time * 3.2 + child.userData.phase))
    }
    if (child.userData.socket) return
    child.material.emissiveIntensity += (next - child.material.emissiveIntensity) * 0.08
  })
}

function sampleCurve(out, from, to, t) {
  const cx = from.x + (to.x - from.x) * 0.62
  const cy = from.y + (to.y - from.y) * 0.22
  const cz = (from.z + to.z) * 0.5
  const u = 1 - t
  out.set(
    u * u * from.x + 2 * u * t * cx + t * t * to.x,
    u * u * from.y + 2 * u * t * cy + t * t * to.y,
    u * u * from.z + 2 * u * t * cz + t * t * to.z,
  )
}

function LinkFlow({ node, socketsRef, portsRef, rigRef, focusRef, hoverRef, phaseRef }) {
  const meshRef = useRef(null)
  const pulseRef = useRef(null)
  const from = useRef(new Vector3())
  const to = useRef(new Vector3())
  const point = useRef(new Vector3())
  const ahead = useRef(new Vector3())

  useEffect(() => {
    const geometry = new BufferGeometry()
    const count = (SEGMENTS + 1) * 2
    geometry.setAttribute('position', new BufferAttribute(new Float32Array(count * 3), 3))
    const indices = []
    for (let index = 0; index < SEGMENTS; index += 1) {
      const base = index * 2
      indices.push(base, base + 1, base + 2, base + 1, base + 3, base + 2)
    }
    geometry.setIndex(indices)
    const mesh = meshRef.current
    mesh.geometry = geometry
    return () => geometry.dispose()
  }, [])

  useFrame(() => {
    const socket = socketsRef.current[node.id]
    const port = portsRef.current[node.id]
    const rig = rigRef.current
    const mesh = meshRef.current
    if (!socket || !port || !rig || !mesh?.geometry) return

    rig.updateWorldMatrix(true, false)
    socket.updateWorldMatrix(true, false)
    port.updateWorldMatrix(true, false)
    socket.getWorldPosition(from.current)
    port.getWorldPosition(to.current)
    rig.worldToLocal(from.current)
    rig.worldToLocal(to.current)

    const attribute = mesh.geometry.attributes.position
    for (let index = 0; index <= SEGMENTS; index += 1) {
      const t = index / SEGMENTS
      sampleCurve(point.current, from.current, to.current, t)
      const next = Math.min(1, t + 0.04)
      sampleCurve(ahead.current, from.current, to.current, next)
      const dx = ahead.current.x - point.current.x
      const dy = ahead.current.y - point.current.y
      const length = Math.hypot(dx, dy) || 1
      const nx = (-dy / length) * RIBBON
      const ny = (dx / length) * RIBBON
      attribute.setXYZ(index * 2, point.current.x - nx, point.current.y - ny, point.current.z)
      attribute.setXYZ(index * 2 + 1, point.current.x + nx, point.current.y + ny, point.current.z)
    }
    attribute.needsUpdate = true

    const focus = focusRef.current
    const hover = hoverRef.current === node.id
    const connected = focus >= 4
    const hot = hover || (!connected && focus === node.story)
    const reached = connected || (focus >= 0 && focus >= node.story)
    const opacity = hot ? 1 : connected ? 0.78 : reached ? 0.55 : 0.42
    mesh.material.opacity += (opacity - mesh.material.opacity) * 0.08

    const pulse = pulseRef.current
    if (!pulse) return
    sampleCurve(point.current, from.current, to.current, phaseRef.current % 1)
    pulse.position.copy(point.current)
    pulse.visible = reached || hover
    pulse.material.opacity = hot ? 0.95 : 0.55
  })

  return (
    <group>
      <mesh ref={meshRef} frustumCulled={false} renderOrder={2} raycast={() => null}>
        <meshBasicMaterial color="#5aa9f0" transparent opacity={0.3} depthWrite={false} side={DoubleSide} toneMapped={false} />
      </mesh>
      <mesh ref={pulseRef} visible={false} frustumCulled={false} raycast={() => null}>
        <sphereGeometry args={[0.028, 12, 10]} />
        <meshBasicMaterial color="#e7f3fc" transparent opacity={0.8} depthWrite={false} />
      </mesh>
    </group>
  )
}

function FitCamera() {
  const camera = useThree((state) => state.camera)
  const size = useThree((state) => state.size)

  useLayoutEffect(() => {
    if (size.width < 2 || size.height < 2) return undefined
    const aspect = size.width / size.height
    const fov = (30 * Math.PI) / 180
    const halfW = 1.9
    const halfH = 1.7
    const tan = Math.tan(fov / 2)
    const distance = Math.max(halfH / tan, halfW / (tan * aspect)) * 1.02
    camera.position.set(0, 0.04, distance)
    camera.lookAt(0, 0, 0)
    camera.updateProjectionMatrix()
    return undefined
  }, [camera, size.width, size.height])

  return null
}

function LabelProjector({ anchorsRef, labelRefs }) {
  const camera = useThree((state) => state.camera)
  const size = useThree((state) => state.size)
  const point = useRef(new Vector3())

  useFrame(() => {
    const width = size.width
    const height = size.height
    anchorsRef.current.forEach((anchor, index) => {
      const label = labelRefs.current[index]
      if (!anchor || !label) return
      anchor.updateWorldMatrix(true, false)
      anchor.getWorldPosition(point.current)
      point.current.project(camera)
      const x = (point.current.x * 0.5 + 0.5) * width
      const y = (-point.current.y * 0.5 + 0.5) * height
      label.style.transform = `translate3d(${x}px, ${y}px, 0) translate3d(-50%, -50%, 0)`
      label.dataset.placed = 'true'
    })
  })

  return null
}

// Per-frame easing tuned at 60fps. Scaling by elapsed time keeps the motion
// the same speed on 30, 60, and 120Hz displays.
function frameEase(perFrame, step) {
  return 1 - Math.pow(1 - perFrame, step * 60)
}

const Field = memo(function Field({ focusRef, hoverRef, pointerRef, progressRef, anchorsRef, socketsRef, portsRef, onSelect, simple }) {
  const rig = useRef(null)
  const nodes = useRef([])
  const phaseRef = useRef(0)
  const time = useRef(0)

  useFrame((_, delta) => {
    const step = Math.min(delta, 0.05)
    time.current += step
    phaseRef.current = (phaseRef.current + step * 0.18) % 1
    const rigEase = frameEase(0.06, step)
    const nodeEase = frameEase(0.08, step)

    if (rig.current) {
      const px = pointerRef.current.x
      const py = pointerRef.current.y
      // Scroll-linked camera move: a slow orbit and push-in across the story.
      // Neutral (0.5) when there is no pinned story, so the rest pose is unchanged.
      const story = progressRef ? progressRef.current : 0.5
      const targetY = 0.12 + px * 0.06 + (story - 0.5) * 0.24
      const targetX = -0.08 + py * -0.04 + (story - 0.5) * 0.06
      const targetZ = (story - 0.5) * 0.3
      rig.current.rotation.y += (targetY - rig.current.rotation.y) * rigEase
      rig.current.rotation.x += (targetX - rig.current.rotation.x) * rigEase
      rig.current.position.z += (targetZ - rig.current.position.z) * rigEase
    }

    const focus = focusRef.current
    const hover = hoverRef.current
    const connected = focus >= 4

    nodes.current.forEach((group, index) => {
      if (!group) return
      const node = NODES[index]
      const hot = hover === node.id || (!connected && focus === node.story)
      const reached = connected || (focus >= 0 && focus >= node.story)
      const targetScale = hot ? 1.06 : connected ? 1 : 0.94
      const scale = group.scale.x + (targetScale - group.scale.x) * nodeEase
      group.scale.set(scale, scale, scale)
      group.position.z += ((hot ? 0.1 : 0) - group.position.z) * nodeEase
      const seam = hot ? 0.8 : reached ? 0.38 : 0.14
      easeSeam(group, seam, time.current, hot && node.id === 'operate')
    })

    const core = socketsRef.current.core
    if (core) {
      core.rotation.y = Math.sin(time.current * 0.35) * 0.08
      core.position.y = Math.sin(time.current * 0.8) * 0.012
      core.traverse((child) => {
        if (!child.material) return
        if (child.userData?.spine) {
          const target = connected ? 0.7 : 0.32
          child.material.emissiveIntensity += (target - child.material.emissiveIntensity) * 0.08
          return
        }
        if (!child.userData?.socket) return
        const id = child.userData.socket
        const node = NODES.find((item) => item.id === id)
        const hot = hover === id || (!connected && focus === node.story)
        const reached = connected || (focus >= 0 && focus >= node.story)
        const target = hot ? 0.9 : reached ? 0.4 : 0.12
        child.material.emissiveIntensity += (target - child.material.emissiveIntensity) * 0.08
      })
    }
  })

  return (
    <group ref={rig} rotation={[-0.08, 0.12, 0]}>
      <group ref={(node) => { socketsRef.current.core = node }} scale={1.15}>
        <Core focusRef={focusRef} />
        <object3D ref={(node) => { anchorsRef.current[4] = node }} position={[0, -0.46, 0.1]} />
        {NODES.map((node) => (
          <object3D
            key={node.id}
            ref={(item) => { socketsRef.current[node.id] = item }}
            position={node.socket}
          />
        ))}
      </group>
      {NODES.map((node, index) => {
        return (
          <group
            key={node.id}
            ref={(group) => { nodes.current[index] = group }}
            position={node.position}
            scale={0.94}
            onPointerOver={(event) => {
              event.stopPropagation()
              hoverRef.current = node.id
            }}
            onPointerOut={() => {
              if (hoverRef.current === node.id) hoverRef.current = null
            }}
            onClick={(event) => {
              event.stopPropagation()
              onSelect(node.story)
            }}
          >
            <ServerShape node={node} focusRef={focusRef} hoverRef={hoverRef} />
            <object3D
              ref={(item) => { portsRef.current[node.id] = item }}
              position={node.port}
            />
            <object3D
              ref={(item) => { anchorsRef.current[index] = item }}
              position={node.label}
            />
          </group>
        )
      })}
      {NODES.map((node) => (
        <LinkFlow
          key={node.id}
          node={node}
          socketsRef={socketsRef}
          portsRef={portsRef}
          rigRef={rig}
          focusRef={focusRef}
          hoverRef={hoverRef}
          phaseRef={phaseRef}
        />
      ))}
      {simple ? null : (
        <Environment background={false} frames={1} resolution={64} environmentIntensity={0.45}>
          <Lightformer form="rect" intensity={2.2} color="#f4f7fb" position={[0, 2.4, 4]} scale={[8, 2.4, 1]} />
          <Lightformer form="rect" intensity={0.55} color="#b7d4f2" position={[-4, 0.4, 2]} scale={[2.4, 2, 1]} />
          <Lightformer form="rect" intensity={0.7} color="#ffffff" position={[3.5, 1.2, -2]} scale={[2, 3, 1]} />
        </Environment>
      )}
    </group>
  )
})

function prepareRenderer(gl) {
  gl.setClearColor(0x000000, 0)
  gl.outputColorSpace = SRGBColorSpace
  gl.toneMapping = ACESFilmicToneMapping
  gl.toneMappingExposure = 0.92
}

export default function HeroNetwork({ activeScene, progressRef, onSelect, playing = true, simple = false }) {
  const focusRef = useRef(activeScene)
  const hoverRef = useRef(null)
  const pointerRef = useRef({ x: 0, y: 0 })
  const stageRef = useRef(null)
  const labelRefs = useRef([])
  const anchorsRef = useRef([])
  const socketsRef = useRef({})
  const portsRef = useRef({})
  const [hidden, setHidden] = useState(false)
  const focusId = activeScene >= 4 ? 'connected' : NODES[activeScene]?.id ?? 'idle'

  useEffect(() => {
    focusRef.current = activeScene
  }, [activeScene])

  useEffect(() => {
    const sync = () => setHidden(document.hidden)
    document.addEventListener('visibilitychange', sync)
    return () => document.removeEventListener('visibilitychange', sync)
  }, [])

  const move = (event) => {
    const rect = stageRef.current?.getBoundingClientRect()
    if (!rect) return
    pointerRef.current.x = (event.clientX - rect.left) / rect.width - 0.5
    pointerRef.current.y = (event.clientY - rect.top) / rect.height - 0.5
  }

  return (
    <div
      ref={stageRef}
      className="hero-hub hero-network"
      data-focus={focusId}
      onPointerMove={move}
      onPointerLeave={() => {
        pointerRef.current.x = 0
        pointerRef.current.y = 0
        hoverRef.current = null
      }}
    >
      <Canvas
        dpr={simple ? [1, 1.15] : DPR}
        frameloop={playing && !hidden ? 'always' : 'demand'}
        gl={GL}
        camera={CAMERA}
        style={{ background: 'transparent' }}
        onCreated={({ gl, scene }) => {
          scene.background = null
          prepareRenderer(gl)
        }}
      >
        <FitCamera />
        <hemisphereLight args={['#f3f6fa', '#1c2a40', 0.42]} />
        <directionalLight position={[3.4, 5.2, 4.2]} intensity={1.15} color="#f7f4ef" />
        <directionalLight position={[-4.2, 1.6, 3.2]} intensity={0.38} color="#d7e4f4" />
        <directionalLight position={[0.4, 1.4, -4.5]} intensity={0.42} color="#9ec4ea" />
        <Suspense fallback={null}>
          <Field
            focusRef={focusRef}
            hoverRef={hoverRef}
            pointerRef={pointerRef}
            progressRef={progressRef}
            anchorsRef={anchorsRef}
            socketsRef={socketsRef}
            portsRef={portsRef}
            onSelect={onSelect}
            simple={simple}
          />
        </Suspense>
        <LabelProjector anchorsRef={anchorsRef} labelRefs={labelRefs} />
      </Canvas>
      <p className="sr-only">
        MindPROS sits at the center of Talent, Build, Operate, and Govern.
      </p>
      <div className="hero-network-labels">
        <span
          ref={(node) => { labelRefs.current[4] = node }}
          className="hero-core-label hero-floating-label"
        >
          MindPROS
        </span>
        {NODES.map((node, index) => {
          const pillar = PILLARS.find((item) => item.id === node.id)
          const pressed = activeScene === node.story || activeScene >= 4
          return (
            <button
              key={node.id}
              ref={(item) => { labelRefs.current[index] = item }}
              type="button"
              className="hero-node-label hero-floating-label"
              data-id={node.id}
              aria-pressed={pressed}
              onPointerEnter={() => { hoverRef.current = node.id }}
              onPointerLeave={() => {
                if (hoverRef.current === node.id) hoverRef.current = null
              }}
              onClick={() => onSelect(node.story)}
            >
              <span className="hero-pillar-name">{pillar.name}</span>
              <span className="hero-pillar-domain">{pillar.domain}</span>
            </button>
          )
        })}
      </div>
    </div>
  )
}

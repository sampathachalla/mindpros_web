import { memo, useEffect, useLayoutEffect, useRef, useState } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { Environment, Lightformer, RoundedBox } from '@react-three/drei'
import {
  ACESFilmicToneMapping,
  BufferAttribute,
  BufferGeometry,
  DoubleSide,
  SRGBColorSpace,
  Vector3,
} from 'three'
import { PILLARS } from './heroScenes'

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
  { id: 'talent', story: 0, position: [-1.22, 0.72, 0], port: [0.42, -0.02, 0.04], label: [0, 0.5, 0], socket: [-0.42, 0.08, 0.18] },
  { id: 'build', story: 1, position: [1.22, 0.72, 0], port: [-0.42, -0.02, 0.04], label: [0, 0.5, 0], socket: [0.42, 0.08, 0.18] },
  { id: 'operate', story: 2, position: [-1.22, -0.74, 0], port: [0.42, 0.04, 0.04], label: [0, -0.5, 0], socket: [-0.42, -0.16, 0.18] },
  { id: 'govern', story: 3, position: [1.22, -0.74, 0], port: [-0.42, 0.04, 0.04], label: [0, -0.5, 0], socket: [0.42, -0.16, 0.18] },
]

function Ceramic() {
  return (
    <meshStandardMaterial
      color="#c5d0dc"
      roughness={0.58}
      metalness={0.12}
      envMapIntensity={0.4}
    />
  )
}

function Inset() {
  return <meshStandardMaterial color="#101826" roughness={0.72} metalness={0.18} />
}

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

function Plate() {
  return (
    <meshPhysicalMaterial
      color="#d7e0ea"
      roughness={0.42}
      metalness={0.1}
      clearcoat={0.22}
      clearcoatRoughness={0.5}
      envMapIntensity={0.45}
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

function Bust() {
  return (
    <group>
      <RoundedBox args={[0.2, 0.042, 0.078]} radius={0.012} smoothness={2} position={[0, 0.09, 0]}>
        <Ceramic />
      </RoundedBox>
      <RoundedBox args={[0.128, 0.15, 0.072]} radius={0.016} smoothness={2} position={[0, 0.01, 0]}>
        <Ceramic />
      </RoundedBox>
      <RoundedBox args={[0.088, 0.1, 0.078]} radius={0.02} smoothness={2} position={[0, 0.155, 0]}>
        <Ceramic />
      </RoundedBox>
      <mesh position={[0, 0.02, 0.04]} userData={{ seam: true }}>
        <boxGeometry args={[0.028, 0.028, 0.008]} />
        <Seam />
      </mesh>
    </group>
  )
}

function TalentShape({ focusRef, hoverRef }) {
  const people = useRef([])
  const mix = useRef(0)

  useFrame((_, delta) => {
    const focus = focusRef.current
    const hot = focus === 0 || focus >= 4 || hoverRef.current === 'talent'
    mix.current += ((hot ? 1 : 0) - mix.current) * Math.min(1, delta * 3.2)
    const rest = [-0.24, 0, 0.24]
    const formed = [-0.135, 0, 0.135]
    people.current.forEach((group, index) => {
      if (!group) return
      const x = rest[index] + (formed[index] - rest[index]) * mix.current
      group.position.x = x
      group.position.y = (1 - mix.current) * (index === 1 ? 0 : -0.03)
    })
  })

  return (
    <group>
      <Ground />
      <RoundedBox args={[0.62, 0.04, 0.28]} radius={0.012} smoothness={2} position={[0, -0.2, 0]}>
        <Ceramic />
      </RoundedBox>
      {[0, 1, 2].map((index) => (
        <group
          key={index}
          ref={(node) => {
            people.current[index] = node
          }}
          position={[index === 0 ? -0.24 : index === 2 ? 0.24 : 0, index === 1 ? 0 : -0.03, index === 1 ? 0.04 : -0.02]}
        >
          <Bust />
        </group>
      ))}
    </group>
  )
}

function BuildShape({ focusRef, hoverRef }) {
  const card = useRef(null)
  const chip = useRef(null)
  const mix = useRef(0)

  useFrame((_, delta) => {
    const focus = focusRef.current
    const hot = focus === 1 || focus >= 4 || hoverRef.current === 'build'
    mix.current += ((hot ? 1 : 0) - mix.current) * Math.min(1, delta * 3.2)
    if (card.current) card.current.position.x = 0.28 + (0.18 - 0.28) * mix.current
    if (chip.current) chip.current.position.y = -0.28 + (-0.16 - -0.28) * mix.current
  })

  return (
    <group>
      <Ground />
      <RoundedBox args={[0.5, 0.34, 0.05]} radius={0.02} smoothness={2} position={[0, 0.02, 0]}>
        <Ceramic />
      </RoundedBox>
      {[0.09, 0.02, -0.06].map((y, index) => (
        <mesh key={y} position={[-0.02, y, 0.03]}>
          <boxGeometry args={[index === 2 ? 0.22 : 0.32, 0.018, 0.008]} />
          <Inset />
        </mesh>
      ))}
      <mesh position={[-0.12, -0.1, 0.03]} userData={{ seam: true }}>
        <boxGeometry args={[0.1, 0.018, 0.008]} />
        <Seam />
      </mesh>
      <group ref={card} position={[0.28, 0.04, 0.08]}>
        <RoundedBox args={[0.2, 0.16, 0.04]} radius={0.012} smoothness={2}>
          <Ceramic />
        </RoundedBox>
        <mesh position={[0, 0.02, 0.024]}>
          <boxGeometry args={[0.12, 0.016, 0.006]} />
          <Inset />
        </mesh>
        <mesh position={[0, -0.025, 0.024]} userData={{ seam: true }}>
          <boxGeometry args={[0.08, 0.016, 0.006]} />
          <Seam />
        </mesh>
      </group>
      <group ref={chip} position={[0.02, -0.28, 0.04]}>
        <RoundedBox args={[0.16, 0.07, 0.04]} radius={0.01} smoothness={2}>
          <Ceramic />
        </RoundedBox>
      </group>
    </group>
  )
}

function OperateShape({ focusRef, hoverRef }) {
  const packet = useRef(null)
  const mix = useRef(0)
  const clock = useRef(0)

  useFrame((_, delta) => {
    const focus = focusRef.current
    const hot = focus === 2 || hoverRef.current === 'operate'
    const steady = focus >= 4
    mix.current += (((hot || steady) ? 1 : 0) - mix.current) * Math.min(1, delta * 2.4)
    clock.current += delta
    if (packet.current) {
      const travel = hot ? (Math.sin(clock.current * 1.4) * 0.5 + 0.5) : mix.current
      packet.current.position.y = -0.16 + travel * 0.32
    }
  })

  return (
    <group>
      <Ground />
      <RoundedBox args={[0.34, 0.52, 0.22]} radius={0.018} smoothness={2}>
        <Ceramic />
      </RoundedBox>
      {[0, 1, 2, 3].map((bay) => (
        <mesh key={bay} position={[0, 0.16 - bay * 0.1, 0.112]}>
          <boxGeometry args={[0.24, 0.032, 0.008]} />
          <Inset />
        </mesh>
      ))}
      {[0, 1, 2].map((lamp) => (
        <mesh key={lamp} position={[0.2, 0.16 - lamp * 0.12, 0.114]} userData={{ seam: true, lamp: true, phase: lamp }}>
          <boxGeometry args={[0.02, 0.02, 0.008]} />
          <Seam />
        </mesh>
      ))}
      <RoundedBox args={[0.16, 0.28, 0.16]} radius={0.014} smoothness={2} position={[0.32, -0.04, 0]}>
        <Ceramic />
      </RoundedBox>
      <mesh position={[0.2, -0.04, 0]}>
        <boxGeometry args={[0.1, 0.02, 0.02]} />
        <Inset />
      </mesh>
      <group ref={packet} position={[0.32, -0.16, 0.09]}>
        <mesh userData={{ seam: true }}>
          <boxGeometry args={[0.07, 0.035, 0.03]} />
          <Seam />
        </mesh>
      </group>
    </group>
  )
}

function GovernShape({ focusRef, hoverRef }) {
  const marks = useRef([])
  const mix = useRef(0)

  useFrame((_, delta) => {
    const focus = focusRef.current
    const hot = focus === 3 || focus >= 4 || hoverRef.current === 'govern'
    mix.current += ((hot ? 1 : 0) - mix.current) * Math.min(1, delta * 3.2)
    const rest = [-0.2, 0.05, 0.22]
    const formed = [-0.16, 0, 0.16]
    marks.current.forEach((mark, index) => {
      if (!mark) return
      mark.position.x = rest[index] + (formed[index] - rest[index]) * mix.current
    })
  })

  return (
    <group>
      <Ground />
      <RoundedBox args={[0.34, 0.44, 0.04]} radius={0.008} smoothness={2} position={[-0.04, 0.04, -0.04]} rotation={[0, 0.2, 0.05]}>
        <Inset />
      </RoundedBox>
      <RoundedBox args={[0.36, 0.46, 0.04]} radius={0.008} smoothness={2} position={[0.02, 0.02, 0.02]}>
        <Ceramic />
      </RoundedBox>
      {[0.12, 0.05, -0.02].map((y, index) => (
        <mesh key={y} position={[0.02, y, 0.05]}>
          <boxGeometry args={[index === 2 ? 0.16 : 0.22, 0.012, 0.006]} />
          <Inset />
        </mesh>
      ))}
      <mesh position={[0.08, -0.08, 0.05]} userData={{ seam: true }}>
        <boxGeometry args={[0.05, 0.05, 0.008]} />
        <Seam />
      </mesh>
      <mesh position={[0, -0.3, 0]} rotation={[0, 0, 0]}>
        <boxGeometry args={[0.5, 0.018, 0.018]} />
        <Inset />
      </mesh>
      {[0, 1, 2].map((index) => (
        <mesh
          key={index}
          ref={(node) => {
            marks.current[index] = node
          }}
          position={[index === 0 ? -0.2 : index === 1 ? 0.05 : 0.22, -0.3, 0.02]}
          userData={{ seam: true }}
        >
          <boxGeometry args={[0.055, 0.055, 0.03]} />
          <Seam />
        </mesh>
      ))}
    </group>
  )
}

const SHAPES = {
  talent: TalentShape,
  build: BuildShape,
  operate: OperateShape,
  govern: GovernShape,
}

function Core() {
  return (
    <group>
      <Ground />
      <RoundedBox args={[0.7, 0.08, 0.46]} radius={0.016} smoothness={2} position={[0, -0.18, 0]}>
        <Plate />
      </RoundedBox>
      <RoundedBox args={[0.66, 0.08, 0.42]} radius={0.014} smoothness={2} position={[0, -0.05, 0]}>
        <Plate />
      </RoundedBox>
      <RoundedBox args={[0.58, 0.075, 0.36]} radius={0.014} smoothness={2} position={[0, 0.08, 0]}>
        <Plate />
      </RoundedBox>
      <RoundedBox args={[0.4, 0.05, 0.24]} radius={0.01} smoothness={2} position={[0, 0.18, 0]}>
        <Plate />
      </RoundedBox>
      <mesh position={[0, 0, 0.2]} userData={{ seam: true, spine: true }}>
        <boxGeometry args={[0.028, 0.4, 0.018]} />
        <Seam />
      </mesh>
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

const Field = memo(function Field({ focusRef, hoverRef, pointerRef, anchorsRef, socketsRef, portsRef, onSelect, simple }) {
  const rig = useRef(null)
  const nodes = useRef([])
  const phaseRef = useRef(0)
  const time = useRef(0)

  useFrame((_, delta) => {
    const step = Math.min(delta, 0.05)
    time.current += step
    phaseRef.current = (phaseRef.current + step * 0.18) % 1

    if (rig.current) {
      const px = pointerRef.current.x
      const py = pointerRef.current.y
      const targetY = 0.12 + px * 0.06
      const targetX = -0.08 + py * -0.04
      rig.current.rotation.y += (targetY - rig.current.rotation.y) * 0.06
      rig.current.rotation.x += (targetX - rig.current.rotation.x) * 0.06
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
      const scale = group.scale.x + (targetScale - group.scale.x) * 0.08
      group.scale.set(scale, scale, scale)
      group.position.z += ((hot ? 0.1 : 0) - group.position.z) * 0.08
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
        <Core />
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
        const Shape = SHAPES[node.id]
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
            <Shape focusRef={focusRef} hoverRef={hoverRef} />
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

export default function HeroNetwork({ activeScene, onSelect, playing = true, simple = false }) {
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
        <Field
          focusRef={focusRef}
          hoverRef={hoverRef}
          pointerRef={pointerRef}
          anchorsRef={anchorsRef}
          socketsRef={socketsRef}
          portsRef={portsRef}
          onSelect={onSelect}
          simple={simple}
        />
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

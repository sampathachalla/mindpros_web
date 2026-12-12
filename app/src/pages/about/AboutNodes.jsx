import { useEffect, useMemo, useRef, useState } from 'react'
import { Canvas, useThree } from '@react-three/fiber'
import { Quaternion, Vector3 } from 'three'
import { canUseWebGL } from './useAboutMode'

const NODE_LAYOUT = [
  { id: 'people', position: [-1.45, 0.22, 0] },
  { id: 'system', position: [0, -0.18, 0.2] },
  { id: 'program', position: [1.45, 0.28, 0] },
]

const GL = {
  antialias: true,
  alpha: true,
  powerPreference: 'high-performance',
}

function connectorPose(start, end) {
  const from = new Vector3(...start)
  const to = new Vector3(...end)
  const mid = from.clone().add(to).multiplyScalar(0.5)
  const direction = to.clone().sub(from).normalize()
  const quaternion = new Quaternion().setFromUnitVectors(new Vector3(0, 1, 0), direction)
  return { mid, quaternion, length: from.distanceTo(to) }
}

function NodeScene({ lit }) {
  const { invalidate } = useThree()
  const links = useMemo(
    () => [
      connectorPose(NODE_LAYOUT[0].position, NODE_LAYOUT[1].position),
      connectorPose(NODE_LAYOUT[1].position, NODE_LAYOUT[2].position),
    ],
    [],
  )

  useEffect(() => {
    invalidate()
  }, [invalidate, lit])

  return (
    <>
      <ambientLight intensity={0.55} />
      <directionalLight position={[2.4, 3.2, 4]} intensity={1.15} />
      {links.map((link, index) => {
        const on = lit > index + 1
        return (
          <mesh key={NODE_LAYOUT[index].id} position={link.mid} quaternion={link.quaternion}>
            <cylinderGeometry args={[0.015, 0.015, link.length, 6]} />
            <meshBasicMaterial
              color={on ? '#7dd3fc' : '#334155'}
              transparent
              opacity={on ? 0.9 : 0.35}
            />
          </mesh>
        )
      })}
      {NODE_LAYOUT.map((node, index) => {
        const on = index < lit
        return (
          <mesh key={node.id} position={node.position}>
            <sphereGeometry args={[on ? 0.22 : 0.15, 24, 16]} />
            <meshStandardMaterial
              color={on ? '#e0f2fe' : '#94a3b8'}
              emissive={on ? '#38bdf8' : '#020617'}
              emissiveIntensity={on ? 0.55 : 0.04}
              roughness={0.38}
              metalness={0.08}
            />
          </mesh>
        )
      })}
    </>
  )
}

export function NodesSvg({ lit }) {
  const on = (index) => index < lit

  return (
    <svg className="about-nodes-svg" viewBox="0 0 320 160" aria-hidden="true">
      <line
        x1="64"
        y1="72"
        x2="160"
        y2="98"
        className={on(1) ? 'is-on' : ''}
      />
      <line
        x1="160"
        y1="98"
        x2="256"
        y2="66"
        className={on(2) ? 'is-on' : ''}
      />
      <circle cx="64" cy="72" r={on(0) ? 16 : 11} className={on(0) ? 'is-on' : ''} />
      <circle cx="160" cy="98" r={on(1) ? 16 : 11} className={on(1) ? 'is-on' : ''} />
      <circle cx="256" cy="66" r={on(2) ? 16 : 11} className={on(2) ? 'is-on' : ''} />
    </svg>
  )
}

export default function AboutNodes({ lit, reduced }) {
  const rootRef = useRef(null)
  const [near, setNear] = useState(false)
  const webgl = useMemo(() => canUseWebGL(), [])
  const showScene = near && webgl && !reduced

  useEffect(() => {
    const node = rootRef.current
    if (!node || typeof IntersectionObserver === 'undefined') {
      setNear(true)
      return undefined
    }

    const observer = new IntersectionObserver(
      ([entry]) => setNear(entry.isIntersecting),
      { rootMargin: '180px 0px' },
    )
    observer.observe(node)
    return () => observer.disconnect()
  }, [])

  return (
    <div ref={rootRef} className="about-nodes" aria-hidden="true">
      {showScene ? (
        <Canvas
          className="about-nodes-canvas"
          dpr={[1, 1.5]}
          frameloop="demand"
          gl={GL}
          camera={{ position: [0, 0.15, 4.4], fov: 34 }}
          onCreated={({ gl }) => {
            gl.setClearColor(0x000000, 0)
          }}
        >
          <NodeScene lit={lit} />
        </Canvas>
      ) : (
        <NodesSvg lit={lit} />
      )}
    </div>
  )
}

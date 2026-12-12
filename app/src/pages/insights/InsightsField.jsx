import { memo, useEffect, useRef } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { DoubleSide } from 'three'

const GL = { antialias: true, alpha: false, powerPreference: 'high-performance' }
const DPR = [1, 1.5]
const REST_Z = -0.45
const MAX_FORWARD = 0.85

const PLANES = [
  {
    id: 'slab-left',
    position: [-3.6, 0.15, -4.2],
    rotation: [0.04, 0.58, 0],
    size: [1.7, 2.15],
    opacity: 0.14,
  },
  {
    id: 'slab-right',
    position: [3.35, 0.05, -5.1],
    rotation: [-0.06, -0.46, 0],
    size: [2.05, 1.45],
    opacity: 0.11,
  },
  {
    id: 'slab-far',
    position: [0.35, -0.55, -7.4],
    rotation: [0.42, 0.06, 0],
    size: [3.3, 1.15],
    opacity: 0.09,
  },
]

const InsightField = memo(function InsightField({ progressRef, requestFrame }) {
  const fieldRef = useRef(null)
  const entryRef = useRef(0)
  const { invalidate } = useThree()

  useEffect(() => {
    invalidate()
    return requestFrame(invalidate)
  }, [invalidate, requestFrame])

  useEffect(() => {
    let frame = 0
    const started = performance.now()

    const step = (now) => {
      if (document.hidden) return
      const elapsed = Math.min(1, (now - started) / 780)
      entryRef.current = 1 - (1 - elapsed) ** 3
      invalidate()
      if (elapsed < 1) frame = window.requestAnimationFrame(step)
    }

    const onVisibility = () => {
      window.cancelAnimationFrame(frame)
      if (document.hidden) return
      invalidate()
      if (entryRef.current < 1) frame = window.requestAnimationFrame(step)
    }

    frame = window.requestAnimationFrame(step)
    document.addEventListener('visibilitychange', onVisibility)
    return () => {
      window.cancelAnimationFrame(frame)
      document.removeEventListener('visibilitychange', onVisibility)
    }
  }, [invalidate])

  useFrame(() => {
    const field = fieldRef.current
    if (!field) return
    let scroll = progressRef.current
    if (scroll < 0) scroll = 0
    if (scroll > 1) scroll = 1
    const travel = entryRef.current * 0.3 + scroll * 0.55
    const forward = travel > MAX_FORWARD ? MAX_FORWARD : travel
    field.position.z = REST_Z + forward
    field.position.y = forward * 0.045
  })

  return (
    <>
      <perspectiveCamera
        makeDefault
        fov={40}
        near={0.1}
        far={48}
        position={[0, 3.6, 8.2]}
        rotation={[-0.52, 0, 0]}
      />
      <color attach="background" args={['#060b18']} />
      <fog attach="fog" args={['#060b18', 9, 24]} />
      <ambientLight intensity={0.42} />
      <directionalLight position={[4.5, 6.5, 3.5]} intensity={1.05} />
      <group ref={fieldRef} position={[0, 0, REST_Z]}>
        <gridHelper args={[64, 32, '#1a4f7a', '#123049']} position={[0, -1.45, -4]} />
        {PLANES.map((plane) => (
          <mesh
            key={plane.id}
            position={plane.position}
            rotation={plane.rotation}
          >
            <planeGeometry args={plane.size} />
            <meshStandardMaterial
              color="#9ec9f6"
              emissive="#5aa9f0"
              emissiveIntensity={0.12}
              transparent
              opacity={plane.opacity}
              roughness={0.62}
              metalness={0}
              depthWrite={false}
              side={DoubleSide}
            />
          </mesh>
        ))}
      </group>
    </>
  )
})

export default function InsightsField({ progressRef, requestFrame }) {
  return (
    <Canvas dpr={DPR} frameloop="demand" gl={GL}>
      <InsightField progressRef={progressRef} requestFrame={requestFrame} />
    </Canvas>
  )
}

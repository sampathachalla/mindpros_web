import { memo, useEffect, useRef } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { DoubleSide } from 'three'

const GL = { antialias: true, alpha: false, powerPreference: 'high-performance' }
const DPR = [1, 1.5]

const CENTERS = [0.3, 0.5, 0.7, 0.9]

const PLANES = [
  { id: 'field-a', position: [-2.55, 0.35, -2.4], rotation: 0.22 },
  { id: 'field-b', position: [-0.85, 0.2, -3.15], rotation: 0.08 },
  { id: 'field-c', position: [0.85, 0.2, -3.15], rotation: -0.08 },
  { id: 'field-d', position: [2.55, 0.35, -2.4], rotation: -0.22 },
]

const OperatingField = memo(function OperatingField({ progressRef, requestFrame }) {
  const gridRef = useRef(null)
  const panelsRef = useRef(null)
  const materialsRef = useRef([])
  const { invalidate } = useThree()

  useEffect(() => {
    invalidate()
    return requestFrame(invalidate)
  }, [invalidate, requestFrame])

  useFrame(() => {
    const t = progressRef.current

    if (gridRef.current) gridRef.current.position.set(0, -1.25 + t * 0.35, t * 4.1)
    if (panelsRef.current) panelsRef.current.position.set(0, t * 0.35, t * 5.55)

    const establish = t < 0.16 ? t / 0.16 : 1
    const materials = materialsRef.current

    for (let index = 0; index < materials.length; index += 1) {
      const material = materials[index]
      if (!material) continue
      const distance = Math.abs(t - CENTERS[index])
      const focused = distance >= 0.22 ? 0 : 1 - distance / 0.22
      const lifted = focused > 0.08 ? focused : 0.08
      const peak = (1 - establish) * 0.22 + establish * lifted
      material.opacity = 0.05 + peak * 0.34
      material.emissiveIntensity = 0.03 + peak * 0.95
    }
  })

  return (
    <>
      <perspectiveCamera
        makeDefault
        fov={32}
        near={0.1}
        far={40}
        position={[0, 1.55, 10.2]}
        rotation={[0.11, 0, 0]}
      />
      <color attach="background" args={['#060b18']} />
      <fog attach="fog" args={['#060b18', 7, 20]} />
      <ambientLight intensity={0.4} />
      <directionalLight position={[5, 6, 4]} intensity={1.15} />
      <gridHelper ref={gridRef} args={[36, 36, '#1a4f7a', '#123049']} />
      <group ref={panelsRef}>
        {PLANES.map((plane, index) => (
          <mesh
            key={plane.id}
            position={plane.position}
            rotation={[0, plane.rotation, 0]}
            renderOrder={index}
          >
            <planeGeometry args={[1.65, 2.35]} />
            <meshStandardMaterial
              ref={(node) => {
                materialsRef.current[index] = node
              }}
              color="#9ec9f6"
              emissive="#5aa9f0"
              transparent
              opacity={0.12}
              emissiveIntensity={0.08}
              roughness={0.42}
              metalness={0.04}
              depthWrite={false}
              side={DoubleSide}
            />
          </mesh>
        ))}
      </group>
    </>
  )
})

export default function ClientsStage({ progressRef, requestFrame }) {
  return (
    <Canvas
      dpr={DPR}
      frameloop="demand"
      gl={GL}
    >
      <OperatingField progressRef={progressRef} requestFrame={requestFrame} />
    </Canvas>
  )
}

import { useEffect, useLayoutEffect, useMemo, useRef } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { Html } from '@react-three/drei'
import * as THREE from 'three'
import { OFFICES } from '../contactContent'
import { facingRotation, landPoints, latLonToVec3 } from '../globeData'

const RADIUS = 1
const WIDE = { ...facingRotation(28, -55), distance: 5.4 }
const FOCUS_DISTANCE = 3.3
const DRAG_LIMIT = 0.9
const HQ = OFFICES.find((office) => office.hq) ?? OFFICES[0]

function damp(current, target, lambda, delta) {
  return THREE.MathUtils.damp(current, target, lambda, delta)
}

function LandDots() {
  const meshRef = useRef(null)
  const points = useMemo(() => landPoints(), [])

  useLayoutEffect(() => {
    const mesh = meshRef.current
    if (!mesh) return
    const dummy = new THREE.Object3D()
    const origin = new THREE.Vector3()
    points.forEach(([lat, lon], index) => {
      dummy.position.set(...latLonToVec3(lat, lon, RADIUS * 1.002))
      dummy.lookAt(origin)
      dummy.updateMatrix()
      mesh.setMatrixAt(index, dummy.matrix)
    })
    mesh.instanceMatrix.needsUpdate = true
  }, [points])

  return (
    <instancedMesh ref={meshRef} args={[undefined, undefined, points.length]}>
      <circleGeometry args={[0.0085, 6]} />
      <meshBasicMaterial color="#7cc4ff" side={THREE.DoubleSide} toneMapped={false} />
    </instancedMesh>
  )
}

function Arc({ from, to, progressRef }) {
  const line = useMemo(() => {
    const start = new THREE.Vector3(...latLonToVec3(from.lat, from.lon, RADIUS))
    const end = new THREE.Vector3(...latLonToVec3(to.lat, to.lon, RADIUS))
    const lift = 1 + start.distanceTo(end) * 0.55
    const mid = start.clone().add(end).multiplyScalar(0.5).normalize().multiplyScalar(RADIUS * lift)
    const curve = new THREE.QuadraticBezierCurve3(start, mid, end)
    const geometry = new THREE.BufferGeometry().setFromPoints(curve.getPoints(64))
    const material = new THREE.LineBasicMaterial({
      color: '#4ea8ff',
      transparent: true,
      opacity: 0.9,
      toneMapped: false,
    })
    return new THREE.Line(geometry, material)
  }, [from, to])

  useEffect(
    () => () => {
      line.geometry.dispose()
      line.material.dispose()
    },
    [line],
  )

  useFrame(() => {
    const drawn = THREE.MathUtils.clamp((progressRef.current - 0.35) / 0.5, 0, 1)
    line.geometry.setDrawRange(0, Math.round(drawn * 65))
  })

  return <primitive object={line} />
}

function Pin({ office, active, globeRef }) {
  const groupRef = useRef(null)
  const position = useMemo(() => latLonToVec3(office.lat, office.lon, RADIUS), [office])
  const quaternion = useMemo(
    () =>
      new THREE.Quaternion().setFromUnitVectors(
        new THREE.Vector3(0, 0, 1),
        new THREE.Vector3(...position).normalize(),
      ),
    [position],
  )
  const { invalidate } = useThree()

  useFrame((_, delta) => {
    const group = groupRef.current
    if (!group) return
    const target = active ? 1.6 : 1
    const next = damp(group.scale.x, target, 8, delta)
    group.scale.setScalar(next)
    if (Math.abs(next - target) > 0.002) invalidate()
  })

  return (
    <group ref={groupRef} position={position} quaternion={quaternion}>
      <mesh position={[0, 0, 0.018]}>
        <sphereGeometry args={[0.016, 16, 16]} />
        <meshBasicMaterial color={office.hq ? '#ffffff' : '#bfe3ff'} toneMapped={false} />
      </mesh>
      <mesh>
        <ringGeometry args={[0.024, 0.032, 32]} />
        <meshBasicMaterial
          color="#4ea8ff"
          transparent
          opacity={active ? 0.95 : 0.55}
          side={THREE.DoubleSide}
          toneMapped={false}
        />
      </mesh>
      <Html
        position={[0, 0, 0.05]}
        center
        occlude={[globeRef]}
        zIndexRange={[20, 0]}
        className="og-label-anchor"
      >
        <span className={`og-label${active ? ' is-active' : ''}`} aria-hidden="true">
          {office.name}
        </span>
      </Html>
    </group>
  )
}

function Globe({ activeId, progressRef, invalidateRef }) {
  const rigRef = useRef(null)
  const globeRef = useRef(null)
  const drag = useRef({ active: false, lastX: 0, lastY: 0, x: 0, y: 0 })
  const { gl, invalidate } = useThree()
  const active = OFFICES.find((office) => office.id === activeId) ?? HQ
  const focus = useMemo(() => facingRotation(active.lat, active.lon), [active])

  useEffect(() => {
    invalidateRef.current = invalidate
    return () => {
      invalidateRef.current = null
    }
  }, [invalidate, invalidateRef])

  useEffect(() => {
    invalidate()
  }, [focus, invalidate])

  useEffect(() => {
    const element = gl.domElement
    const state = drag.current
    const onDown = (event) => {
      state.active = true
      state.lastX = event.clientX
      state.lastY = event.clientY
      element.setPointerCapture?.(event.pointerId)
    }
    const onMove = (event) => {
      if (!state.active) return
      state.x = THREE.MathUtils.clamp(state.x + (event.clientX - state.lastX) * 0.006, -DRAG_LIMIT, DRAG_LIMIT)
      state.y = THREE.MathUtils.clamp(state.y + (event.clientY - state.lastY) * 0.004, -0.5, 0.5)
      state.lastX = event.clientX
      state.lastY = event.clientY
      invalidate()
    }
    const onUp = () => {
      state.active = false
      invalidate()
    }
    element.addEventListener('pointerdown', onDown)
    element.addEventListener('pointermove', onMove)
    element.addEventListener('pointerup', onUp)
    element.addEventListener('pointercancel', onUp)
    return () => {
      element.removeEventListener('pointerdown', onDown)
      element.removeEventListener('pointermove', onMove)
      element.removeEventListener('pointerup', onUp)
      element.removeEventListener('pointercancel', onUp)
    }
  }, [gl, invalidate])

  useFrame(({ camera }, delta) => {
    const rig = rigRef.current
    if (!rig) return
    const state = drag.current
    if (!state.active) {
      state.x = damp(state.x, 0, 2.5, delta)
      state.y = damp(state.y, 0, 2.5, delta)
    }
    const p = THREE.MathUtils.smoothstep(progressRef.current, 0, 1)
    const targetX = THREE.MathUtils.lerp(WIDE.x, focus.x, p) + state.y
    const targetY = THREE.MathUtils.lerp(WIDE.y, focus.y, p) + state.x
    const targetZ = THREE.MathUtils.lerp(WIDE.distance, FOCUS_DISTANCE, p)

    rig.rotation.x = damp(rig.rotation.x, targetX, 4, delta)
    rig.rotation.y = damp(rig.rotation.y, targetY, 4, delta)
    camera.position.z = damp(camera.position.z, targetZ, 4, delta)

    const settling =
      Math.abs(rig.rotation.x - targetX) > 0.0005 ||
      Math.abs(rig.rotation.y - targetY) > 0.0005 ||
      Math.abs(camera.position.z - targetZ) > 0.002 ||
      Math.abs(state.x) > 0.0005 ||
      Math.abs(state.y) > 0.0005
    if (settling) invalidate()
  })

  return (
    <group ref={rigRef} rotation={[WIDE.x, WIDE.y, 0]}>
      <mesh ref={globeRef}>
        <sphereGeometry args={[RADIUS, 64, 64]} />
        <meshStandardMaterial color="#0a1730" roughness={0.85} metalness={0.1} />
      </mesh>
      <mesh scale={1.08}>
        <sphereGeometry args={[RADIUS, 48, 48]} />
        <meshBasicMaterial
          color="#1f6fd6"
          transparent
          opacity={0.08}
          side={THREE.BackSide}
          toneMapped={false}
        />
      </mesh>
      <LandDots />
      {OFFICES.filter((office) => office.id !== HQ.id).map((office) => (
        <Arc key={office.id} from={HQ} to={office} progressRef={progressRef} />
      ))}
      {OFFICES.map((office) => (
        <Pin key={office.id} office={office} active={office.id === active.id} globeRef={globeRef} />
      ))}
    </group>
  )
}

export default function GlobeScene({ activeId, live, progressRef, invalidateRef }) {
  return (
    <Canvas
      className="og-canvas"
      dpr={[1, 1.75]}
      frameloop={live ? 'demand' : 'never'}
      camera={{ position: [0, 0, WIDE.distance], fov: 35, near: 0.1, far: 50 }}
      gl={{ antialias: true, alpha: true, powerPreference: 'high-performance' }}
      aria-hidden="true"
    >
      <ambientLight intensity={0.55} />
      <directionalLight position={[-3, 2, 4]} intensity={1.4} color="#9fd0ff" />
      <Globe activeId={activeId} progressRef={progressRef} invalidateRef={invalidateRef} />
    </Canvas>
  )
}

// Real-time 3D view of a scene's Blender export (GLB). It opens through the
// exported Blender camera, uses the exported lights, and lets the visitor drag
// to orbit around the model. Zoom and pan are off so page scrolling still works.
// Loaded lazily by CinematicRenderer, so three.js is only fetched for scenes
// that publish a model. Any load or WebGL error leaves the poster still showing.
import { Component, Suspense, useLayoutEffect, useMemo, useRef } from 'react'
import { Canvas, useThree } from '@react-three/fiber'
import { OrbitControls, useGLTF } from '@react-three/drei'
import { ACESFilmicToneMapping, Box3, PMREMGenerator, Vector3 } from 'three'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { sceneStats, recordError } from '../../devtools/runtimeStats'

const BLENDER_ASPECT = 16 / 9

class ModelErrorBoundary extends Component {
  constructor(props) {
    super(props)
    this.state = { failed: false }
  }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  componentDidCatch(error) {
    recordError(this.props.sceneId, `model: ${error?.message ?? error}`)
  }

  render() {
    return this.state.failed ? null : this.props.children
  }
}

// Soft studio reflections generated locally (no HDR download).
function StudioEnvironment({ intensity }) {
  const { gl, scene } = useThree()
  useLayoutEffect(() => {
    const pmrem = new PMREMGenerator(gl)
    const env = pmrem.fromScene(new RoomEnvironment(), 0.04).texture
    scene.environment = env
    scene.environmentIntensity = intensity
    return () => {
      scene.environment = null
      env.dispose()
      pmrem.dispose()
    }
  }, [gl, scene, intensity])
  return null
}

function Model({ src, cameraName, sceneId, onReady }) {
  const gltf = useGLTF(src, false, false)
  const { camera, size, invalidate } = useThree()
  const controlsRef = useRef(null)

  // Blender camera pose, and the orbit target: the point on its view axis
  // nearest the model's centre.
  const view = useMemo(() => {
    gltf.scene.updateMatrixWorld(true)
    const source = gltf.cameras.find((c) => c.name === cameraName) ?? gltf.cameras[0] ?? null
    const center = new Box3().setFromObject(gltf.scene).getCenter(new Vector3())
    if (!source) {
      return { position: center.clone().add(new Vector3(0, 0.4, 2)), target: center, fov: 50 }
    }
    const position = source.getWorldPosition(new Vector3())
    const forward = source.getWorldDirection(new Vector3())
    const distance = Math.max(0.3, center.clone().sub(position).dot(forward))
    return { position, target: position.clone().addScaledVector(forward, distance), fov: source.fov, near: source.near, far: source.far }
  }, [gltf, cameraName])

  useLayoutEffect(() => {
    // Keep Blender's horizontal framing on narrower screens.
    const aspect = size.width / Math.max(1, size.height)
    const vFov = (view.fov * Math.PI) / 180
    const hHalf = Math.atan(Math.tan(vFov / 2) * BLENDER_ASPECT)
    const fitV = aspect < BLENDER_ASPECT ? 2 * Math.atan(Math.tan(hHalf) / aspect) : vFov
    camera.fov = Math.min(100, (fitV * 180) / Math.PI)
    camera.near = view.near ?? 0.05
    camera.far = view.far ?? 50
    camera.position.copy(view.position)
    camera.lookAt(view.target)
    camera.updateProjectionMatrix()
    if (controlsRef.current) {
      controlsRef.current.target.copy(view.target)
      controlsRef.current.update()
    }
    invalidate()
  }, [camera, size.width, size.height, view, invalidate])

  useLayoutEffect(() => {
    Object.assign(sceneStats(sceneId), { renderer: 'model', camera: cameraName ?? null })
    onReady?.()
  }, [sceneId, cameraName, onReady])

  return (
    <>
      <primitive object={gltf.scene} />
      <OrbitControls
        ref={controlsRef}
        makeDefault
        enableDamping
        dampingFactor={0.08}
        enableZoom={false}
        enablePan={false}
        rotateSpeed={0.5}
        minPolarAngle={Math.PI * 0.2}
        maxPolarAngle={Math.PI * 0.55}
      />
    </>
  )
}

export default function ModelRenderer({ sceneId, model, onReady }) {
  return (
    <ModelErrorBoundary sceneId={sceneId}>
      <Canvas
        className="absolute inset-0"
        frameloop="demand"
        dpr={[1, 1.5]}
        gl={{ antialias: true, powerPreference: 'high-performance' }}
        onCreated={({ gl }) => {
          gl.toneMapping = ACESFilmicToneMapping
          gl.toneMappingExposure = 1
        }}
        camera={{ fov: 50, position: [0, 1, 2] }}
      >
        <color attach="background" args={['#05070b']} />
        <StudioEnvironment intensity={0.35} />
        <Suspense fallback={null}>
          <Model src={model.src} cameraName={model.camera} sceneId={sceneId} onReady={onReady} />
        </Suspense>
      </Canvas>
    </ModelErrorBoundary>
  )
}

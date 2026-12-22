// Real-time 3D view of a scene's Blender export (GLB). It opens through the
// exported Blender camera, uses the exported lights, and lets the visitor drag
// to orbit slightly around the model. Zoom and pan are off so page scrolling still works.
// Loaded lazily by CinematicRenderer, so three.js is only fetched for scenes
// that publish a model. Any load or WebGL error leaves the poster still showing.
import { Component, Suspense, useLayoutEffect, useMemo, useRef } from 'react'
import { Canvas, useThree } from '@react-three/fiber'
import { OrbitControls, useGLTF } from '@react-three/drei'
import { AgXToneMapping, Box3, PMREMGenerator, Spherical, Vector3 } from 'three'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { sceneStats, recordError } from '../../devtools/runtimeStats'

const BLENDER_ASPECT = 16 / 9
// Blender's glTF export converts watts to lumens (x683), which overexposes the
// scene here. Undo that; 1.5 is matched by eye to the Blender still.
const LIGHT_SCALE = 1.5 / 683
// Furthest drag from the Blender view that still keeps the set's edges hidden.
const ORBIT = (12 * Math.PI) / 180
// The model is Draco-compressed; its decoder is served from public/draco.
const DRACO_PATH = `${import.meta.env.BASE_URL}draco/`
// Values from MP_Material_Library v002 that the glTF export loses.
const TEXTILE_SHEEN = 0.04
const GRILLE = { name: 'MPL_Spark_Grille_Perforated', color: [0.57, 0.434, 0.233], roughness: 0.34 }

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

function Model({ src, cameraName, shiftY = 0, sceneId, onReady }) {
  const gltf = useGLTF(src, DRACO_PATH, false)
  const { camera, size, invalidate } = useThree()
  const controlsRef = useRef(null)

  useLayoutEffect(() => {
    gltf.scene.traverse((o) => {
      if (o.isLight) {
        o.userData.exportedIntensity ??= o.intensity
        o.intensity = o.userData.exportedIntensity * LIGHT_SCALE
      }
      const material = o.material
      if (material?.sheen) material.sheen = TEXTILE_SHEEN
      if (material?.name === GRILLE.name) {
        material.color.setRGB(...GRILLE.color)
        material.roughness = GRILLE.roughness
      }
    })
    invalidate()
  }, [gltf, invalidate])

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
  const orbit = useMemo(() => new Spherical().setFromVector3(view.position.clone().sub(view.target)), [view])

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
    // Blender's vertical lens shift (a fraction of the frame width), which glTF cannot store.
    const frameWidth = Math.min(size.width, size.height * BLENDER_ASPECT)
    camera.setViewOffset(size.width, size.height, 0, -shiftY * frameWidth, size.width, size.height)
    camera.updateProjectionMatrix()
    if (controlsRef.current) {
      controlsRef.current.target.copy(view.target)
      controlsRef.current.update()
    }
    invalidate()
  }, [camera, size.width, size.height, view, shiftY, invalidate])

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
        minAzimuthAngle={orbit.theta - ORBIT}
        maxAzimuthAngle={orbit.theta + ORBIT}
        minPolarAngle={orbit.phi - ORBIT / 2}
        maxPolarAngle={orbit.phi + ORBIT / 4}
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
          gl.toneMapping = AgXToneMapping // same view transform as the Blender renders
          gl.toneMappingExposure = 1
        }}
        camera={{ fov: 50, position: [0, 1, 2] }}
      >
        <color attach="background" args={['#05070b']} />
        <StudioEnvironment intensity={0.12} />
        <Suspense fallback={null}>
          <Model src={model.src} cameraName={model.camera} shiftY={model.shift_y} sceneId={sceneId} onReady={onReady} />
        </Suspense>
      </Canvas>
    </ModelErrorBoundary>
  )
}

// /dev/review: close-up assets approved by the owner. Development only (mounted by DevRoutes),
// so these files never reach the production build.
// The Cycles stills show the real look; the 3D view is the exported GLB for checking shape from any side
// (glTF drops Blender's procedural bump and thin-film detail, so its materials are simpler).
import { Component, Suspense, useLayoutEffect, useMemo, useState } from 'react'
import { Canvas, useThree } from '@react-three/fiber'
import { OrbitControls, useGLTF } from '@react-three/drei'
import { AgXToneMapping, Box3, PMREMGenerator, Vector3 } from 'three'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { reviewItems } from './reviewItems'

const files = import.meta.glob('./assets/**/*.{jpg,glb}', { query: '?url', import: 'default', eager: true })
const file = (folder, name) => files[`./assets/${folder}/${name}`]

class ViewerBoundary extends Component {
  constructor(props) {
    super(props)
    this.state = { error: null }
  }

  static getDerivedStateFromError(error) {
    return { error }
  }

  render() {
    if (this.state.error) {
      return <p className="p-6 font-mono text-xs text-rose-300">3D view failed: {String(this.state.error?.message ?? this.state.error)}</p>
    }
    return this.props.children
  }
}

function Studio() {
  const { gl, scene } = useThree()
  useLayoutEffect(() => {
    const pmrem = new PMREMGenerator(gl)
    const env = pmrem.fromScene(new RoomEnvironment(), 0.04).texture
    scene.environment = env
    scene.environmentIntensity = 0.5
    return () => {
      scene.environment = null
      env.dispose()
      pmrem.dispose()
    }
  }, [gl, scene])
  return null
}

function Model({ src }) {
  const gltf = useGLTF(src)
  const { camera, invalidate } = useThree()
  const fit = useMemo(() => {
    const box = new Box3().setFromObject(gltf.scene)
    return { center: box.getCenter(new Vector3()), radius: box.getSize(new Vector3()).length() / 2 }
  }, [gltf])

  useLayoutEffect(() => {
    camera.near = fit.radius / 100
    camera.far = fit.radius * 50
    camera.position.copy(fit.center).add(new Vector3(1.1, 0.9, 1.6).multiplyScalar(fit.radius * 1.15))
    camera.lookAt(fit.center)
    camera.updateProjectionMatrix()
    invalidate()
  }, [camera, fit, invalidate])

  return (
    <>
      <primitive object={gltf.scene} />
      <OrbitControls makeDefault target={fit.center} enableDamping dampingFactor={0.1} minDistance={fit.radius * 0.15} maxDistance={fit.radius * 6} />
    </>
  )
}

function Viewer({ src }) {
  return (
    // data-lenis-prevent: wheel zooms the model instead of scrolling the page
    <div data-lenis-prevent className="relative aspect-video w-full overflow-hidden rounded-lg border border-white/10 bg-[#05070b]">
      <ViewerBoundary>
        <Canvas
          frameloop="demand"
          dpr={[1, 1.5]}
          camera={{ fov: 35 }}
          onCreated={({ gl }) => {
            gl.toneMapping = AgXToneMapping
          }}
        >
          <color attach="background" args={['#05070b']} />
          <Studio />
          <directionalLight position={[-2, 3, 2]} intensity={1.6} />
          <directionalLight position={[2, -1, -2]} intensity={0.4} color="#9fb8ff" />
          <Suspense fallback={null}>
            <Model src={src} />
          </Suspense>
        </Canvas>
      </ViewerBoundary>
      <p className="pointer-events-none absolute bottom-2 left-3 font-mono text-[11px] text-slate-400">Drag to orbit · wheel to zoom · right-drag to pan</p>
    </div>
  )
}

function Item({ item, onOpen }) {
  const [show3d, setShow3d] = useState(false)
  const ref = file(item.folder, 'reference.jpg')
  return (
    <section className="border-t border-white/10 py-10">
      <header className="flex flex-wrap items-baseline gap-x-4 gap-y-1">
        <h2 className="text-2xl font-semibold text-white">{item.id} · {item.title}</h2>
        <span className="font-mono text-sm text-slate-400">{item.version}</span>
        <span className="rounded-full border border-emerald-300/40 px-3 py-0.5 text-xs text-emerald-200">{item.status}</span>
      </header>
      <p className="mt-2 text-slate-300">{item.use}</p>
      <ul className="mt-4 max-w-3xl list-disc space-y-1 pl-5 text-sm text-slate-300">
        {item.notes.map((n) => <li key={n}>{n}</li>)}
      </ul>

      <div className="mt-6 grid gap-4 md:grid-cols-2">
        <figure>
          <button type="button" onClick={() => onOpen(ref, item.reference ?? 'Reference image')} className="block w-full">
            <img src={ref} alt={`${item.id} reference`} className="aspect-video w-full rounded-lg border border-white/10 object-contain" />
          </button>
          <figcaption className="mt-1 text-xs text-slate-400">{item.reference ?? 'Reference image'}</figcaption>
        </figure>
        <figure>
          {show3d
            ? <Viewer src={file(item.folder, 'model.glb')} />
            : (
              <button type="button" onClick={() => setShow3d(true)}
                className="flex aspect-video w-full items-center justify-center rounded-lg border border-white/10 bg-[#05070b] text-sm text-sky-300 hover:bg-white/5">
                Open the 3D model
              </button>
            )}
          <figcaption className="mt-1 text-xs text-slate-400">3D model (GLB): shape from any side; materials simpler than the renders</figcaption>
        </figure>
      </div>

      <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {item.stills.map(([name, caption]) => {
          const src = file(item.folder, `${name}.jpg`)
          return (
            <figure key={name}>
              <button type="button" onClick={() => onOpen(src, caption)} className="block w-full">
                <img src={src} alt={caption} loading="lazy" className="aspect-video w-full rounded-lg border border-white/10 object-cover transition hover:border-sky-300/60" />
              </button>
              <figcaption className="mt-1 text-xs text-slate-400">{caption} · Cycles</figcaption>
            </figure>
          )
        })}
      </div>
    </section>
  )
}

export default function AssetReview() {
  const [open, setOpen] = useState(null)
  return (
    <main className="min-h-screen bg-[#07090d] px-6 py-10 text-slate-200 lg:px-12">
      <h1 className="text-3xl font-semibold text-white">Approved close-up assets</h1>
      <p className="mt-2 max-w-3xl text-sm text-slate-400">
        Development page, not part of the website. Click a picture to enlarge it.
      </p>
      {reviewItems.map((item) => <Item key={item.id} item={item} onOpen={(src, caption) => setOpen({ src, caption })} />)}
      {open && (
        <button type="button" onClick={() => setOpen(null)} aria-label="Close"
          className="fixed inset-0 z-50 flex flex-col items-center justify-center gap-3 bg-black/90 p-6">
          <img src={open.src} alt={open.caption} className="max-h-[88vh] max-w-full rounded-lg" />
          <span className="text-sm text-slate-300">{open.caption} · click to close</span>
        </button>
      )}
    </main>
  )
}

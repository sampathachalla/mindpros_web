// LCG07 · Development page for the owner (/dev/lcg/07/parts): the left
// monitor's parts one at a time, close up. Drag to turn, scroll to zoom.
import { Suspense, useState } from 'react'
import { Canvas } from '@react-three/fiber'
import { Environment, Lightformer, OrbitControls } from '@react-three/drei'
import { PLACES } from './world/board'
import { MODULES, MonitorBezel, NODES, Pane, Part } from './world/parts'

const row = (file, shows, step) => shows.map((show, i) => (
  <Part key={i} file={file} show={show} position={[(i - (shows.length - 1) / 2) * step, 0, 0]} />
))

// [name, distance of the camera, content]
const VIEWS = [
  ['Contract processor', 1, <Part key="p" file="processor" />],
  ['Credential modules', 1.5, row('module', MODULES, 0.32)],
  ['Delivery nodes', 1, row('node', NODES, 0.2)],
  ['Glass and frame', 4, <group key="g"><MonitorBezel />{[0.3, 0.6, 0.9].map((z) => <group key={z} position-z={z}><Pane /></group>)}</group>],
  ['Whole board', 6.5, (
    <group key="b">
      <Part file="board" />
      <Part file="processor" position={[...PLACES.processor, 0]} />
      {PLACES.modules.map((at, i) => <Part key={`m${i}`} file="module" show={MODULES[i]} position={[...at, 0]} />)}
      {PLACES.nodes.map((at, i) => <Part key={`n${i}`} file="node" show={NODES[i]} position={[...at, 0]} />)}
    </group>
  )],
]

export default function PartsReview() {
  const [open, setOpen] = useState(0)
  const [, distance, content] = VIEWS[open]
  return (
    <div className="relative h-[100svh] bg-[#0a1220]">
      <Canvas key={open} data-lenis-prevent dpr={[1, 2]} camera={{ fov: 30, near: 0.01, far: 40, position: [distance * 0.3, -distance * 0.45, distance * 0.85] }}>
        <Environment resolution={256} frames={1}>
          <Lightformer form="rect" intensity={2.5} position={[0, 4, 3]} rotation={[Math.PI / 2, 0, 0]} scale={[6, 3, 1]} />
          <Lightformer form="rect" intensity={2.5} color="#9fc0ff" position={[-5, 1, 1]} rotation={[0, Math.PI / 2, 0]} scale={[1, 5, 1]} />
          <Lightformer form="rect" intensity={1.2} position={[0, -3, 4]} rotation={[-Math.PI / 4, 0, 0]} scale={[5, 1, 1]} />
        </Environment>
        <directionalLight position={[1.5, 2.5, 3]} intensity={2} color="#fff6e8" />
        <Suspense fallback={null}>{content}</Suspense>
        <OrbitControls makeDefault />
      </Canvas>
      <div className="absolute left-4 top-4 flex flex-wrap gap-2">
        {VIEWS.map(([name], i) => (
          <button key={name} type="button" aria-pressed={open === i} onClick={() => setOpen(i)} className="min-h-11 rounded-full border border-slate-500 px-4 text-sm text-slate-100 aria-pressed:border-amber-300 aria-pressed:text-amber-300">
            {name}
          </button>
        ))}
      </div>
    </div>
  )
}

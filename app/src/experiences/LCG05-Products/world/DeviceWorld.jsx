// LCG05 · the real-time 3D product world behind the carousel (P04-C02). Five
// showroom stations stand 8 m apart on a dark polished floor, lit by studio
// softboxes. Each has a large display and the product's device at true size.
// Each product's story is a real 3D scene (stories3d.jsx) drawn into its
// display's glass and onto the device's own screen. The 2D story
// (ProductStage) remains for any product without one (LiveScreen, StoryFeed).
// Scroll: the camera arrives wide on a station, moves into the display until
// its story fills the whole view, and the scroll then plays the story (back
// and forth with it); it pulls out to a close-up of the device, then swings
// across to the next station. The
// mouse adds a little camera parallax. Loaded lazily; any WebGL error falls
// back to the flat 2D stage.
import { Component, Suspense, useEffect, useMemo, useRef, useState } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { ContactShadows, Environment, Lightformer, MeshReflectorMaterial, Preload } from '@react-three/drei'
import { Bloom, DepthOfField, EffectComposer, SMAA, ToneMapping, Vignette } from '@react-three/postprocessing'
import { ToneMappingMode } from 'postprocessing'
import { createPortal } from 'react-dom'
import { CanvasTexture, Color, SRGBColorSpace, Scene, Vector3 } from 'three'
import { RectAreaLightUniformsLib } from 'three/examples/jsm/lights/RectAreaLightUniformsLib.js'
import { CSS3DObject, CSS3DRenderer } from 'three/examples/jsm/renderers/CSS3DRenderer.js'
import { onProgress } from '../../../core/scrolling/ScrollManager'
import { MIDNIGHT } from '../art/common'
import ProductStage from '../ProductStage'
import { PRODUCTS } from '../products'
import { getProductState } from '../productState'
import { ClassroomDesk, Display, Kiosk, MedicalCart, Rack } from './devices'
import { STATIONS } from './layout'
import { STORY3D } from './stories3d'
import styles from './world.module.css'

const N = PRODUCTS.length
const DEVICES = [null, Kiosk, MedicalCart, Rack, ClassroomDesk]
const BG = '#04080f'
const SHIFT = 0.2 // the subject sits right of centre, clear of the copy
// The copy for the small device screens: drawn small (they are a few
// centimetres wide), and only while the camera is on the device, so it never
// competes with the main story or the scroll.
const FEED_FPS = 20
const TEX_W = 640
const TEX_H = 360

const clamp01 = (v) => Math.min(1, Math.max(0, v))
const smooth = (a, b, v) => {
  const t = clamp01((v - a) / (b - a))
  return t * t * (3 - 2 * t)
}
const mix = (a, b, t) => a + (b - a) * t

class WorldBoundary extends Component {
  constructor(props) {
    super(props)
    this.state = { failed: false }
  }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  componentDidCatch() {
    this.props.onFail?.()
  }

  render() {
    return this.state.failed ? null : this.props.children
  }
}

// Scroll position in "station units": s = 0 is the first station, s = 4 the
// last; the change of product (index = floor(p × 5)) happens at s = i + 0.5.
function useStoryPosition(sceneId, index) {
  const s = useRef(index)
  const seen = useRef(false)
  useEffect(() => onProgress(sceneId, (p) => {
    if (getProductState().details !== null) return
    seen.current = true
    s.current = Math.min(N - 0.5, Math.max(-0.5, p * N - 0.5))
  }), [sceneId])
  // Before the first scroll event (or after a jump from a miniature), follow the index.
  useEffect(() => {
    const at = Math.min(N - 1, Math.max(0, Math.floor(s.current + 0.5)))
    if (!seen.current || at !== index) s.current = index
  }, [index])
  return s
}

function usePointer() {
  const p = useRef({ x: 0, y: 0 })
  useEffect(() => {
    const move = (e) => {
      if (e.pointerType !== 'mouse') return
      p.current.x = (e.clientX / window.innerWidth) * 2 - 1
      p.current.y = (e.clientY / window.innerHeight) * 2 - 1
    }
    window.addEventListener('pointermove', move, { passive: true })
    return () => window.removeEventListener('pointermove', move)
  }, [])
  return p
}

// The live story, drawn from the hidden SVG into a canvas texture.
function useStoryTexture() {
  return useMemo(() => {
    const canvas = document.createElement('canvas')
    canvas.width = TEX_W
    canvas.height = TEX_H
    const ctx = canvas.getContext('2d')
    ctx.fillStyle = MIDNIGHT
    ctx.fillRect(0, 0, TEX_W, TEX_H)
    const texture = new CanvasTexture(canvas)
    texture.colorSpace = SRGBColorSpace
    texture.anisotropy = 16
    return { texture, ctx }
  }, [])
}

function StoryFeed({ source, feed, view }) {
  const state = useRef({ busy: false, wait: 0, primed: 0, img: new Image(), xml: new XMLSerializer() })
  useFrame((_, dt) => {
    const f = state.current
    f.wait -= dt
    if (f.busy || f.wait > 0) return
    // One copy at the start, then only while a device close-up is on screen.
    if (f.primed > 0 && view.current < 0.02) return
    f.primed += 1
    const svg = source.current?.querySelector('svg')
    if (!svg) return
    f.wait = 1 / FEED_FPS
    f.busy = true
    const markup = f.xml.serializeToString(svg).replace('<svg', `<svg width="${TEX_W}" height="${TEX_H}"`)
    const url = URL.createObjectURL(new Blob([markup], { type: 'image/svg+xml' }))
    const done = () => {
      URL.revokeObjectURL(url)
      f.busy = false
    }
    f.img.onload = () => {
      feed.ctx.drawImage(f.img, 0, 0, TEX_W, TEX_H)
      feed.texture.needsUpdate = true
      done()
    }
    f.img.onerror = done
    f.img.src = url
  })
  return null
}

// Each product owns the stretch s ∈ [k − 0.5, k + 0.5] (the index changes at
// its start). The camera spends the first fifth travelling from the previous
// station, then (q = 0 → 1 across the rest):
//   0 – 0.18     moves straight at the display until its glass fills the view;
//   0.18 – 0.74  holds there, full screen, while the scroll plays the story
//                (it ends at 0.68, so its last frame rests before the exit);
//   0.74 – 0.95  pulls back out to the device itself.
const TRAVEL = 0.2
const DIVE = [0, 0.18]
const STORY = [0.1, 0.68] // the story runs 0 → 1 across this part of the scroll
const OUT = [0.74, 0.95]
const TAN = Math.tan((32 / 2) * (Math.PI / 180)) // half of the 32° vertical fov
const blendPose = (a, b, t) => ({
  x: mix(a.x, b.x, t), y: mix(a.y, b.y, t), z: mix(a.z, b.z, t),
  r: mix(a.r, b.r, t), h: mix(a.h, b.h, t), az: mix(a.az, b.az, t), m: mix(a.m, b.m, t), f: mix(a.f, b.f, t),
})

// The distance at which the 16:9 glass covers the whole view (slightly over).
const fullDistance = (w, aspect) => 0.97 * Math.min(w / (2 * TAN * aspect), (w * 9) / 16 / (2 * TAN))

const holdStart = (k) => (k === 0 ? -0.5 : -0.5 + TRAVEL)
const holdQ = (k, d) => clamp01((d - holdStart(k)) / (0.5 - holdStart(k)))

function holdPose(k, d, aspect) {
  const { story, macro, display } = STATIONS[k]
  const q = holdQ(k, d)
  const wide = {
    x: story.look[0], y: story.look[1], z: story.look[2],
    r: story.far, h: story.h, az: display.yaw - 0.07, m: 0, f: 0,
  }
  const full = {
    x: display.pos[0], y: display.pos[1], z: display.pos[2],
    r: fullDistance(display.w, aspect), h: 0, az: display.yaw, m: 0, f: 1,
  }
  const device = { x: macro.look[0], y: macro.look[1], z: macro.look[2], r: macro.r, h: macro.h, az: 0.18, m: 1, f: 0 }
  if (q < OUT[0]) return blendPose(wide, full, smooth(DIVE[0], DIVE[1], q))
  return blendPose(full, device, smooth(OUT[0], OUT[1], q))
}

function cameraPose(v, aspect) {
  const k = Math.min(N - 1, Math.max(0, Math.floor(v + 0.5)))
  const d = v - k
  const hold = holdPose(k, d, aspect)
  if (k === 0 || d >= -0.5 + TRAVEL) return { pose: hold, bump: 0 }
  const t = smooth(-0.5, -0.5 + TRAVEL, d)
  return { pose: blendPose(holdPose(k - 1, 0.5, aspect), holdPose(k, -0.5 + TRAVEL, aspect), t), bump: Math.sin(Math.PI * t) }
}

// Where the active product's story is, from the scroll: { k, p }.
function storyProgress(v) {
  const k = Math.min(N - 1, Math.max(0, Math.floor(v + 0.5)))
  const q = holdQ(k, v - k)
  return { k, p: clamp01((q - STORY[0]) / (STORY[1] - STORY[0])) }
}

const eye = new Vector3()
const look = new Vector3()

function CameraRig({ s, pointer, dof, view }) {
  const { camera, size } = useThree()
  const current = useRef({ eye: new Vector3(0, 1.8, 5), look: new Vector3(0, 1.45, 0), ready: false, f: 0 })

  useEffect(() => {
    camera.near = 0.03
    camera.far = 60
    camera.updateProjectionMatrix()
  }, [camera])

  useFrame((_, dt) => {
    const { pose: p, bump } = cameraPose(s.current, size.width / size.height)
    const r = p.r + 1.2 * bump
    const m = p.m * (1 - bump)
    view.current = m
    const c = current.current
    const k = c.ready ? 1 - Math.exp(-dt * 5) : 1
    // The subject sits right of the copy, except full screen, where the glass
    // is centred so it covers the whole view.
    c.f += (p.f - c.f) * k
    camera.setViewOffset(size.width, size.height, -size.width * SHIFT * (1 - c.f), 0, size.width, size.height)
    // Smaller parallax in a close-up, where a centimetre shows; none full
    // screen, where it would show the screen's edge.
    const still = 1 - p.f
    const px = pointer.current.x * mix(0.04, 0.015, m) * still
    const py = pointer.current.y * mix(0.08, 0.02, m) * still
    const az = p.az + px
    look.set(p.x, p.y, p.z)
    const h = p.h + 0.3 * bump - py
    eye.set(look.x + Math.sin(az) * r, look.y + h, look.z + Math.cos(az) * r)
    c.ready = true
    c.eye.lerp(eye, k)
    c.look.lerp(look, k)
    camera.position.copy(c.eye)
    camera.lookAt(c.look)
    // Focus on what the camera looks at; a shallower depth of field in close-ups.
    const effect = dof.current
    if (effect?.target) {
      effect.target.copy(c.look)
      effect.bokehScale = mix(0.6, 2.5, m)
    }
  })
  return null
}

// The active display lights the room: a soft area light in the product's
// colour just in front of its screen, fading over as the product changes.
RectAreaLightUniformsLib.init()
const glowColor = new Color()

function ScreenGlow({ index }) {
  const light = useRef(null)
  const level = useRef(0)
  const at = useRef(-1)
  useFrame((_, dt) => {
    const l = light.current
    if (!l) return
    if (at.current !== index) {
      // Dim to nothing, then move to the new display and come back up.
      level.current += (0 - level.current) * (1 - Math.exp(-dt * 8))
      if (level.current < 0.05 || at.current < 0) {
        const { pos, w, yaw } = STATIONS[index].display
        const fx = Math.sin(yaw)
        const fz = Math.cos(yaw)
        l.position.set(pos[0] + fx * 0.06, pos[1], pos[2] + fz * 0.06)
        l.lookAt(pos[0] + fx * 2, pos[1], pos[2] + fz * 2)
        l.width = w
        l.height = w * (9 / 16)
        glowColor.set(PRODUCTS[index].art.color.main)
        at.current = index
      }
    } else {
      level.current += (1 - level.current) * (1 - Math.exp(-dt * 2.5))
    }
    l.color.copy(glowColor)
    l.intensity = 3.2 * level.current
  })
  return <rectAreaLight ref={light} intensity={0} />
}

// The live story itself (the real SVG, animated by GSAP at the screen's own
// refresh rate) laid exactly over the active display's glass by three's
// CSS3DRenderer: smooth and crisp, with no copying into a texture. The story
// element is made by DeviceWorld and filled through a normal React portal
// (drei's <Html> made a second React root, which React 19's StrictMode
// unmounted on mount, so the screen stayed empty in development).
// 1 CSS px = 1 world unit, so the 1600 px story is scaled to the screen's width.
function LiveScreen({ index, element, overlay }) {
  const { camera, size } = useThree()
  const css = useMemo(() => {
    const renderer = new CSS3DRenderer()
    renderer.domElement.style.pointerEvents = 'none'
    const scene = new Scene()
    const object = new CSS3DObject(element)
    element.style.pointerEvents = 'none'
    scene.add(object)
    return { renderer, scene, object }
  }, [element])

  useEffect(() => {
    const host = overlay.current
    host.appendChild(css.renderer.domElement)
    return () => {
      css.scene.remove(css.object)
      css.renderer.domElement.remove()
    }
  }, [css, overlay])

  useEffect(() => {
    css.renderer.setSize(size.width, size.height)
  }, [css, size.width, size.height])

  useEffect(() => {
    const { pos, w, yaw } = STATIONS[index].display
    const o = css.object
    o.position.set(pos[0] + Math.sin(yaw) * 0.017, pos[1], pos[2] + Math.cos(yaw) * 0.017)
    o.rotation.set(0, yaw, 0)
    o.scale.setScalar(w / 1600)
    // A product with a 3D story shows it in the display itself, not this layer.
    element.style.visibility = STORY3D[index] ? 'hidden' : ''
  }, [css, index, element])

  // After the camera rig (mounted earlier) has moved the camera this frame.
  useFrame(() => css.renderer.render(css.scene, camera))
  return null
}

const ALL_3D = PRODUCTS.every((_, i) => STORY3D[i])

function Station({ i, on, texture, scrub }) {
  const { display, device } = STATIONS[i]
  const Device = DEVICES[i]
  const { color } = PRODUCTS[i].art
  // The device's own screen shows the same 3D story as the display.
  const [story3dTexture, setStory3dTexture] = useState(null)
  const story3d = useMemo(
    () => (STORY3D[i] ? { i, story: STORY3D[i], scrub, onTexture: setStory3dTexture } : null),
    [i, scrub],
  )
  return (
    <group>
      <group position={display.pos} rotation={[0, display.yaw, 0]}>
        <Display w={display.w} texture={texture} on={on} story3d={story3d} />
      </group>
      {Device && (
        <group position={device}>
          <Device color={color} texture={story3dTexture ?? texture} on={on} />
        </group>
      )}
      <ContactShadows
        position={[display.pos[0] + 0.5, 0.002, 0]}
        scale={5}
        resolution={512}
        blur={2.2}
        far={2.2}
        opacity={0.75}
        frames={1}
      />
      <spotLight position={[display.pos[0] + 1.8, 4.5, 2.6]} angle={0.5} penumbra={1} intensity={22} distance={10} color="#f4f1ea" />
    </group>
  )
}

// Studio softboxes for reflections on metal and glass (no HDR download).
function Studio() {
  return (
    <Environment resolution={256} frames={1} environmentIntensity={0.9}>
      <Lightformer form="rect" intensity={2.2} position={[0, 6, 1]} rotation={[Math.PI / 2, 0, 0]} scale={[10, 4, 1]} />
      <Lightformer form="rect" intensity={3} position={[-6, 2.5, 2]} rotation={[0, Math.PI / 2, 0]} scale={[0.6, 6, 1]} />
      <Lightformer form="rect" intensity={2.4} position={[6, 2.5, 2]} rotation={[0, -Math.PI / 2, 0]} scale={[0.6, 6, 1]} />
      <Lightformer form="rect" intensity={0.8} color="#9fc0ff" position={[0, 2, -6]} scale={[12, 3, 1]} />
      <Lightformer form="ring" intensity={1.5} position={[3, 4, 5]} scale={1.5} />
    </Environment>
  )
}

function Floor() {
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[16, 0, 0]}>
      <planeGeometry args={[90, 40]} />
      <MeshReflectorMaterial
        blur={[300, 80]}
        resolution={512}
        mixBlur={1}
        mixStrength={0.9}
        roughness={1}
        depthScale={1.2}
        minDepthThreshold={0.4}
        maxDepthThreshold={1.4}
        color="#0a0f19"
        metalness={0.35}
        mirror={0.45}
      />
    </mesh>
  )
}

export default function DeviceWorld({ sceneId, index, active, paused, reducedMotion, onFail }) {
  const s = useStoryPosition(sceneId, index)
  const pointer = usePointer()
  const feed = useStoryTexture()
  // The live story's element: placed in 3D by LiveScreen, filled by React
  // below, and the source the device screens copy from.
  const [element] = useState(() => {
    const el = document.createElement('div')
    el.className = styles.screen
    return el
  })
  const source = useMemo(() => ({ current: element }), [element])
  const overlay = useRef(null)
  const dof = useRef(null)
  const view = useRef(0) // 0 on the story display, 1 in a device close-up
  // The story follows the scroll, in step with the camera's full-screen hold.
  const scrub = useMemo(() => () => storyProgress(s.current), [s])
  return (
    <WorldBoundary onFail={onFail}>
      <div className={styles.world} data-world>
        {/* The 2D story only for products without a 3D story: hidden, it still
            animated on every scroll and warmed its timelines in the background. */}
        {!ALL_3D && createPortal(
          <ProductStage index={index} active={active} paused={paused} reducedMotion={reducedMotion} scrub={scrub} />,
          element,
        )}
        <Canvas
          frameloop={active ? 'always' : 'never'}
          // 1×: the story text is a crisp DOM layer, so the 3D only carries
          // soft lighting and blur; 1.25× cost ~20 fps on the laptop GPU.
          dpr={1}
          gl={{ antialias: false, powerPreference: 'high-performance' }}
          camera={{ fov: 32, near: 0.03, far: 60, position: [0, 1.8, 5] }}
        >
          <color attach="background" args={[BG]} />
          <fog attach="fog" args={[BG, 7, 20]} />
          <Studio />
          <hemisphereLight args={['#aebfe0', '#05070d', 0.25]} />
          <Suspense fallback={null}>
            <Floor />
            {PRODUCTS.map((p, i) => (
              <Station key={p.id} i={i} on={i === index} texture={feed.texture} scrub={scrub} />
            ))}
            {/* Prepare every station's shaders and textures up front: without
                it the first arrival at each station froze the page for
                0.2–0.3 s (measured in Chrome) while they compiled. */}
            <Preload all />
          </Suspense>
          <ScreenGlow index={index} />
          {/* Copies the 2D story to device screens; not needed once every station has a 3D story. */}
          {!ALL_3D && <StoryFeed source={source} feed={feed} view={view} />}
          <CameraRig s={s} pointer={pointer} dof={dof} view={view} />
          {!ALL_3D && <LiveScreen index={index} element={element} overlay={overlay} />}
          <EffectComposer multisampling={0}>
            {/* No N8AO: with the depth of field it doubled the GPU's work and the
                frame rate fell to ~90 with frames over 34 ms (measured in Chrome);
                without it 116 fps. The contact shadows ground the devices. */}
            <DepthOfField ref={dof} target={[0, 1.45, 0]} worldFocusRange={1.2} bokehScale={1.4} />
            <Bloom mipmapBlur luminanceThreshold={0.95} luminanceSmoothing={0.1} intensity={0.35} />
            <ToneMapping mode={ToneMappingMode.NEUTRAL} />
            <Vignette offset={0.35} darkness={0.4} />
            <SMAA />
          </EffectComposer>
        </Canvas>
        <div ref={overlay} className={styles.css3d} />
      </div>
    </WorldBoundary>
  )
}

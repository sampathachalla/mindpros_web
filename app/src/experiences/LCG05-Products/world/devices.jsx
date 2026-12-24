// LCG05 · the 3D devices of the product world (P04-C02), modelled in code at
// true size: anodised aluminium, space-grey metal, matte powder coat and black
// glass. Every screen is a real screen in the scene: when its product is on,
// it shows that product's live story (the approved 2D animation, rendered into
// a texture), centre-cropped to the screen's shape; otherwise it is dark glass
// that only reflects the studio. No invented interfaces, no text.
import { useEffect, useMemo, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { RoundedBox, useAnimations, useGLTF } from '@react-three/drei'
import { CanvasTexture, LoopRepeat, MeshBasicMaterial, MeshPhysicalMaterial, PlaneGeometry, RepeatWrapping } from 'three'

const STORY_ASPECT = 16 / 9

// Device models built with Sculta (shapes) and Blender (hinges, keyframes), exported
// as GLB: 07_LCG_Production/LCG05_Products/P04-C02_Five_Product_Showcase/11_Exports/Web.
const MODEL_DIR = `${import.meta.env.BASE_URL}cinematic/LCG05/P04-C02/draft_v001/model/`
const KIOSK_GLB = `${MODEL_DIR}kiosk.glb`

// The studio look, by the material names Sculta gives each part.
function studioMaterials(accent) {
  return {
    MP_Alu: new MeshPhysicalMaterial({ color: '#c8cdd5', metalness: 1, roughness: 0.34, anisotropy: 0.5, clearcoat: 0.15 }),
    MP_SpaceGrey: new MeshPhysicalMaterial({ color: '#3b3f46', metalness: 1, roughness: 0.38 }),
    MP_BlackGlass: new MeshPhysicalMaterial({ color: '#040507', metalness: 0, roughness: 0.05, clearcoat: 1, clearcoatRoughness: 0.03 }),
    MP_Screen: new MeshPhysicalMaterial({ color: '#040507', metalness: 0, roughness: 0.05, clearcoat: 1, clearcoatRoughness: 0.03 }),
    MP_Speaker: new MeshPhysicalMaterial({ color: '#0a0b0e', metalness: 0, roughness: 0.9 }),
    MP_Glass_Flap: new MeshPhysicalMaterial({ color: '#9fb4d6', metalness: 0, roughness: 0.05, transparent: true, opacity: 0.22, clearcoat: 1 }),
    MP_LED_Accent: new MeshBasicMaterial({ color: accent, toneMapped: false }),
  }
}

// Loads a device GLB, gives every part its studio material, and plays the Blender
// clips on loop while the product is shown (closed pose otherwise).
function useDeviceModel(url, accent, on) {
  const { scene, animations } = useGLTF(url)
  const model = useMemo(() => {
    const copy = scene.clone(true)
    const mats = studioMaterials(accent)
    copy.traverse((o) => {
      if (o.isMesh && mats[o.material?.name]) o.material = mats[o.material.name]
    })
    return copy
  }, [scene, accent])
  const { actions } = useAnimations(animations, model)
  useEffect(() => {
    if (!on) return undefined
    const list = Object.values(actions)
    list.forEach((a) => a.reset().setLoop(LoopRepeat, Infinity).play())
    return () => list.forEach((a) => a.stop()) // stopped clips leave the closed pose
  }, [actions, on])
  return model
}

function Alu(props) {
  return <meshPhysicalMaterial color="#c8cdd5" metalness={1} roughness={0.34} anisotropy={0.5} clearcoat={0.15} {...props} />
}

function Grey(props) {
  return <meshPhysicalMaterial color="#3b3f46" metalness={1} roughness={0.38} {...props} />
}

function Powder(props) {
  return <meshPhysicalMaterial color="#14171c" metalness={0.15} roughness={0.62} {...props} />
}

function BlackGlass(props) {
  return <meshPhysicalMaterial color="#040507" metalness={0} roughness={0.05} clearcoat={1} clearcoatRoughness={0.03} {...props} />
}

function Stone(props) {
  return <meshPhysicalMaterial color="#1b202a" metalness={0} roughness={0.82} {...props} />
}

// A tiny light (status LED, light strip) that the bloom picks up.
function Led({ color, args, ...props }) {
  return (
    <mesh {...props}>
      <boxGeometry args={args} />
      <meshBasicMaterial color={color} toneMapped={false} />
    </mesh>
  )
}

// A plane whose UVs centre-crop the 16:9 story to the screen's own shape.
function useCroppedPlane(w, h) {
  return useMemo(() => {
    const g = new PlaneGeometry(w, h)
    const a = w / h
    const su = a < STORY_ASPECT ? a / STORY_ASPECT : 1
    const sv = a < STORY_ASPECT ? 1 : STORY_ASPECT / a
    const uv = g.attributes.uv
    for (let k = 0; k < uv.count; k += 1) {
      uv.setXY(k, 0.5 + (uv.getX(k) - 0.5) * su, 0.5 + (uv.getY(k) - 0.5) * sv)
    }
    return g
  }, [w, h])
}

// A screen that powers on (fades up) when its product is shown. The story is
// drawn unlit and without tone mapping, so its pixels reach the visitor
// exactly as drawn: crisp and true in colour, never washed by reflections.
function StoryScreen({ w, h, texture, on, level = 1, ...props }) {
  const geometry = useCroppedPlane(w, h)
  const mat = useRef(null)
  const glow = useRef(0)
  useFrame((_, dt) => {
    const m = mat.current
    if (!m) return
    const goal = on ? level : 0
    glow.current += (goal - glow.current) * (1 - Math.exp(-dt * 4))
    m.color.setScalar(0.012 + glow.current * 0.988)
  })
  return (
    <mesh geometry={geometry} {...props}>
      <meshBasicMaterial ref={mat} map={texture} color="#030303" toneMapped={false} fog={false} />
    </mesh>
  )
}

// A large display on a slim aluminium floor stand (thin black-glass bezel,
// space-grey back), as in a showroom or an operations room.
export function Display({ w, centerY, texture, on }) {
  const h = w / STORY_ASPECT
  const legH = centerY - h / 2
  return (
    <group>
      <RoundedBox args={[w + 0.028, h + 0.028, 0.03]} radius={0.008} smoothness={3}><BlackGlass /></RoundedBox>
      <StoryScreen w={w} h={h} texture={texture} on={on} position={[0, 0, 0.0155]} />
      <RoundedBox args={[w * 0.92, h * 0.88, 0.045]} radius={0.012} smoothness={3} position={[0, 0, -0.035]}><Grey /></RoundedBox>
      {[-1, 1].map((s) => (
        <group key={s} position={[s * w * 0.3, -h / 2 - legH / 2 + 0.02, -0.05]}>
          <RoundedBox args={[0.05, legH + 0.04, 0.03]} radius={0.01}><Alu /></RoundedBox>
          <RoundedBox args={[0.09, 0.012, 0.5]} radius={0.005} position={[0, -legH / 2 - 0.014, 0.05]}><Alu /></RoundedBox>
        </group>
      ))}
    </group>
  )
}

// A plinth for small devices: matte stone, 1 m high, with a fine metal top edge.
function Plinth({ size = 0.45 }) {
  return (
    <group>
      <RoundedBox args={[size, 0.996, size]} radius={0.006} position={[0, 0.498, 0]}><Stone /></RoundedBox>
      <mesh position={[0, 0.997, 0]}>
        <boxGeometry args={[size + 0.002, 0.004, size + 0.002]} />
        <Alu roughness={0.25} />
      </mesh>
    </group>
  )
}

// FAC / 02 · visitorPROS: a self check-in kiosk (21.5" tilted screen, scanner
// window, speaker slots) beside a two-post entry gate whose glass flaps swing
// open toward the exit and close again (Blender keyframes, 3 s loop).
export function Kiosk({ color, texture, on }) {
  const model = useDeviceModel(KIOSK_GLB, color.main, on)
  return (
    <group>
      <primitive object={model} />
      <group position={[0, 1.2, 0.04]} rotation={[-0.32, 0, 0]}>
        <StoryScreen w={0.52} h={0.3} texture={texture} on={on} position={[0, 0, 0.0263]} />
      </group>
    </group>
  )
}
useGLTF.preload(KIOSK_GLB)

// HLT / 03 · eHealthPROS: a 12.9" clinical tablet on an aluminium stand, on a plinth.
export function Tablet({ texture, on }) {
  return (
    <group>
      <Plinth />
      <group position={[0, 1, 0]}>
        <RoundedBox args={[0.13, 0.01, 0.11]} radius={0.004} position={[0, 0.005, 0]}><Alu /></RoundedBox>
        <RoundedBox args={[0.03, 0.12, 0.01]} radius={0.004} position={[0, 0.06, -0.025]} rotation={[0.35, 0, 0]}><Alu /></RoundedBox>
        <group position={[0, 0.125, 0.01]} rotation={[-0.35, 0, 0]}>
          <RoundedBox args={[0.281, 0.215, 0.0064]} radius={0.0028} smoothness={3}><Grey /></RoundedBox>
          <mesh position={[0, 0, 0.0033]}>
            <planeGeometry args={[0.279, 0.213]} />
            <BlackGlass />
          </mesh>
          <StoryScreen w={0.264} h={0.198} texture={texture} on={on} position={[0, 0, 0.0035]} />
          <mesh position={[0, 0.1025, 0.0034]}>
            <circleGeometry args={[0.0018, 16]} />
            <meshStandardMaterial color="#111318" roughness={0.3} />
          </mesh>
        </group>
      </group>
    </group>
  )
}

// Vent pattern for server faces (bump map), made once.
let ventTexture = null
function vents() {
  if (ventTexture) return ventTexture
  const c = document.createElement('canvas')
  c.width = 64
  c.height = 64
  const g = c.getContext('2d')
  g.fillStyle = '#ffffff'
  g.fillRect(0, 0, 64, 64)
  g.fillStyle = '#000000'
  for (let y = 0; y < 4; y += 1) {
    for (let x = 0; x < 4; x += 1) {
      g.beginPath()
      g.arc(8 + x * 16 + (y % 2) * 8, 8 + y * 16, 5, 0, Math.PI * 2)
      g.fill()
    }
  }
  ventTexture = new CanvasTexture(c)
  ventTexture.wrapS = RepeatWrapping
  ventTexture.wrapT = RepeatWrapping
  ventTexture.repeat.set(24, 4)
  return ventTexture
}

// DAT / 04 · eDataPROS: an open 42U server rack with 2U servers (vented
// faces, drive bays, status LEDs).
export function Rack({ color }) {
  const vent = useMemo(() => vents(), [])
  const servers = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
  return (
    <group>
      {[-1, 1].flatMap((sx) => [-1, 1].map((sz) => (
        <mesh key={`${sx}${sz}`} position={[sx * 0.28, 1.0, sz * 0.46]}>
          <boxGeometry args={[0.04, 2.0, 0.04]} />
          <Powder />
        </mesh>
      )))}
      {[0.02, 1.98].map((y) => (
        <mesh key={y} position={[0, y, 0]}>
          <boxGeometry args={[0.6, 0.04, 0.96]} />
          <Powder />
        </mesh>
      ))}
      <mesh position={[0, 1.0, -0.47]}>
        <boxGeometry args={[0.56, 1.94, 0.01]} />
        <Powder roughness={0.8} />
      </mesh>
      {servers.map((k) => (
        <group key={k} position={[0, 0.22 + k * 0.135, 0]}>
          <mesh position={[0, 0, -0.02]}>
            <boxGeometry args={[0.48, 0.087, 0.9]} />
            <Grey roughness={0.45} />
          </mesh>
          <mesh position={[0, 0, 0.4305]}>
            <planeGeometry args={[0.48, 0.087]} />
            <meshStandardMaterial color="#2a2e35" metalness={0.9} roughness={0.5} bumpMap={vent} bumpScale={1.5} />
          </mesh>
          {[0, 1, 2, 3, 4, 5].map((b) => (
            <mesh key={b} position={[-0.17 + b * 0.04, 0, 0.432]}>
              <boxGeometry args={[0.034, 0.07, 0.004]} />
              <meshStandardMaterial color="#121418" metalness={0.4} roughness={0.5} />
            </mesh>
          ))}
          <Led color={k % 4 === 1 ? color.light : color.main} args={[0.004, 0.004, 0.002]} position={[0.2, 0.025, 0.433]} />
          <Led color="#7CF29A" args={[0.004, 0.004, 0.002]} position={[0.212, 0.025, 0.433]} />
        </group>
      ))}
    </group>
  )
}

// EDU / 05 · eSchoolPROS: a phone (147 mm) in an aluminium dock, on a plinth.
export function Phone({ texture, on }) {
  return (
    <group>
      <Plinth size={0.4} />
      <group position={[0, 1, 0]}>
        <RoundedBox args={[0.09, 0.012, 0.075]} radius={0.005} position={[0, 0.006, 0]}><Alu /></RoundedBox>
        <RoundedBox args={[0.06, 0.06, 0.008]} radius={0.003} position={[0, 0.04, -0.018]} rotation={[0.22, 0, 0]}><Alu /></RoundedBox>
        <group position={[0, 0.085, 0]} rotation={[-0.22, 0, 0]}>
          <RoundedBox args={[0.0716, 0.147, 0.0078]} radius={0.0035} smoothness={4}><Alu color="#8e9096" roughness={0.3} /></RoundedBox>
          <RoundedBox args={[0.07, 0.145, 0.002]} radius={0.0009} smoothness={3} position={[0, 0, 0.0035]}><BlackGlass /></RoundedBox>
          <StoryScreen w={0.066} h={0.141} texture={texture} on={on} position={[0, 0, 0.0047]} />
          <RoundedBox args={[0.02, 0.006, 0.001]} radius={0.0004} position={[0, 0.065, 0.0049]}><meshStandardMaterial color="#000000" /></RoundedBox>
          <RoundedBox args={[0.03, 0.03, 0.002]} radius={0.0009} position={[-0.014, 0.05, -0.0045]}><Grey /></RoundedBox>
        </group>
      </group>
    </group>
  )
}

// LCG05 · the 3D devices of the product world (P04-C02). Each device is a real
// product type at true size, built with Sculta (shapes, in millimetres) and
// Blender (hinges, keyframes), exported as GLB from
// 07_LCG_Production/LCG05_Products/P04-C02_Five_Product_Showcase/11_Exports/Web:
//   OPS / 01 Partner Dashboard  commercial display on a dual-pole mobile stand
//   FAC / 02 visitorPROS        check-in kiosk + speed-gate lane (badge prints, wings open)
//   HLT / 03 eHealthPROS        clinical cart with a medical panel (drawer slides out)
//   DAT / 04 eDataPROS          42U server cabinet (a server slides out on its rails)
//   EDU / 05 eSchoolPROS        classroom desk, laptop (lid opens) and phone
// Every screen is a real screen in the scene: when its product is on, it shows
// that product's live story, centre-cropped to the screen's shape; otherwise it
// is dark glass that only reflects the studio. No invented interfaces, no text.
import { useEffect, useMemo, useRef } from 'react'
import { createPortal, useFrame } from '@react-three/fiber'
import { useAnimations, useGLTF } from '@react-three/drei'
import { LoopOnce, LoopRepeat, MeshBasicMaterial, MeshPhysicalMaterial, PlaneGeometry } from 'three'
import { Story3DScreen } from './stories3d'

const STORY_ASPECT = 16 / 9
const DEG = Math.PI / 180

const MODEL_DIR = `${import.meta.env.BASE_URL}cinematic/LCG05/P04-C02/draft_v001/model/`
const GLB = {
  displayOps: `${MODEL_DIR}display_ops.glb`,
  displayStd: `${MODEL_DIR}display_std.glb`,
  kiosk: `${MODEL_DIR}kiosk.glb`,
  cart: `${MODEL_DIR}cart.glb`,
  rack: `${MODEL_DIR}rack.glb`,
  desk: `${MODEL_DIR}desk.glb`,
}
Object.values(GLB).forEach((url) => useGLTF.preload(url))

// The studio look, by the material names Sculta gives each part.
function studioMaterials(accent) {
  const glass = { color: '#040507', metalness: 0, roughness: 0.05, clearcoat: 1, clearcoatRoughness: 0.03 }
  return {
    MP_Alu: new MeshPhysicalMaterial({ color: '#c8cdd5', metalness: 1, roughness: 0.34, anisotropy: 0.5, clearcoat: 0.15 }),
    MP_SpaceGrey: new MeshPhysicalMaterial({ color: '#3b3f46', metalness: 1, roughness: 0.38 }),
    MP_Powder: new MeshPhysicalMaterial({ color: '#14171c', metalness: 0.15, roughness: 0.62 }),
    MP_BlackGlass: new MeshPhysicalMaterial(glass),
    MP_Screen: new MeshPhysicalMaterial(glass),
    MP_Lens: new MeshPhysicalMaterial({ ...glass, color: '#05070d', roughness: 0.02 }),
    MP_Speaker: new MeshPhysicalMaterial({ color: '#0a0b0e', metalness: 0, roughness: 0.9 }),
    MP_Glass_Flap: new MeshPhysicalMaterial({ color: '#9fb4d6', metalness: 0, roughness: 0.05, transparent: true, opacity: 0.22, clearcoat: 1 }),
    MP_MedWhite: new MeshPhysicalMaterial({ color: '#e6e9ec', metalness: 0, roughness: 0.42, clearcoat: 0.3, clearcoatRoughness: 0.3 }),
    MP_MedGrey: new MeshPhysicalMaterial({ color: '#8d939a', metalness: 0.3, roughness: 0.5 }),
    MP_Rubber: new MeshPhysicalMaterial({ color: '#16181b', metalness: 0, roughness: 0.85 }),
    MP_Badge: new MeshPhysicalMaterial({ color: '#f1f1ec', metalness: 0, roughness: 0.4 }),
    MP_Oak: new MeshPhysicalMaterial({ color: '#b98c5e', metalness: 0, roughness: 0.55, clearcoat: 0.2, clearcoatRoughness: 0.4 }),
    MP_Cable_Blue: new MeshPhysicalMaterial({ color: '#2a5fd8', metalness: 0, roughness: 0.45 }),
    MP_Cable_Yellow: new MeshPhysicalMaterial({ color: '#e5b622', metalness: 0, roughness: 0.45 }),
    MP_Caddy: new MeshPhysicalMaterial({ color: '#2b2e33', metalness: 0.6, roughness: 0.45 }),
    MP_Keys: new MeshPhysicalMaterial({ color: '#111214', metalness: 0, roughness: 0.6 }),
    MP_Pad: new MeshPhysicalMaterial({ color: '#a9aeb5', metalness: 0.9, roughness: 0.25 }),
    MP_PhoneTi: new MeshPhysicalMaterial({ color: '#8e9096', metalness: 1, roughness: 0.3 }),
    MP_LED_Accent: new MeshBasicMaterial({ color: accent, toneMapped: false }),
    MP_LED_Status: new MeshBasicMaterial({ color: '#7CF29A', toneMapped: false }),
    MP_LED_Scan: new MeshBasicMaterial({ color: '#ff3b2f', toneMapped: false }),
  }
}

// Loads a device GLB, gives every part its studio material, and plays the
// Blender clips while the product is shown: on loop, or once and held (once).
// Stopped clips return the parts to their rest pose (closed, tucked in).
function useDeviceModel(url, accent, on, once = false) {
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
    list.forEach((a) => {
      a.reset()
      if (once) {
        a.setLoop(LoopOnce, 1)
        a.clampWhenFinished = true
      } else {
        a.setLoop(LoopRepeat, Infinity)
      }
      a.play()
    })
    return () => list.forEach((a) => a.stop())
  }, [actions, on, once])
  return model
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

// A large commercial display on a dual-pole mobile floor stand (castors, media
// shelf, cable cover). The GLB's origin is the panel centre; its black-glass
// front sits at z = 0.015, where the live story layer lines up. With story3d
// (stories3d.jsx) the glass shows that 3D story scene instead.
export function Display({ w, texture, on, story3d = null }) {
  const model = useDeviceModel(w > 2.2 ? GLB.displayOps : GLB.displayStd, '#ffffff', false)
  return (
    <group>
      <primitive object={model} />
      {story3d
        ? <Story3DScreen {...story3d} on={on} w={w} h={w / STORY_ASPECT} position={[0, 0, 0.0155]} />
        : <StoryScreen w={w} h={w / STORY_ASPECT} texture={texture} on={on} position={[0, 0, 0.0155]} />}
    </group>
  )
}

// FAC / 02 · visitorPROS: a self check-in kiosk (21.5" tilted screen, camera,
// document scanner, NFC reader, badge printer) beside a speed-gate lane. The
// badge prints out and the glass wings swing open toward the exit (4 s loop).
export function Kiosk({ color, texture, on }) {
  const model = useDeviceModel(GLB.kiosk, color.main, on)
  return (
    <group>
      <primitive object={model} />
      <group position={[0, 1.2, 0.04]} rotation={[-18.3 * DEG, 0, 0]}>
        <StoryScreen w={0.52} h={0.3} texture={texture} on={on} position={[0, 0, 0.0263]} />
      </group>
    </group>
  )
}

// HLT / 03 · eHealthPROS: a clinical workstation on wheels with a 21.5" medical
// panel, barcode scanner and a lockable medication drawer that slides out (4 s loop).
export function MedicalCart({ color, texture, on }) {
  const model = useDeviceModel(GLB.cart, color.main, on)
  return (
    <group>
      <primitive object={model} />
      <group position={[0, 1.3, -0.0675]} rotation={[-10 * DEG, 0, 0]}>
        <StoryScreen w={0.476} h={0.268} texture={texture} on={on} position={[0, 0.008, 0.0309]} />
      </group>
    </group>
  )
}

// DAT / 04 · eDataPROS: a 42U server cabinet (patch panel and cables, switch,
// servers with drive caddies, storage shelf, UPS). One server slides out (5 s loop).
export function Rack({ color, on }) {
  const model = useDeviceModel(GLB.rack, color.main, on)
  return <primitive object={model} />
}

// EDU / 05 · eSchoolPROS: a classroom desk with a 13" laptop whose lid opens
// once when the product arrives, and a phone on a stand. The laptop's screen
// is attached to the lid, so the story rides up with it.
export function ClassroomDesk({ color, texture, on }) {
  const model = useDeviceModel(GLB.desk, color.main, on, true)
  const lid = useMemo(() => model.getObjectByName('laptop_lid'), [model])
  return (
    <group>
      <primitive object={model} />
      {lid && createPortal(
        <group rotation={[-20 * DEG, 0, 0]}>
          <StoryScreen w={0.286} h={0.179} texture={texture} on={on} position={[0, 0.112, 0.0012]} />
        </group>,
        lid,
      )}
      <group position={[0.19, 0.825, 0.05]} rotation={[-25 * DEG, 0, 0]}>
        <StoryScreen w={0.066} h={0.141} texture={texture} on={on} position={[0, 0, 0.0049]} />
      </group>
    </group>
  )
}

// LCG05 · product stories as real 3D scenes (P04-C02). Each story is built with
// Sculta (hardware) and Blender (pathways, signals, the 8 s animation), exported
// from 07_LCG_Production/LCG05_Products/P04-C02_Five_Product_Showcase/11_Exports/Web
// as story_<id>.glb. It is drawn into its display's glass (a render texture);
// the camera dives into that glass until it fills the view. The scroll sets the
// clip's time (0 → 8 s), so the story moves only with the scroll, forwards and
// back. Light and colour changes (units powering on, alerts turning calm) are
// driven here from the same time.
//   AN01 Partner Dashboard: a service queue, a calendar unit, a resources board
//     and workload gauges come on; the console rises, pathways connect them;
//     requests sort, cards spread, workloads balance; in sync.
//   AN02 visitorPROS: an invitation on a phone, the pass assembles; a kiosk
//     rises and scans it; the gate opens, the host tablet is notified; the
//     floor plan lights up.
//   AN03 eHealthPROS: an ECG draws; records, lab tubes, a prescription and a
//     diagnostics screen appear; their data flies into the patient record; a
//     glass shield closes round it; report panels open out.
//   AN04 eDataPROS: four sources release data particles into a rising core;
//     they come out as sorted blocks that grow into bars; a trend line and a
//     gauge fill; a hidden pattern lights up.
//   AN05 eSchoolPROS: the calendar fills, attendance pegs light, assignments
//     are ticked and progress grows; a report rises; a phone is notified.
import { useEffect, useMemo, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { Environment, Lightformer, PerspectiveCamera, RenderTexture, useAnimations, useGLTF } from '@react-three/drei'
import { Color, DoubleSide, MeshBasicMaterial, MeshPhysicalMaterial, MeshStandardMaterial, Vector3 } from 'three'
import { PRODUCTS } from '../products'

const MODEL_DIR = `${import.meta.env.BASE_URL}cinematic/LCG05/P04-C02/draft_v002/model/`
const DUR = 8
const TEX_W = 1600
const TEX_H = 900

const clamp01 = (v) => Math.min(1, Math.max(0, v))
const smooth = (a, b, v) => {
  const t = clamp01((v - a) / (b - a))
  return t * t * (3 - 2 * t)
}
const mix = (a, b, t) => a + (b - a) * t

// --- AN01 · Partner Dashboard ----------------------------------------------------
const BLUE = '#429BFF'
const LIGHT = '#CFE4FF'
const ALERT = '#FF5A4A'
const DIM = '#16223a'

function an01Materials() {
  const glow = () => new MeshStandardMaterial({ color: '#0b1220', emissive: BLUE, emissiveIntensity: 0, roughness: 0.5 })
  return {
    MP_Desk: new MeshPhysicalMaterial({ color: '#0a1020', metalness: 0.1, roughness: 0.32, clearcoat: 0.8, clearcoatRoughness: 0.18 }),
    MP_Alu: new MeshPhysicalMaterial({ color: '#c8cdd5', metalness: 1, roughness: 0.32, clearcoat: 0.15 }),
    MP_SpaceGrey: new MeshPhysicalMaterial({ color: '#2c3038', metalness: 1, roughness: 0.4 }),
    MP_BlackGlass: new MeshPhysicalMaterial({ color: '#05070c', metalness: 0, roughness: 0.06, clearcoat: 1, clearcoatRoughness: 0.03 }),
    MP_Glass: new MeshPhysicalMaterial({ color: '#cfe0ff', metalness: 0, roughness: 0.04, transparent: true, opacity: 0.16, clearcoat: 1, depthWrite: false }),
    MP_Blue: new MeshStandardMaterial({ color: '#0d2a5c', emissive: BLUE, emissiveIntensity: 1.6, roughness: 0.35 }),
    MP_Track: new MeshStandardMaterial({ color: DIM, roughness: 0.6 }),
    MP_Token: new MeshPhysicalMaterial({ color: '#2f7cf0', emissive: BLUE, emissiveIntensity: 0.35, roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.08 }),
    MP_Card: new MeshPhysicalMaterial({ color: '#d6e6ff', emissive: '#3d7fe0', emissiveIntensity: 0.15, roughness: 0.4, clearcoat: 0.5 }),
    MP_CardInk: new MeshBasicMaterial({ color: BLUE }),
    MP_Alert: new MeshStandardMaterial({ color: '#1a0a08', emissive: ALERT, emissiveIntensity: 2, roughness: 0.3 }),
    MP_Lamp: new MeshStandardMaterial({ color: '#0b1220', emissive: BLUE, emissiveIntensity: 0.05, roughness: 0.3 }),
    MP_Overload: new MeshPhysicalMaterial({ color: '#2a0d0a', emissive: ALERT, emissiveIntensity: 1.3, roughness: 0.15, clearcoat: 1 }),
    MP_Liquid: new MeshPhysicalMaterial({ color: '#0d2a5c', emissive: BLUE, emissiveIntensity: 1.3, roughness: 0.15, clearcoat: 1 }),
    MP_Path: new MeshBasicMaterial({ color: new Color(BLUE).multiplyScalar(1.6) }),
    MP_PathDim: new MeshStandardMaterial({ color: '#0e1830', roughness: 0.6 }),
    MP_Signal: new MeshBasicMaterial({ color: new Color(LIGHT).multiplyScalar(2) }),
    MP_Glow_Q: glow(),
    MP_Glow_C: glow(),
    MP_Glow_R: glow(),
    MP_Glow_W: glow(),
  }
}

const alertColor = new Color(ALERT)
const calmColor = new Color(LIGHT)
const blueColor = new Color(BLUE)

// The light and colour track of AN01, at time t (seconds).
function an01Light(m, t, rig) {
  // 0–1.1 s: the four units power on in turn (queue, calendar, resources, workload).
  m.MP_Glow_Q.emissiveIntensity = 0.55 * smooth(0.1, 0.6, t)
  m.MP_Glow_C.emissiveIntensity = 0.55 * smooth(0.35, 0.85, t)
  m.MP_Glow_R.emissiveIntensity = 0.55 * smooth(0.6, 1.1, t)
  m.MP_Glow_W.emissiveIntensity = 0.55 * smooth(0.85, 1.35, t)
  // 1–2 s the overload alert blinks; 4.5 s it turns calm.
  const blink = t > 1 && t < 2.2 ? 0.45 + 0.55 * Math.abs(Math.cos(((t - 1) / 0.4) * Math.PI)) : 1
  const calm = smooth(4.5, 4.9, t)
  m.MP_Alert.emissive.copy(alertColor).lerp(calmColor, calm)
  m.MP_Alert.emissiveIntensity = mix(2.2 * blink, 1.1, calm)
  // 4.6 s the idle resources light up; 4.6–5.5 s the overloaded gauges turn blue.
  m.MP_Lamp.emissiveIntensity = mix(0.05, 1.6, smooth(4.6, 5.0, t))
  m.MP_Overload.emissive.copy(alertColor).lerp(blueColor, smooth(4.6, 5.5, t))
  // The room comes up with the units; the console glows brighter once in sync.
  if (rig.key) rig.key.intensity = mix(6, 26, smooth(0, 1.4, t))
  m.MP_Blue.emissiveIntensity = 1.6 + 0.8 * smooth(6.7, 7.0, t) - 0.5 * smooth(7.0, 7.6, t)
}

// --- AN02–AN05: one material kit in each product's accent -----------------------------
function kitMaterials(accent, light) {
  const glow = () => new MeshStandardMaterial({ color: '#0b0d14', emissive: accent, emissiveIntensity: 0, roughness: 0.5 })
  const data = () => new MeshPhysicalMaterial({ color: new Color(accent).multiplyScalar(0.55), emissive: accent, emissiveIntensity: 0.35, roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.08 })
  return {
    MP_Desk: new MeshPhysicalMaterial({ color: '#0b0e18', metalness: 0.1, roughness: 0.32, clearcoat: 0.8, clearcoatRoughness: 0.18 }),
    MP_Alu: new MeshPhysicalMaterial({ color: '#c8cdd5', metalness: 1, roughness: 0.32, clearcoat: 0.15 }),
    MP_SpaceGrey: new MeshPhysicalMaterial({ color: '#2c3038', metalness: 1, roughness: 0.4 }),
    MP_BlackGlass: new MeshPhysicalMaterial({ color: '#05070c', metalness: 0, roughness: 0.06, clearcoat: 1, clearcoatRoughness: 0.03 }),
    MP_Glass: new MeshPhysicalMaterial({ color: '#dfe6f5', metalness: 0, roughness: 0.04, transparent: true, opacity: 0.18, clearcoat: 1, depthWrite: false }),
    MP_Accent: new MeshStandardMaterial({ color: new Color(accent).multiplyScalar(0.3), emissive: accent, emissiveIntensity: 1.5, roughness: 0.35 }),
    MP_Track: new MeshStandardMaterial({ color: '#1a1f2c', roughness: 0.6 }),
    MP_White: new MeshPhysicalMaterial({ color: '#e9ecf1', roughness: 0.42, clearcoat: 0.3, clearcoatRoughness: 0.3 }),
    MP_Ink: new MeshStandardMaterial({ color: '#1a1e29', roughness: 0.6 }),
    MP_Path: new MeshBasicMaterial({ color: new Color(accent).multiplyScalar(1.6) }),
    MP_PathDim: new MeshStandardMaterial({ color: '#141824', roughness: 0.6 }),
    MP_Signal: new MeshBasicMaterial({ color: new Color(light).multiplyScalar(2) }),
    MP_Alert: new MeshStandardMaterial({ color: '#1a0a08', emissive: ALERT, emissiveIntensity: 2, roughness: 0.3 }),
    MP_Plan: glow(),
    MP_Scan: new MeshBasicMaterial({ color: new Color(light).multiplyScalar(2.4) }),
    MP_Shield: new MeshPhysicalMaterial({ color: light, emissive: accent, emissiveIntensity: 0.18, roughness: 0.05, transparent: true, opacity: 0.16, clearcoat: 1, depthWrite: false, side: DoubleSide }),
    MP_Liquid: new MeshPhysicalMaterial({ color: new Color(accent).multiplyScalar(0.4), emissive: accent, emissiveIntensity: 1.2, roughness: 0.15, clearcoat: 1 }),
    MP_Data: data(),
    MP_Pattern: data(),
    MP_DataLight: new MeshBasicMaterial({ color: new Color(light).multiplyScalar(2) }),
    MP_PatternLine: new MeshBasicMaterial({ color: new Color(light).multiplyScalar(2.5) }),
    MP_Wake: new MeshStandardMaterial({ color: '#05070c', emissive: light, emissiveIntensity: 0, roughness: 0.2 }),
    MP_Glow_A: glow(),
    MP_Glow_B: glow(),
    MP_Glow_C: glow(),
    MP_Glow_D: glow(),
  }
}

const tmpColor = new Color()

// The shared light track: the four units power on in turn, the room comes up;
// extra(m, t, rig) adds the story's own changes.
function kitLight(extra) {
  return (m, t, rig) => {
    m.MP_Glow_A.emissiveIntensity = 0.6 * smooth(0.1, 0.6, t)
    m.MP_Glow_B.emissiveIntensity = 0.6 * smooth(0.35, 0.85, t)
    m.MP_Glow_C.emissiveIntensity = 0.6 * smooth(0.6, 1.1, t)
    m.MP_Glow_D.emissiveIntensity = 0.6 * smooth(0.85, 1.35, t)
    if (rig.key) rig.key.intensity = mix(6, 26, smooth(0, 1.4, t))
    extra?.(m, t, rig)
  }
}

const kit = (i, extra, cam) => {
  const { main, light } = PRODUCTS[i].art.color
  return { materials: () => kitMaterials(main, light), light: kitLight(extra), cam, accent: main }
}

// AN02 camera: phone and pass, then the kiosk, then gate and host, then wide.
// Keys: [time, eye, look] in metres (three.js axes).
const AN02_CAM = [
  [0, [-0.5, 0.78, 1.25], [-0.6, 0.12, 0.08]],
  [2.0, [-0.45, 0.8, 1.25], [-0.55, 0.14, 0.05]],
  [2.6, [-0.08, 0.82, 1.3], [0, 0.3, 0]],
  [3.9, [0.02, 0.8, 1.25], [0.02, 0.3, 0]],
  [4.4, [0.38, 0.82, 1.3], [0.55, 0.2, -0.15]],
  [5.6, [0.4, 0.84, 1.32], [0.55, 0.2, -0.18]],
  [6.4, [0, 1.35, 2.1], [0, 0.1, -0.1]],
  [8, [0, 1.4, 2.15], [0, 0.1, -0.1]],
]

function keyedCam(keys) {
  return (t, pos, look) => {
    let k = 0
    while (k < keys.length - 2 && t > keys[k + 1][0]) k += 1
    const [t0, e0, l0] = keys[k]
    const [t1, e1, l1] = keys[k + 1]
    const u = smooth(t0, t1, t)
    pos.set(mix(e0[0], e1[0], u), mix(e0[1], e1[1], u), mix(e0[2], e1[2], u))
    look.set(mix(l0[0], l1[0], u), mix(l0[1], l1[1], u), mix(l0[2], l1[2], u))
  }
}

export const STORY3D = {
  0: { url: `${MODEL_DIR}story_an01.glb`, materials: an01Materials, light: an01Light },
  // visitorPROS: gate lamps red → violet as it opens (4.1 s); floor plan lights (6.0 s).
  1: {
    url: `${MODEL_DIR}story_an02.glb`,
    ...kit(1, (m, t) => {
      m.MP_Alert.emissive.copy(alertColor).lerp(tmpColor.set(PRODUCTS[1].art.color.main), smooth(4.1, 4.5, t))
      m.MP_Plan.emissiveIntensity = 1.2 * smooth(6.0, 6.6, t)
    }, keyedCam(AN02_CAM)),
  },
  // eHealthPROS: the shield brightens as it closes (4.0–4.9 s).
  2: {
    url: `${MODEL_DIR}story_an03.glb`,
    ...kit(2, (m, t) => {
      m.MP_Shield.emissiveIntensity = 0.18 + 0.3 * smooth(4.0, 4.9, t) - 0.2 * smooth(5.2, 6.0, t)
    }),
  },
  // eDataPROS: the core turns; the hidden pattern lights up (6.2–6.8 s).
  3: {
    url: `${MODEL_DIR}story_an04.glb`,
    ...kit(3, (m, t, rig) => {
      const p = smooth(6.2, 6.8, t)
      m.MP_Pattern.emissive.set(PRODUCTS[3].art.color.main).lerp(tmpColor.set(PRODUCTS[3].art.color.light), p)
      m.MP_Pattern.emissiveIntensity = mix(0.35, 2.2, p)
      const core = rig.node('core_glow')
      if (core) core.rotation.set(0.35 * Math.sin(t * 0.6), t * 0.9, 0)
    }),
  },
  // eSchoolPROS: the phone's screen wakes for the notification (6.2 s). Its
  // first motion is at 2.1 s, so the scroll starts it at 1.5 s (units lit).
  4: {
    url: `${MODEL_DIR}story_an05.glb`,
    start: 1.5,
    ...kit(4, (m, t) => {
      m.MP_Wake.emissiveIntensity = 0.45 * smooth(6.2, 6.5, t)
    }),
  },
}
Object.values(STORY3D).forEach((s) => useGLTF.preload(s.url))

const camPos = new Vector3()
const camLook = new Vector3()

function StoryScene({ story, time }) {
  const { scene, animations } = useGLTF(story.url)
  const mats = useMemo(() => story.materials(), [story])
  const model = useMemo(() => {
    const copy = scene.clone(true)
    copy.traverse((o) => {
      if (o.isMesh && mats[o.material?.name]) o.material = mats[o.material.name]
    })
    return copy
  }, [scene, mats])
  const { actions, mixer } = useAnimations(animations, model)
  const cam = useRef(null)
  const key = useRef(null)
  const shown = useRef(-1)
  // What the light track may change: the key light and named parts of the model.
  const rig = useMemo(() => {
    const nodes = new Map()
    return {
      key: null,
      node: (name) => {
        if (!nodes.has(name)) nodes.set(name, model.getObjectByName(name) ?? null)
        return nodes.get(name)
      },
    }
  }, [model])

  // Every clip is held paused; the scroll sets its time below.
  useEffect(() => {
    const list = Object.values(actions)
    list.forEach((a) => {
      a.play()
      a.paused = true
    })
    shown.current = -1
    return () => list.forEach((a) => a.stop())
  }, [actions])

  useFrame(() => {
    const t = Math.min(DUR - 0.001, Math.max(0, time.current))
    if (Math.abs(t - shown.current) > 1e-4) {
      shown.current = t
      Object.values(actions).forEach((a) => { a.time = t })
      mixer.update(0)
      rig.key = key.current
      story.light(mats, t, rig)
    }
    // The story's own camera, or a slow dolly across the table.
    const c = cam.current
    if (c) {
      if (story.cam) {
        story.cam(t, camPos, camLook)
      } else {
        const u = t / DUR
        camPos.set(mix(-0.12, 0.1, u), mix(1.2, 1.08, u), mix(1.95, 1.78, u))
        camLook.set(mix(-0.04, 0.03, u), 0.12, -0.06)
      }
      c.position.copy(camPos)
      c.lookAt(camLook)
    }
  })

  return (
    <>
      {/* manual: keep the texture's 16:9, not the window's shape (drei would
          otherwise set the aspect from the canvas and stretch the story). */}
      <PerspectiveCamera ref={cam} makeDefault manual fov={34} aspect={TEX_W / TEX_H} near={0.05} far={20} position={[0, 1.2, 1.95]} />
      <color attach="background" args={['#050b16']} />
      <fog attach="fog" args={['#050b16', 2.6, 5.5]} />
      <Environment resolution={128} frames={1} environmentIntensity={0.7}>
        <Lightformer form="rect" intensity={2} position={[0, 4, 1]} rotation={[Math.PI / 2, 0, 0]} scale={[6, 3, 1]} />
        <Lightformer form="rect" intensity={1.6} color="#9fc0ff" position={[-4, 1.5, 1]} rotation={[0, Math.PI / 2, 0]} scale={[0.5, 4, 1]} />
        <Lightformer form="rect" intensity={1.6} position={[4, 1.5, 1]} rotation={[0, -Math.PI / 2, 0]} scale={[0.5, 4, 1]} />
      </Environment>
      <ambientLight intensity={0.12} color="#9fb8ff" />
      <spotLight ref={key} position={[-1.2, 2.6, 1.6]} angle={0.55} penumbra={1} intensity={6} distance={8} color="#f4f1ea" />
      <pointLight position={[0, 0.5, -0.4]} intensity={1.2} distance={2.2} color={story.accent ?? BLUE} />
      <primitive object={model} />
    </>
  )
}

// The display glass that shows a 3D story. scrub() → { k, p } for the active
// product k; this station's story is at p × 8 s while it is the active one,
// at its start before and at its end after (story.start skips an empty opening).
// The texture renders only while on; off, the time jumps to its place, so the
// last frames drawn show the right end state. onTexture receives the texture,
// so the station's device screens can show it too.
export function Story3DScreen({ i, story, scrub, on, w, h, onTexture, ...props }) {
  const start = story.start ?? 0
  const time = useRef(start)
  useFrame((_, dt) => {
    const { k, p } = scrub()
    const goal = start + (k === i ? p : k > i ? 1 : 0) * (DUR - start)
    time.current = on ? time.current + (goal - time.current) * (1 - Math.exp(-dt * 9)) : goal
  })
  return (
    <mesh {...props}>
      <planeGeometry args={[w, h]} />
      <meshBasicMaterial toneMapped={false} fog={false}>
        <RenderTexture ref={onTexture} attach="map" width={TEX_W} height={TEX_H} samples={4} frames={on ? Infinity : 2}>
          <StoryScene story={story} time={time} />
        </RenderTexture>
      </meshBasicMaterial>
    </mesh>
  )
}

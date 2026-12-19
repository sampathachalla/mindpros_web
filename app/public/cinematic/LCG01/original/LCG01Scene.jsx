// LCG-01 for React Three Fiber. Needs three r160 or newer, @react-three/fiber and @react-three/drei.
// Put LCG01_S03.gltf, LCG01_S03.bin, signals.json and the textures folder in public/models/.
//
//   const progress = useRef(0)   // 0 to 1, for example from GSAP ScrollTrigger
//   <Canvas gl={{ toneMapping: THREE.AgXToneMapping, logarithmicDepthBuffer: true }}>
//     <color attach="background" args={['#10161d']} />
//     <Suspense fallback={null}><LCG01Scene progress={progress} /></Suspense>
//     {/* your lights, plus an <Environment>: without reflections the metals look black */}
//   </Canvas>
//
// Without `progress` the animation plays by itself and repeats.
import { useEffect, useMemo } from 'react'
import { useFrame, useLoader, useThree } from '@react-three/fiber'
import { useGLTF } from '@react-three/drei'
import * as THREE from 'three'

const MODEL = '/models/LCG01_S03.gltf'
const SIGNALS = '/models/signals.json'

// The glow formulas of the Blender materials. s is the distance along a path (or the order of a block), across is -1 to 1
// over its width. `values` are read from signals.json for every object; `alpha` hides what isn't drawn yet.
const ACTIVITY = (s, peak, low) => `(exp(-2.4 * max(activity - ${s}, 0.0)) * ${peak} + ${low}) * ramp(activity - ${s}, 0.0, 0.12)`
const CHANNEL = (head, fall, peak, low) => `(exp(-${fall} * max(${head} - s, 0.0)) * ${peak} + ${low}) * ramp(${head} - s, 0.0, 0.12)`
const PULSE = '(pulse_head - s) * pulse_direction'
const GLOW = {
  MAT_UNIT_SIGNAL: {
    along: '_trace_s', values: ['drawn', 'pulse', 'spacing', 'tail', 'gain'],
    glow: 'exp(-tail * fract((pulse - s) / spacing) * spacing) * ramp(pulse - s, 0.0, 0.06) * gain * 4.0',
    alpha: 'ramp(drawn - s, 0.0, 0.25)',
  },
  MAT_UNIT_LINK: { along: '_trace_s', values: ['activity'], glow: ACTIVITY('s', '3.0', '0.8') },
  MAT_UNIT_LOGIC: { along: '_order', values: ['activity'], glow: ACTIVITY('s', '3.5', '1.0') },
  MAT_UNIT_RECEIVER: { values: ['level'], glow: 'level * 1.4' },
  MAT_SCHEDULER_LINK: { along: '_trace_s', values: ['activity', 'preview'], glow: `${ACTIVITY('s', '3.0', '0.8')} + preview * 0.8` },
  MAT_SCHEDULER_LOGIC: { along: '_order', values: ['activity', 'preview'], glow: `${ACTIVITY('s', '3.5', '1.0')} + preview * 0.8` },
  MAT_COPPER_PATHWAY: {
    along: '_trace_s', values: ['path_head', 'path_pulse'],
    glow: 'ramp(path_pulse - s, 0.0, 0.02) * exp(-16.0 * max(path_pulse - s, 0.0)) * 2.5',
    alpha: 'ramp(path_head - s, 0.0, 0.03)',
  },
  MAT_COPPER_PULSE: {
    along: '_trace_s', across: true, values: ['pulse_head', 'pulse_strength'],
    glow: '(exp(-12.0 * max(pulse_head - s, 0.0)) * 11.0 + exp(-2.2 * max(pulse_head - s, 0.0)) * 2.2) * ramp(pulse_head - s, 0.0, 0.06) * mix(1.0, 0.08, ramp(abs(across), 0.15, 0.8)) * pulse_strength',
  },
  MAT_MODULE_PATHWAY: {
    along: '_trace_s', values: ['signal', 'pulse_head', 'pulse_direction', 'pulse_gain'],
    glow: `(exp(-2.5 * max(signal - s, 0.0)) * 8.0 + 0.45) * ramp(signal - s, 0.0, 0.12) + ramp(${PULSE}, 0.0, 0.25) * exp(-1.6 * max(${PULSE}, 0.0)) * 3.0 * pulse_gain`,
  },
  MAT_SIGNAL_GLOW: {
    along: '_trace_s', across: true, soft: true, values: ['pulse_head', 'pulse_direction', 'signal_glow', 'pulse_gain'],
    glow: 'pulse_gain * 9.0',
    alpha: `ramp(${PULSE}, 0.0, 0.3) * (1.0 - ramp(${PULSE}, 0.2, 2.4)) * (1.0 - across * across) * signal_glow`,
  },
  MAT_MODULE_CHANNEL: { along: '_trace_s', values: ['channel_head', 'selected'], glow: `${CHANNEL('channel_head', '4.0', '6.0', '1.4')} * (selected * 0.7 + 1.0)` },
  MAT_PROC_LIGHT_CHANNEL: { along: '_trace_s', values: ['perimeter_head', 'response'], glow: `${CHANNEL('perimeter_head', '3.0', '7.0', '1.6')} * (response * 0.9 + 1.0)` },
  MAT_PROC_CONTACT_ACTIVE: { along: '_order', values: ['contact_head', 'response'], glow: `${CHANNEL('contact_head', '2.5', '2.5', '0.06')} * (response * 2.5 + 1.0)` },
  MAT_COVER_SEAM: {
    along: '_trace_s', soft: true, values: ['seam_head', 'seam_level'],
    glow: '5.0',
    alpha: 'ramp(seam_head - s, 0.0, 0.5) * seam_level',
  },
  MAT_LOGO_BLUE: { values: ['logo_strength'], glow: 'logo_strength * 0.55' },
  MAT_LOGO_SILVER: { values: ['logo_strength'], glow: 'logo_strength * 0.12' },
  MAT_MODULE_ICON: { values: ['activation'], glow: 'activation * 0.1' },
}

function signalMaterial(source, rule, uniforms) {
  const material = source.clone()
  if (rule.soft) Object.assign(material, { transparent: true, opacity: 1, alphaTest: 0, depthWrite: false })
  else if (rule.alpha) material.alphaTest = 0.5
  // Uniforms get a prefix, so their names can't clash with three.js.
  const named = (code) => rule.values.reduce((text, v) => text.replace(new RegExp(`\\b${v}\\b`, 'g'), `lcg_${v}`), code)
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, uniforms)
    const varyings = `${rule.along ? 'varying float vAlong;' : ''} ${rule.across ? 'varying float vAcross;' : ''}`
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', `#include <common>
        ${varyings} ${rule.along ? `attribute float ${rule.along};` : ''} ${rule.across ? 'attribute float _trace_u;' : ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        ${rule.along ? `vAlong = ${rule.along};` : ''} ${rule.across ? 'vAcross = _trace_u;' : ''}`)
    const setup = `${rule.along ? 'float s = vAlong;' : ''} ${rule.across ? 'float across = vAcross;' : ''}`
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>
        ${varyings} ${rule.values.map((v) => `uniform float lcg_${v};`).join(' ')}
        float ramp(float v, float a, float b) { return clamp((v - a) / (b - a), 0.0, 1.0); }`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        { ${setup} totalEmissiveRadiance *= ${named(rule.glow)}; }`)
    if (rule.alpha) shader.fragmentShader = shader.fragmentShader.replace('#include <alphatest_fragment>', `
        { ${setup} diffuseColor.a = ${named(rule.alpha)}; }
        #include <alphatest_fragment>`)
  }
  material.customProgramCacheKey = () => `lcg01-${source.name}`
  return material
}

// keys: [[frame, value], ...] with straight lines between them
function valueAt(keys, frame) {
  if (!keys) return 0
  let low = 0
  let high = keys.length - 1
  if (frame <= keys[0][0]) return keys[0][1]
  if (frame >= keys[high][0]) return keys[high][1]
  while (high - low > 1) {
    const middle = (low + high) >> 1
    if (keys[middle][0] <= frame) low = middle
    else high = middle
  }
  const [a, x] = keys[low]
  const [b, y] = keys[high]
  return x + ((y - x) * (frame - a)) / (b - a)
}

function useSignals() {
  const text = useLoader(THREE.FileLoader, SIGNALS)
  return useMemo(() => JSON.parse(text), [text])
}

export default function LCG01Scene({ progress, useSceneCamera = true }) {
  const { scene, animations, cameras } = useGLTF(MODEL)
  const signals = useSignals()
  const set = useThree((state) => state.set)
  const size = useThree((state) => state.size)

  // All clips belong together: each one moves one object over the same 33 seconds.
  const { mixer, actions } = useMemo(() => {
    const player = new THREE.AnimationMixer(scene)
    return {
      mixer: player,
      actions: animations.map((clip) => {
        const action = player.clipAction(clip).play()
        action.paused = true // the time is set by hand below, so scrolling back works too
        return action
      }),
    }
  }, [scene, animations])

  const live = useMemo(() => {
    const list = []
    scene.traverse((mesh) => {
      if (!mesh.isMesh) return
      const source = mesh.userData.lcgSource ?? mesh.material
      const rule = GLOW[source.name]
      const keys = signals.objects[mesh.name] ?? signals.objects[mesh.parent?.name]
      if (!rule || !keys) return
      const uniforms = Object.fromEntries(rule.values.map((v) => [`lcg_${v}`, { value: 0 }]))
      mesh.userData.lcgSource = source
      mesh.material = signalMaterial(source, rule, uniforms)
      rule.values.forEach((v) => list.push({ uniform: uniforms[`lcg_${v}`], keys: keys[v] }))
    })
    return list
  }, [scene, signals])

  useEffect(() => {
    if (!useSceneCamera) return
    const camera = cameras[0]
    camera.aspect = size.width / size.height
    camera.updateProjectionMatrix()
    set({ camera })
  }, [cameras, set, size, useSceneCamera])

  useFrame(({ clock }) => {
    const { fps, firstFrame, lastFrame } = signals
    const share = progress ? THREE.MathUtils.clamp(progress.current, 0, 1) : (clock.elapsedTime % (lastFrame / fps)) / (lastFrame / fps)
    const frame = firstFrame + share * (lastFrame - firstFrame)
    const time = frame / fps + 1e-4
    actions.forEach((action) => { action.time = Math.min(time, action.getClip().duration) })
    mixer.update(0)
    // Signals cut together with the picture at the start of a frame.
    live.forEach(({ uniform, keys }) => { uniform.value = valueAt(keys, frame) })
  })

  return <primitive object={scene} />
}

useGLTF.preload(MODEL)
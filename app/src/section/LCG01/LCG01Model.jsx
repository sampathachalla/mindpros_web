import { useEffect, useLayoutEffect, useMemo, useRef } from 'react'
import { useGLTF } from '@react-three/drei'
import { addAfterEffect, useFrame, useLoader, useThree } from '@react-three/fiber'
import { AnimationMixer, FileLoader, LoopOnce, Quaternion, Vector3 } from 'three'
import sampleKeyframes from '../../utils/cinematic/sampleKeyframes'
import LCG01Camera from './LCG01Camera'
import { lcg01Config } from './LCG01Config'
import { gltfSeconds } from './LCG01Playhead'

// The shader rules below are from the LCG01 Blender web export.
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

function syncScaleVisibility(object) {
  const { x, y, z } = object.scale
  object.visible = x !== 0 || y !== 0 || z !== 0
}

export default function LCG01Model({ playheadRef, invalidateStageRef, onReady, inspection, reportFrameRef, layout }) {
  const { scene: source, animations } = useGLTF(lcg01Config.assets.model, false, false)
  const signalText = useLoader(FileLoader, lcg01Config.assets.signals)
  const signals = useMemo(() => JSON.parse(signalText), [signalText])
  const scene = useMemo(() => source.clone(), [source])
  const camera = scene.getObjectByName(lcg01Config.camera.name)
  const inspectionEnabled = import.meta.env.DEV && Boolean(inspection)
  const fixedCamera = useMemo(() => {
    if (!inspectionEnabled || !camera) return null
    const fixed = camera.clone(false)
    fixed.name = 'CAM_MAIN (frame 1)'
    return fixed
  }, [camera, inspectionEnabled])
  const activeCamera = inspection?.camera === 'fixed' && fixedCamera ? fixedCamera : camera
  const onClips = inspection?.onClips
  const onRender = inspection?.onRender
  const playback = useRef(null)
  const heldViewRef = useRef(null)
  const invalidate = useThree((state) => state.invalidate)
  const gl = useThree((state) => state.gl)

  useEffect(() => {
    if (!import.meta.env.DEV || !onClips) return
    onClips(animations.map(({ name, duration, tracks }) => ({
      name, duration,
      start: Math.min(...tracks.map(({ times }) => times[0])),
      tracks: tracks.map(({ name: trackName, times }) => ({ name: trackName, keys: times.length })),
    })))
  }, [animations, onClips])

  useEffect(() => {
    if (!import.meta.env.DEV || !onRender) return
    return addAfterEffect(() => {
      if (!playback.current?.ready) return
      const { calls, triangles } = gl.info.render
      onRender({ calls, triangles })
    })
  }, [gl, onRender])

  useLayoutEffect(() => {
    const mixer = new AnimationMixer(scene)
    // The export encodes visibility as STEP tracks with exact zero scale.
    // Skip those subtrees rather than submitting degenerate primitives.
    const scaleTargets = new Set()
    for (const clip of animations) {
      for (const track of clip.tracks) {
        if (!track.name.endsWith('.scale')) continue
        const object = scene.getObjectByName(track.name.slice(0, -6))
        if (object?.visible) scaleTargets.add(object)
      }
    }
    const actions = animations.map((clip) => {
      const action = mixer.clipAction(clip)
      action.setLoop(LoopOnce, 1)
      action.clampWhenFinished = true
      action.play()
      action.paused = true
      return { action, duration: clip.duration }
    })
    const materials = []
    const signalTracks = []
    scene.traverse((mesh) => {
      if (!mesh.isMesh) return
      const original = mesh.material
      const rule = GLOW[original.name]
      const keys = signals.objects[mesh.name] ?? signals.objects[mesh.parent?.name]
      if (!rule || !keys) return
      const uniforms = Object.fromEntries(rule.values.map((name) => [`lcg_${name}`, { value: 0 }]))
      const material = signalMaterial(original, rule, uniforms)
      mesh.material = material
      materials.push({ mesh, original, material })
      rule.values.forEach((name) => signalTracks.push({ uniform: uniforms[`lcg_${name}`], keys: keys[name] }))
    })

    const readCamera = (frame, view) => {
      actions.forEach(({ action }) => { action.time = Math.fround(gltfSeconds(frame)) })
      mixer.update(0)
      scene.updateMatrixWorld(true)
      camera.getWorldPosition(view.position)
      camera.getWorldQuaternion(view.quaternion)
      return view
    }
    const { holdBoard } = lcg01Config.camera
    const right = readCamera(holdBoard.frame, { position: new Vector3(), quaternion: new Quaternion() })
    const processor = readCamera(holdBoard.zoom[1], { position: new Vector3(), quaternion: new Quaternion() })
    // The board is centered on x = 0, so mirroring the camera there puts it on the left at the same size.
    const { x, y, z, w } = right.quaternion
    const left = { position: right.position.clone().setX(-right.position.x), quaternion: new Quaternion(x, -y, -z, w) }
    heldViewRef.current = { right, left, processor }
    if (fixedCamera) readCamera(lcg01Config.animation.firstFrame, fixedCamera)

    playback.current = { mixer, actions, signalTracks, scaleTargets, lastFrame: null }
    invalidateStageRef.current = invalidate
    invalidate()

    return () => {
      invalidateStageRef.current = null
      playback.current = null
      mixer.stopAllAction()
      mixer.uncacheRoot(scene)
      for (const object of scaleTargets) object.visible = true
      materials.forEach(({ mesh, original, material }) => {
        mesh.material = original
        material.dispose()
      })
    }
  }, [animations, camera, fixedCamera, invalidate, invalidateStageRef, scene, signals])

  useFrame(() => {
    const state = playback.current
    if (!state) return
    const { frame, seconds } = playheadRef.current
    if (state.lastFrame === frame) return
    state.lastFrame = frame
    const { mixer, actions, signalTracks, scaleTargets } = state
    // glTF input accessors use Float32, including the exact boundaries of STEP keys.
    const time = Math.fround(seconds)
    actions.forEach(({ action, duration }) => { action.time = Math.min(time, duration) })
    mixer.update(0)
    for (const object of scaleTargets) syncScaleVisibility(object)
    signalTracks.forEach(({ uniform, keys }) => { uniform.value = sampleKeyframes(keys, frame) })
    if (import.meta.env.DEV) reportFrameRef?.current?.(playheadRef.current)
    if (!playback.current.ready) {
      playback.current.ready = true
      onReady()
    }
  })

  if (!camera?.isPerspectiveCamera) throw new Error('LCG01 is missing its authored camera')

  return (
    <>
      <primitive object={scene} dispose={null} />
      <LCG01Camera key={activeCamera.name} camera={activeCamera} layout={layout}
        board={activeCamera === camera ? scene.getObjectByName('PCB_L01_MASK') : null}
        heldViewRef={heldViewRef}
        playheadRef={playheadRef}
      />
    </>
  )
}

// LCG03 + LCG04 · light that moves: pulses and lines along a path. A copper
// line is a connection, a cool white pulse is work moving, amber waits for a person.
import { useMemo, useRef } from 'react'
import { extend } from '@react-three/fiber'
import { shaderMaterial } from '@react-three/drei'
import { clamp } from '../story/clock'
import { useShotFrame } from './parts'

const ADDITIVE = 2 // three's AdditiveBlending
const DOUBLE = 2 // three's DoubleSide
export const TINT = { cool: [0.72, 0.88, 1], copper: [1, 0.46, 0.2], amber: [1, 0.55, 0.14], mint: [0.3, 1, 0.68] }

// uv = along (in units of length) and across (-1 to 1), aNext = direction of the line.
const TraceMaterial = shaderMaterial(
  { uTint: TINT.cool, uWidth: 0.05, uHead: 0, uTail: 0, uGain: 1, uFade: 1 },
  `attribute vec3 aNext; uniform float uWidth; varying vec2 vAt;
  void main() {
    vAt = uv;
    vec4 p = modelViewMatrix * vec4(position, 1.);
    vec3 dir = (modelViewMatrix * vec4(aNext, 0.)).xyz;
    vec3 side = cross(dir, p.xyz);
    p.xyz += side / max(length(side), 1e-5) * uv.y * uWidth;
    gl_Position = projectionMatrix * p;
  }`,
  `uniform vec3 uTint; uniform float uHead, uTail, uGain, uFade; varying vec2 vAt;
  void main() {
    if (vAt.x > uHead || vAt.x < uTail) discard;
    float along = mix(1., smoothstep(uTail, uHead, vAt.x), uFade);
    float core = exp(-vAt.y * vAt.y * 30.) * 1.6, halo = exp(-vAt.y * vAt.y * 4.) * .32 - .006;
    gl_FragColor = vec4(uTint * uGain * along * along * (core + max(0., halo)), 1.);
  }`,
)
extend({ TraceMaterial })

export const lengthOf = (line) => line.slice(1).reduce((sum, p, i) => sum + Math.hypot(...p.map((v, j) => v - line[i][j])), 0)
export function pointOn(line, far) {
  let left = far
  for (let i = 1; i < line.length; i += 1) {
    const d = line[i].map((v, j) => v - line[i - 1][j])
    const n = Math.hypot(...d)
    if (left <= n || i === line.length - 1) return line[i - 1].map((v, j) => v + d[j] * clamp(left / (n || 1)))
    left -= n
  }
  return line[0]
}

function ribbon(lines) {
  const at = []
  const uv = []
  const next = []
  const index = []
  for (const line of lines) {
    // Corners get points close together, so that the ribbon bends instead of folding.
    const fine = line.flatMap((p, i) => {
      if (i === 0) return [p]
      const q = line[i - 1]
      const n = Math.hypot(...p.map((v, j) => v - q[j]))
      const e = Math.min(0.3, 0.04 / n)
      return [e, 0.25, 0.5, 0.75, 1 - e, 1].map((k) => p.map((v, j) => q[j] + (v - q[j]) * k))
    })
    const start = at.length / 3
    let far = 0
    fine.forEach((p, i) => {
      if (i > 0) far += Math.hypot(...p.map((v, j) => v - fine[i - 1][j]))
      const a = fine[Math.max(0, i - 1)]
      const b = fine[Math.min(fine.length - 1, i + 1)]
      for (const side of [-1, 1]) {
        at.push(...p)
        next.push(b[0] - a[0], b[1] - a[1], b[2] - a[2])
        uv.push(far, side)
      }
      if (i > 0) {
        const v = start + i * 2
        index.push(v - 2, v - 1, v, v - 1, v + 1, v)
      }
    })
  }
  return { at: new Float32Array(at), uv: new Float32Array(uv), next: new Float32Array(next), index: new Uint32Array(index) }
}

// The one real light that travels with a pulse. The Director turns it off
// at the start of every frame; the brightest pulse in view takes it.
export const pulseLight = { ref: null, strength: 0 }

// A line of light. update(t) returns [head, brightness, tail], head and tail 0 to 1 along
// the longest line; without a tail the whole line up to the head stays lit.
export function Trace({ lines, width = 0.05, tint = 'cool', glow = 0, update, ...props }) {
  const mesh = useRef(null)
  const material = useRef(null)
  const { data, long } = useMemo(() => ({ data: ribbon(lines), long: Math.max(...lines.map(lengthOf)) }), [lines])
  useShotFrame((t) => {
    const [head, gain, tail] = update(t)
    mesh.current.visible = head > 0.0005 && gain > 0.004 && (tail === undefined || (tail < head && tail < 1))
    if (!mesh.current.visible) return
    material.current.uHead = head >= 1 ? long * 2 : head * long
    material.current.uTail = (tail ?? -1) * long
    material.current.uFade = tail === undefined ? 0 : 1
    material.current.uGain = gain
    if (glow && pulseLight.ref && gain * glow > pulseLight.strength && head < 1.02) {
      pulseLight.strength = gain * glow
      const [x, y, z] = pointOn(lines[0], head * long)
      mesh.current.localToWorld(pulseLight.ref.position.set(x, y + 0.18, z + 0.1))
      pulseLight.ref.intensity = gain * glow
      pulseLight.ref.color.setRGB(...TINT[tint])
    }
  })
  return (
    <mesh ref={mesh} visible={false} frustumCulled={false} renderOrder={8} {...props}>
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" args={[data.at, 3]} />
        <bufferAttribute attach="attributes-uv" args={[data.uv, 2]} />
        <bufferAttribute attach="attributes-aNext" args={[data.next, 3]} />
        <bufferAttribute attach="index" args={[data.index, 1]} />
      </bufferGeometry>
      <traceMaterial ref={material} uTint={TINT[tint]} uWidth={width} transparent depthWrite={false} blending={ADDITIVE} side={DOUBLE} />
    </mesh>
  )
}

// A pulse that runs along one line between two times.
export function Pulse({ line, from, to, long = 0.22, tint = 'cool', width = 0.06, glow = 3, gain = 1.8 }) {
  const lines = useMemo(() => [line], [line])
  return (
    <Trace
      lines={lines}
      width={width}
      tint={tint}
      glow={glow}
      update={(t) => {
        const k = (t - from) / (to - from)
        if (k <= 0 || k >= 1 + long) return [0, 0]
        return [Math.min(1, k), gain, Math.max(0, k - long)]
      }}
    />
  )
}

// A line that is drawn between two times and then stays, until `off` if given.
export function Line({ line, from, to, off = Infinity, tint = 'copper', width = 0.035, gain = 0.8 }) {
  const lines = useMemo(() => (Array.isArray(line[0][0]) ? line : [line]), [line])
  return <Trace lines={lines} width={width} tint={tint} update={(t) => [clamp((t - from) / (to - from)), gain * clamp(1 - (t - off) / 0.15)]} />
}

// LCG09 · everything made of light: glowing points and lines that draw
// themselves. Amber is the visitor's need, blue is the answer coming back.
import { useMemo, useRef } from 'react'
import { extend, useFrame } from '@react-three/fiber'
import { shaderMaterial } from '@react-three/drei'
import { clock } from '../story/clock'
import { WARM } from './shapes'

const ADDITIVE = 2 // three's AdditiveBlending
const DOUBLE = 2 // three's DoubleSide

// uv = corner, aGlow = size and strength. Always faces the camera.
const GlowMaterial = shaderMaterial(
  {},
  `attribute vec2 aGlow; attribute vec3 aTint; varying vec2 vAt; varying vec3 vC;
  void main() {
    vAt = uv; vC = aTint * aGlow.y;
    vec4 p = modelViewMatrix * vec4(position, 1.);
    p.xy += uv * aGlow.x * .5;
    gl_Position = projectionMatrix * p;
  }`,
  `varying vec2 vAt; varying vec3 vC;
  void main() {
    float d = dot(vAt, vAt);
    float fall = max(0., exp(-d * 5.) - .0067) * .55 + exp(-d * 90.) * 2.2;
    gl_FragColor = vec4(vC * fall, 1.);
  }`,
)

// uv = along (0 to 1) and across (-1 to 1), aNext = direction of the line.
const TraceMaterial = shaderMaterial(
  { uTint: WARM, uWidth: 0.02, uHead: 0, uGain: 1, uBase: 0.55 },
  `attribute vec3 aNext; uniform float uWidth; varying vec2 vAt;
  void main() {
    vAt = uv;
    vec4 p = modelViewMatrix * vec4(position, 1.);
    vec3 dir = (modelViewMatrix * vec4(aNext, 0.)).xyz;
    vec3 side = cross(dir, p.xyz);
    p.xyz += side / max(length(side), 1e-5) * uv.y * uWidth;
    gl_Position = projectionMatrix * p;
  }`,
  `uniform vec3 uTint; uniform float uHead, uGain, uBase; varying vec2 vAt;
  void main() {
    if (vAt.x > uHead) discard;
    float edge = exp(-vAt.y * vAt.y * 4.5);
    float tip = uHead < .999 ? 1.6 * exp(-(uHead - vAt.x) * 14.) : 0.;
    gl_FragColor = vec4(uTint * uGain * edge * (uBase + tip), 1.);
  }`,
)
extend({ GlowMaterial, TraceMaterial })

const CORNERS = [-1, -1, 1, -1, 1, 1, -1, 1]
const quads = (count) => {
  const index = new Uint32Array(count * 6)
  for (let i = 0; i < count; i += 1) index.set([0, 1, 2, 0, 2, 3].map((v) => v + i * 4), i * 6)
  return index
}
const allWarm = () => WARM

// Many glowing points in one draw. update(T, put) runs every frame and calls
// put(i, position, size, strength) for the points that are lit. `tint` and
// `update` must keep their identity between renders.
export function Glows({ count, tint = allWarm, update }) {
  const geometry = useRef(null)
  const data = useMemo(() => ({
    at: new Float32Array(count * 12),
    uv: Float32Array.from({ length: count * 8 }, (_, i) => CORNERS[i % 8]),
    glow: new Float32Array(count * 8),
    tint: Float32Array.from({ length: count * 12 }, (_, i) => tint(Math.floor(i / 12))[i % 3]),
    index: quads(count),
  }), [count, tint])
  useFrame(() => {
    const { attributes } = geometry.current
    const at = attributes.position.array
    const glow = attributes.aGlow.array
    glow.fill(0)
    update(clock.T, (i, [x, y, z], size, strength) => {
      for (let c = 0; c < 4; c += 1) {
        at.set([x, y, z], i * 12 + c * 3)
        glow[i * 8 + c * 2] = size
        glow[i * 8 + c * 2 + 1] = strength
      }
    })
    attributes.position.needsUpdate = true
    attributes.aGlow.needsUpdate = true
  })
  return (
    <mesh frustumCulled={false} renderOrder={9}>
      <bufferGeometry ref={geometry}>
        <bufferAttribute attach="attributes-position" args={[data.at, 3]} />
        <bufferAttribute attach="attributes-uv" args={[data.uv, 2]} />
        <bufferAttribute attach="attributes-aGlow" args={[data.glow, 2]} />
        <bufferAttribute attach="attributes-aTint" args={[data.tint, 3]} />
        <bufferAttribute attach="index" args={[data.index, 1]} />
      </bufferGeometry>
      <glowMaterial transparent depthWrite={false} blending={ADDITIVE} side={DOUBLE} />
    </mesh>
  )
}

function ribbon(lines) {
  const at = []
  const uv = []
  const next = []
  const index = []
  for (const line of lines) {
    const start = at.length / 3
    const far = [0]
    for (let i = 1; i < line.length; i += 1) far.push(far[i - 1] + Math.hypot(...line[i].map((v, j) => v - line[i - 1][j])))
    line.forEach((p, i) => {
      const a = line[Math.max(0, i - 1)]
      const b = line[Math.min(line.length - 1, i + 1)]
      for (const side of [-1, 1]) {
        at.push(...p)
        next.push(b[0] - a[0], b[1] - a[1], b[2] - a[2])
        uv.push(far[i] / far.at(-1), side)
      }
      if (i > 0) {
        const v = start + i * 2
        index.push(v - 2, v - 1, v, v - 1, v + 1, v)
      }
    })
  }
  return { at: new Float32Array(at), uv: new Float32Array(uv), next: new Float32Array(next), index: new Uint32Array(index) }
}

// Lines of light, all drawn at the same time. update(T) returns [how much is
// drawn, brightness]. `lines` must keep its identity between renders.
export function Trace({ lines, width = 0.02, tint = WARM, base = 0.55, update, ...props }) {
  const mesh = useRef(null)
  const material = useRef(null)
  const data = useMemo(() => ribbon(lines), [lines])
  useFrame(() => {
    const [head, gain] = update(clock.T)
    mesh.current.visible = head > 0.001 && gain > 0.004
    material.current.uHead = head >= 1 ? 2 : head
    material.current.uGain = gain
  })
  return (
    <mesh ref={mesh} frustumCulled={false} renderOrder={8} {...props}>
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" args={[data.at, 3]} />
        <bufferAttribute attach="attributes-uv" args={[data.uv, 2]} />
        <bufferAttribute attach="attributes-aNext" args={[data.next, 3]} />
        <bufferAttribute attach="index" args={[data.index, 1]} />
      </bufferGeometry>
      <traceMaterial ref={material} uTint={tint} uWidth={width} uBase={base} transparent depthWrite={false} blending={ADDITIVE} side={DOUBLE} />
    </mesh>
  )
}

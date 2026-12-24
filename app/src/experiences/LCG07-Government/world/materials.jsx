// LCG07 · materials. Hardware surfaces in the site's look (graphite, black
// glass, brushed silver) and the light materials: sky blue for the world, gold
// only for the client requirement moving to completion.
import { shaderMaterial } from '@react-three/drei'
import { extend } from '@react-three/fiber'
import { story } from '../story/clock'

const ADDITIVE = 2 // three's AdditiveBlending
const DOUBLE = 2 // three's DoubleSide

// Every light line, window and gold path. Mesh data from build_world.py: uv =
// along and across, uv1.x = length, colour = brightness, delay, flow seed.
const SignalMaterial = shaderMaterial(
  { uTime: 0, uReveal: 9, uHead: 2, uGain: 1, uGold: 0, uWave: 0, uFlow: 1, uFlat: 0, uFog: 0.009, uPlot: [story.plot[0], story.plot[1]] },
  `attribute vec2 uv1; attribute vec4 color;
  varying vec2 vUv; varying vec3 vData, vWorld; varying float vLen;
  void main() {
    vUv = uv; vData = color.rgb; vLen = uv1.x;
    vec4 w = modelMatrix * vec4(position, 1.); vWorld = w.xyz;
    gl_Position = projectionMatrix * viewMatrix * w;
  }`,
  `uniform float uTime, uReveal, uHead, uGain, uGold, uWave, uFlow, uFlat, uFog; uniform vec2 uPlot;
  varying vec2 vUv; varying vec3 vData, vWorld; varying float vLen;
  const vec3 COOL = vec3(.20, .62, 1.); const vec3 GOLD = vec3(1., .50, .13);
  void main() {
    if (vUv.x > smoothstep(vData.y, vData.y + .4, uReveal) + .0001 || vUv.x > uHead) discard;
    float across = vUv.y * 2. - 1.;
    float edge = mix(exp(-across * across * 4.), 1., uFlat);
    float pulse = smoothstep(.90, 1., fract(vUv.x * vLen * .055 - uTime * .10 * (vData.z > .5 ? 1. : -1.) + vData.z * 7.)) * uFlow;
    float trail = uHead < 1.5 ? .22 + 1.5 * exp(-(uHead - vUv.x) * vLen / 7.) : 1.;
    float d = distance(vWorld.xz, uPlot);
    float lit = step(.01, uWave);
    float wave = (1. - smoothstep(uWave - 14., uWave, d)) * lit;
    float ring = exp(-pow(d - uWave, 2.) * .02) * lit;
    vec3 c = mix(COOL, vec3(.56, .79, 1.), uFlat);
    c = mix(c, GOLD, max(uGold, wave * mix(.9, .25, uFlat)));
    float far = distance(vWorld, cameraPosition) * uFog;
    gl_FragColor = vec4(c * vData.x * uGain * edge * trail * (.45 + 1.7 * pulse + .5 * wave + .8 * ring) * exp(-far * far), 1.);
  }`,
)

// The glowing pixel blocks the camera flies through: each block takes its
// colour from its own spot on the city picture.
const PixelMaterial = shaderMaterial(
  { uMap: null, uCell: [story.pitch / 9, story.pitch / 16], uPitch: 0.15 },
  `uniform sampler2D uMap; uniform vec2 uCell; uniform float uPitch; varying vec3 vC, vN; varying float vZ;
  void main() {
    vec2 at = instanceMatrix[3].xy / uPitch + .5;
    vec3 t = textureLod(uMap, .5 + floor(at) * uCell, 1.4).rgb;
    vC = t / max(1., max(t.r, max(t.g, t.b))) * .3 * (.75 + .25 * floor(fract(at.x) * 3.)) + vec3(.003, .007, .014);
    vN = normal; vZ = position.z;
    gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.);
  }`,
  `varying vec3 vC, vN; varying float vZ;
  void main() { gl_FragColor = vec4(vC * (abs(vN.z) > .5 ? 1. : .35 + .5 * smoothstep(-.5, .5, vZ)), 1.); }`,
)

// The vertical monitor's picture: the live city, which turns into its
// three-part pixels as the camera comes close. uv 0..1 over the 9:16 screen.
const ScreenMaterial = shaderMaterial(
  { uMap: null, uPixels: 1, uCells: [9 / story.pitch, 16 / story.pitch] },
  'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  `uniform sampler2D uMap; uniform float uPixels; uniform vec2 uCells; varying vec2 vUv;
  void main() {
    vec2 g = (vUv - .5) * uCells;
    float w = fwidth(g.x);
    vec3 a = texture2D(uMap, vUv).rgb;
    vec3 b = textureLod(uMap, .5 + floor(g + .5) / uCells, 1.4).rgb;
    b = b / (1. + b * .25);
    vec2 f = fract(g + .5) - .5;
    float y = 1. - smoothstep(.40 - w * .5, .40 + w * .5, abs(f.y));
    vec3 m = 1. - smoothstep(vec3(.13 - w * .5), vec3(.13 + w * .5), abs(vec3(f.x + .31, f.x, f.x - .31)));
    vec3 px = b * dot(m, vec3(.75, 1., 1.25)) * y * mix(1., 1.75, smoothstep(.02, .1, w)) + b * .03;
    gl_FragColor = vec4(mix(a, px, uPixels * (1. - smoothstep(.12, .34, w))), 1.);
  }`,
)

extend({ SignalMaterial, PixelMaterial, ScreenMaterial })

export function Signal(props) {
  return <signalMaterial transparent depthWrite={false} blending={ADDITIVE} side={DOUBLE} {...props} />
}

const SURFACES = {
  glass: <meshPhysicalMaterial color="#17304c" roughness={0.2} metalness={0.55} clearcoat={0.6} clearcoatRoughness={0.12} />,
  graphite: <meshStandardMaterial color="#4b5868" roughness={0.42} metalness={0.85} />,
  silver: <meshStandardMaterial color="#aeb7c4" roughness={0.3} metalness={1} />,
  steel: <meshStandardMaterial color="#68717e" roughness={0.32} metalness={1} />,
  slab: <meshStandardMaterial color="#18222f" roughness={0.32} metalness={0.6} />,
  sheet: <meshPhysicalMaterial color="#0a1424" roughness={0.35} metalness={0.4} clearcoat={0.4} />,
  rim: <meshBasicMaterial color={[0.16, 0.5, 0.8]} />,
  gold: <meshBasicMaterial color={[1.5, 0.78, 0.2]} />,
}

export function Surface({ name }) {
  return SURFACES[name]
}

// LCG07 · materials. Hardware surfaces in the site's look (graphite, black
// glass, brushed silver) and the light materials: sky blue for the world, gold
// only for the client requirement moving to completion.
import { shaderMaterial, useTexture } from '@react-three/drei'
import { extend } from '@react-three/fiber'
import { story } from '../story/clock'

const ADDITIVE = 2 // three's AdditiveBlending
const DOUBLE = 2 // three's DoubleSide

// Every light line, window and gold path. Mesh data from build_world.py: uv =
// along and across, uv1.x = length, colour = brightness, delay, flow seed. For
// lit offices: uv1.x = window bar or not, colour = brightness, warm to cool, seed.
const SignalMaterial = shaderMaterial(
  { uTime: 0, uReveal: 9, uHead: 2, uGain: 1, uGold: 0, uWave: 0, uFlow: 1, uFlat: 0, uFog: 0.0062, uRooms: null, uRoom: 0, uPlot: [story.plot[0], story.plot[1]] },
  `attribute vec2 uv1; attribute vec4 color;
  varying vec2 vUv; varying vec3 vData, vWorld; varying float vLen;
  void main() {
    vUv = uv; vData = color.rgb; vLen = uv1.x;
    vec4 w = modelMatrix * vec4(position, 1.); vWorld = w.xyz;
    gl_Position = projectionMatrix * viewMatrix * w;
  }`,
  `uniform float uTime, uReveal, uHead, uGain, uGold, uWave, uFlow, uFlat, uFog, uRoom; uniform vec2 uPlot; uniform sampler2D uRooms;
  varying vec2 vUv; varying vec3 vData, vWorld; varying float vLen;
  const vec3 COOL = vec3(.20, .62, 1.); const vec3 GOLD = vec3(1., .50, .13);
  void main() {
    vec2 du = dFdx(vUv), dv = dFdy(vUv);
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
    if (uRoom > .5) {
      // One of sixteen offices behind the pane; it shifts with the view like a real room.
      vec3 n = normalize(cross(dFdx(vWorld), dFdy(vWorld)));
      vec3 v = normalize(vWorld - cameraPosition);
      vec3 side = normalize(cross(vec3(0., 1., 0.), n));
      vec2 shift = clamp(vec2(dot(v, side), -v.y) / max(.25, abs(dot(v, n))), -1.2, 1.2) * .08;
      vec2 at = clamp(.5 + (vUv - .5) * .8 + shift, .01, .99);
      float room = floor(fract(vData.z * 7.31) * 16.);
      c = textureGrad(uRooms, (vec2(mod(room, 4.), floor(room / 4.)) + at) / 4., du * .2, dv * .2).rgb * 2.;
      c *= mix(vec3(1.12, .86, .60), vec3(.90, 1., 1.12), vData.y);
      float soft = abs(du.x) + abs(dv.x);
      c *= 1. - vLen * (1. - smoothstep(.02, .02 + soft, abs(vUv.x - .5))) / (1. + soft * 25.);
    }
    c = mix(c, mix(GOLD, c * vec3(1.35, .95, .55), uRoom), max(uGold, wave * mix(.9, .45, uFlat)));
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

// Seamless textures drawn by build_detail.py (v002) and build_buildings.py (v003).
const TEX = `${import.meta.env.BASE_URL}cinematic/LCG07/_group/`
const BUILDINGS = ['rooms', ...['curtain', 'stone', 'ribbon', 'brick'].flatMap((kind) => [`${kind}_color`, `${kind}_orm`, `${kind}_normal`])]
export const TEXTURES = Object.fromEntries([
  ...['metal_rough', 'metal_normal', 'stone_rough', 'stone_normal', 'ground', 'ground_pool', 'ground_rough', 'sky'].map((name) => [name, `${TEX}v002/tex/${name}.webp`]),
  ...BUILDINGS.map((name) => [name, `${TEX}v003/tex/${name}.webp`]),
])
export const NO_SHADOW = new Set(['rim', 'gold', 'lamp', 'tail', undefined])

const COLOUR = new Set(['ground', 'sky'])
function setUp(textures) {
  // drei hands over a plain list, in the order of TEXTURES
  for (const [i, texture] of Object.values(textures).entries()) {
    const name = Object.keys(TEXTURES)[i]
    texture.wrapS = 1000 // three's RepeatWrapping
    texture.wrapT = 1000
    texture.anisotropy = 8
    texture.colorSpace = COLOUR.has(name) || name.endsWith('_color') ? 'srgb' : ''
    texture.flipY = !BUILDINGS.includes(name) // glTF coordinates start at the top of the picture
    texture.needsUpdate = true
  }
}
export const useSurfaceTextures = () => useTexture(TEXTURES, setUp)

export function Surface({ name }) {
  const t = useSurfaceTextures()
  const metal = { roughnessMap: t.metal_rough, normalMap: t.metal_normal }
  const stone = { roughnessMap: t.stone_rough, normalMap: t.stone_normal }
  if (name.startsWith('facade_')) {
    const [colour, orm, normal] = ['color', 'orm', 'normal'].map((map) => t[`${name.slice(7)}_${map}`])
    return <meshStandardMaterial vertexColors map={colour} roughnessMap={orm} metalnessMap={orm} roughness={1} metalness={1} normalMap={normal} normalScale={[1, -1]} />
  }
  switch (name) {
    case 'trim': return <meshStandardMaterial vertexColors color="#868078" roughness={0.95} {...stone} normalScale={0.6} />
    case 'dark': return <meshStandardMaterial color="#39424d" roughness={0.55} metalness={0.85} {...metal} normalScale={0.3} />
    case 'roof': return <meshStandardMaterial color="#343a42" roughness={1} {...stone} />
    case 'shop': return <meshStandardMaterial color="#16202b" roughness={0.1} metalness={0.8} />
    case 'glass': return <meshPhysicalMaterial color="#1b3047" roughness={0.12} metalness={0.7} clearcoat={0.7} clearcoatRoughness={0.05} normalMap={t.metal_normal} normalScale={0.12} />
    case 'graphite': return <meshStandardMaterial color="#48525f" roughness={0.62} metalness={0.8} {...metal} normalScale={0.5} />
    case 'silver': return <meshStandardMaterial color="#b4bcc8" roughness={0.5} metalness={0.85} {...metal} normalScale={0.6} />
    case 'steel': return <meshStandardMaterial color="#7b8592" roughness={0.5} metalness={0.95} {...metal} normalScale={0.5} />
    case 'slab': return <meshStandardMaterial color="#1b232d" roughness={0.75} metalness={0.15} {...stone} />
    case 'stone': return <meshStandardMaterial color="#5c646e" roughness={0.95} metalness={0} {...stone} />
    case 'frame': return <meshStandardMaterial color="#39434f" roughness={0.45} metalness={0.8} />
    case 'suit': return <meshStandardMaterial color="#5f6b7a" roughness={0.46} metalness={0.85} {...metal} normalScale={0.35} />
    case 'sheet': return <meshPhysicalMaterial color="#0a1424" roughness={0.35} metalness={0.4} clearcoat={0.4} />
    case 'paint': return <meshPhysicalMaterial roughness={0.35} metalness={0.5} clearcoat={1} clearcoatRoughness={0.06} />
    case 'bark': return <meshStandardMaterial color="#2a221c" roughness={0.95} />
    case 'leaf': return <meshStandardMaterial color="#2f4a38" roughness={0.8} side={DOUBLE} />
    case 'lamp': return <meshBasicMaterial color={[2.6, 2.9, 3.2]} />
    case 'tail': return <meshBasicMaterial color={[1.6, 0.06, 0.04]} />
    case 'gold': return <meshBasicMaterial color={[1.5, 0.78, 0.2]} />
    default: return <meshBasicMaterial color={[0.1, 0.34, 0.56]} />
  }
}

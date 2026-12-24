// LCG09 · the desk keyboard. All keys are one mesh per colour; the shader moves
// and lights each key from two numbers in keyPlaces (story/keys.js fills them).
// In the key meshes uv.x is the key's number and uv.y the height in the cap.
import { useFrame } from '@react-three/fiber'
import { clock, play, story } from '../story/clock'
import { form, openForm } from '../story/form'
import { deckLift, DIVE, KEY, placeKeys } from '../story/keys'
import { useModel } from './models'

const COUNT = story.keys.length
const keyPlaces = { value: new Float32Array(COUNT * 2) }
const towerHeights = { value: new Float32Array(COUNT) }
const deck = { value: 0 } // the keys and their plate, lifted over the world inside

// The camera flies low between the keys and once through the case: whatever is
// about to touch the lens is left out.
const NEAR_KEYS = 'if (cameraPosition.y < .8 + uDeck && distance(vAtW, cameraPosition) < .62) discard;'
const NEAR_STEMS = 'if (cameraPosition.y < .8 + uDeck && distance(vAtW, cameraPosition) < 1.6) discard;'
const NEAR_CASE = 'if (cameraPosition.y < .75 + uDeck && distance(vAtW.xz, cameraPosition.xz) < .55 + uDeck * 1.7 && vAtW.y > -.2) discard;'
// Lifted, the plate opens like an iris around us, so the keys are seen from below.
const NEAR_PLATE = 'if (cameraPosition.y < .75 + uDeck && distance(vAtW.xz, cameraPosition.xz) < .55 + uDeck * 12. && vAtW.y > -.2) discard;'
const NO_TOWER = 'if (vKey.x < .5) discard;'

const change = (name, move, fragment, discard) => ({
  customProgramCacheKey: () => `lcg09-${name}`,
  onBeforeCompile: (shader) => {
    shader.uniforms.uKey = keyPlaces
    shader.uniforms.uTower = towerHeights
    shader.uniforms.uDeck = deck
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', `#include <common>
uniform vec2 uKey[${COUNT}]; uniform float uTower[${COUNT}]; uniform float uDeck; varying vec3 vAtW; varying vec2 vKey;`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
vKey = vec2(0.);
${move}`)
      .replace('#include <project_vertex>', `#include <project_vertex>
vAtW = (modelMatrix * vec4(transformed, 1.)).xyz;`)
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>
uniform float uDeck; varying vec3 vAtW; varying vec2 vKey; const vec3 AMBER = vec3(1., .52, .17);`)
      .replace('void main() {', `void main() {
${discard}`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
${fragment}`)
  },
})

const ON_KEY = 'int kI = int(floor(uv.x)); transformed.y += uKey[kI].x + uDeck; vKey = vec2(uKey[kI].y, uv.y);'
const ON_TOWER = 'int kI = int(floor(uv.x)); transformed.y += uTower[kI]; vKey = vec2(uTower[kI] > .01 ? 1. : 0., uv.x);'
// Light comes out from under the cap and climbs its sides; the print itself glows.
const cap = change('cap', ON_KEY, 'totalEmissiveRadiance += AMBER * vKey.x * (.85 * exp(-max(vKey.y, 0.) * 5.) + .025);', NEAR_KEYS)
const print = change('print', ON_KEY, 'totalEmissiveRadiance += AMBER * vKey.x * 2.;', NEAR_KEYS)
const symbol = change('symbol', ON_KEY, 'totalEmissiveRadiance += AMBER * vKey.x * 2.6;', NEAR_KEYS)
const stem = change('stem', ON_KEY, '', NEAR_STEMS)
const tower = change('tower', ON_TOWER, '', NO_TOWER)
const rooms = change('rooms', ON_TOWER, 'totalEmissiveRadiance += mix(AMBER, vec3(.5, .68, 1.), step(.7, fract(floor(vKey.y) * .37))) * 1.5;', NO_TOWER)
const board = change('board', '', '', NEAR_CASE)
const plate = change('plate', 'transformed.y += uDeck;', '', NEAR_PLATE)

// [mesh, material values, shader change]. Colours are those of the approved desk keyboard.
const MESHES = [
  ['b_keyboard_case_metal', { color: '#3a3a3c', roughness: 0.4, metalness: 0.9 }, board],
  ['b_keyboard_knob', { color: '#3c3d3f', roughness: 0.35, metalness: 0.9 }, plate],
  ['b_keyboard_plate', { color: '#404247', roughness: 0.4, metalness: 0.8 }, plate],
  ['b_switch_housing_black', { color: '#080809', roughness: 0.5 }, plate],
  ['b_stabilizer_wire', { color: '#b3b3b8', roughness: 0.25, metalness: 1 }, plate],
  ['b_black_hardware', { color: '#050506', roughness: 0.4, metalness: 0.6 }, plate],
  ['b_pcb_black', { color: '#07090c', roughness: 0.6 }],
  ['b_chip_black', { color: '#050506', roughness: 0.4 }],
  ['b_rubber_pad', { color: '#030303', roughness: 0.9 }],
  ['k_cap_white', { color: '#a0a0a1', roughness: 0.5 }, cap],
  ['k_cap_navy', { color: '#12151d', roughness: 0.5 }, cap],
  ['k_cap_teal', { color: '#0d7c7d', roughness: 0.48 }, cap],
  ['k_legend_dark', { color: '#16181b', roughness: 0.6 }, print],
  ['k_legend_light', { color: '#ced0d3', roughness: 0.5 }, print],
  ['k_symbol', { color: '#ced0d3', roughness: 0.5 }, symbol],
  ['k_stem', { color: '#bf1f19', roughness: 0.4 }, stem],
  ['c_tower', { color: '#1c212b', roughness: 0.3, metalness: 0.3 }, tower],
  ['c_window', { color: '#000000' }, rooms],
]

// The special keys can be clicked: the key presses and takes us inside to its scene
// [play from, to]. Enter opens the form.
const DOORS = { LCMD: [32.2, 36.8], ENTER: [], ...Object.fromEntries(Object.values(DIVE).map(({ id, at }) => [id, [at - 0.25, at + 1.9]])) }
const point = (on) => () => { document.body.style.cursor = on ? 'pointer' : '' }

export default function Keyboard() {
  const { nodes } = useModel('keyboard')
  useFrame(() => {
    placeKeys(clock.T, form, performance.now() / 1000, keyPlaces.value, towerHeights.value)
    deck.value = deckLift(clock.T)
  }, -2)
  return (
    <>
      {MESHES.map(([name, material, shader]) => (
        <mesh key={name} geometry={nodes[name].geometry} frustumCulled={false}>
          <meshStandardMaterial {...material} {...shader} />
        </mesh>
      ))}
      {Object.entries(DOORS).map(([id, way]) => (
        <mesh
          key={id}
          position={[KEY[id].x, 0.5, KEY[id].z]}
          onClick={(e) => {
            e.stopPropagation()
            if (deck.value > 0.05) return // inside, the keys are out of reach
            if (id === 'ENTER') openForm()
            else play(...way)
          }}
          onPointerOver={point(true)}
          onPointerOut={point(false)}
        >
          <boxGeometry args={[KEY[id].w, 0.5, 0.95]} />
          <meshBasicMaterial colorWrite={false} depthWrite={false} />
        </mesh>
      ))}
      <mesh position={[0, -1.46, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[90, 60]} />
        <meshStandardMaterial color="#0b0f16" roughness={0.62} />
      </mesh>
    </>
  )
}

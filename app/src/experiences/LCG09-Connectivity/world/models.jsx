// LCG09 · the models built with Sculta and Blender (make_parts.py, build_world.py)
// and their surfaces. Nodes in parts.glb are named object__surface.
import { useGLTF } from '@react-three/drei'

const BASE = `${import.meta.env.BASE_URL}cinematic/LCG09/_group/v001/`
const DRACO = `${import.meta.env.BASE_URL}draco/`
const FILES = { keyboard: `${BASE}keyboard.glb`, parts: `${import.meta.env.BASE_URL}cinematic/LCG09/_group/v002/parts.glb` }

// eslint-disable-next-line react/only-export-components
export const useModel = (name) => useGLTF(FILES[name], DRACO, false)
for (const file of Object.values(FILES)) useGLTF.preload(file, DRACO, false)

const AMBER = '#ffa044'
const SURFACES = {
  figure: { color: '#c08a5a', roughness: 0.42, emissive: '#7a3a10', emissiveIntensity: 0.35 },
  paper: { color: '#c9d0da', roughness: 0.6, emissive: '#c9d0da', emissiveIntensity: 0.07 },
  ink: { color: '#3a475c', roughness: 0.6 },
  stone: { color: '#a9b1be', roughness: 0.48, emissive: '#5e7190', emissiveIntensity: 0.1 },
  light: { color: '#000000', emissive: AMBER, emissiveIntensity: 1.7 },
  line: { color: '#000000', emissive: AMBER, emissiveIntensity: 2.2 },
  leaf: { color: '#4f8573', roughness: 0.78 },
  metal: { color: '#8b95a6', roughness: 0.3, metalness: 0.75 },
  signal: { color: '#c86f22', roughness: 0.38, emissive: '#e0701a', emissiveIntensity: 0.4 },
  screen: { color: '#0c1420', roughness: 0.25, emissive: '#5c9dff', emissiveIntensity: 0.8 },
  dark: { color: '#12161e', roughness: 0.35 },
  glass: { color: '#9fc4e6', roughness: 0.08, transparent: true, opacity: 0.14, depthWrite: false, side: 2 },
}
// The pictures inside F5 to F8 are made of light. Helpers are cooler than
// the one who leads.
const LOOKS = {
  light: {
    figure: { emissiveIntensity: 0.6 },
    paper: { emissiveIntensity: 0.4 },
    stone: { emissive: '#8fb4ee', emissiveIntensity: 0.32 },
  },
  cool: { figure: { color: '#7d8ea8', emissive: '#22406e', emissiveIntensity: 0.12 } },
}

// One object of parts.glb. `only` keeps a single surface of it.
export function Part({ name, only, look, children, ...props }) {
  const { nodes } = useModel('parts')
  const ids = Object.keys(nodes).filter((id) => id.startsWith(`${name}__`) && (!only || id === `${name}__${only}`))
  return (
    <group {...props}>
      {ids.map((id) => {
        const surface = id.split('__')[1]
        return (
          <mesh key={id} geometry={nodes[id].geometry}>
            <meshStandardMaterial {...SURFACES[surface]} {...LOOKS[look]?.[surface]} />
          </mesh>
        )
      })}
      {children}
    </group>
  )
}

// One glowing capital letter. Fade it through its material's opacity.
export function Letter({ char, ref }) {
  const { nodes } = useModel('parts')
  return (
    <mesh ref={ref} geometry={nodes[`letter_${char}`].geometry} visible={false} renderOrder={7}>
      <meshBasicMaterial color={[1.25, 0.72, 0.32]} transparent />
    </mesh>
  )
}

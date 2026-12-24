// LCG07 · the models built with Sculta and Blender (build_world.py, build_desk.py).
import { useGLTF } from '@react-three/drei'
import { Surface } from './materials'

const BASE = `${import.meta.env.BASE_URL}cinematic/LCG07/_group/v001/`
const DRACO = `${import.meta.env.BASE_URL}draco/`

// eslint-disable-next-line react/only-export-components
export const useModel = (name) => useGLTF(`${BASE}${name}.glb`, DRACO, false)

// Start loading as soon as the world's code is here.
for (const name of ['world', 'monitor', 'desk', 'boards']) useGLTF.preload(`${BASE}${name}.glb`, DRACO, false)

// One part of world.glb with a shared surface, or its own material as children.
export function Part({ name, surface, children, ...props }) {
  const { nodes } = useModel('world')
  return (
    <mesh geometry={nodes[name].geometry} {...props}>
      {children ?? <Surface name={surface} />}
    </mesh>
  )
}

// Many copies of one part. Fill the places through the ref (setMatrixAt).
export function Copies({ name, count, surface, ...props }) {
  const { nodes } = useModel('world')
  return (
    <instancedMesh args={[nodes[name].geometry, undefined, count]} frustumCulled={false} {...props}>
      <Surface name={surface} />
    </instancedMesh>
  )
}

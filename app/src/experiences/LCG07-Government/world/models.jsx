// LCG07 · the models built with Sculta and Blender (build_buildings.py, build_desk.py).
import { useGLTF, useTexture } from '@react-three/drei'
import { NO_SHADOW, Surface, TEXTURES } from './materials'

const BASE = `${import.meta.env.BASE_URL}cinematic/LCG07/_group/`
const FILES = { world: 'v003/world.glb', monitor: 'v001/monitor.glb', desk: 'v001/desk.glb', boards: 'v001/boards.glb', logo: 'v002/logo.glb' }
const DRACO = `${import.meta.env.BASE_URL}draco/`

// eslint-disable-next-line react/only-export-components
export const useModel = (name) => useGLTF(BASE + FILES[name], DRACO, false)

// Start loading as soon as the world's code is here.
for (const file of Object.values(FILES)) useGLTF.preload(BASE + file, DRACO, false)
useTexture.preload(Object.values(TEXTURES))

// One part of world.glb with a shared surface, or its own material as children.
export function Part({ name, surface, children, ...props }) {
  const { nodes } = useModel('world')
  return (
    <mesh geometry={nodes[name].geometry} castShadow={!NO_SHADOW.has(surface)} receiveShadow={!NO_SHADOW.has(surface)} {...props}>
      {children ?? <Surface name={surface} />}
    </mesh>
  )
}

// Many copies of one part. Fill the places through the ref (setMatrixAt).
export function Copies({ name, count, surface, ...props }) {
  const { nodes } = useModel('world')
  return (
    <instancedMesh args={[nodes[name].geometry, undefined, count]} frustumCulled={false} castShadow={!NO_SHADOW.has(surface)} receiveShadow={!NO_SHADOW.has(surface)} {...props}>
      <Surface name={surface} />
    </instancedMesh>
  )
}

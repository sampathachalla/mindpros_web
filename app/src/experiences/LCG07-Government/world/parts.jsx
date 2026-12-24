// LCG07 · The left monitor's parts (MON-02 to MON-06), built with Sculta and
// given their materials here by name. Files: public/cinematic/LCG07/parts.
import { useMemo } from 'react'
import { useGLTF } from '@react-three/drei'
import { MeshPhysicalMaterial, MeshStandardMaterial } from 'three'
import { COLORS } from '../group.config'

const FILES = {
  glass: 'MON-02_glass_stack',
  processor: 'MON-03_contract_processor',
  module: 'MON-04_credential_module',
  node: 'MON-05_delivery_node',
  board: 'MON-06_board',
}
const urlOf = (file) => `${import.meta.env.BASE_URL}cinematic/LCG07/parts/v001/${FILES[file]}.glb`

const standard = (color, metalness, roughness) => new MeshStandardMaterial({ color, metalness, roughness })
const MATERIALS = {
  GLASS: new MeshPhysicalMaterial({ color: '#9db8dc', transparent: true, opacity: 0.07, roughness: 0.08, clearcoat: 1, depthWrite: false }),
  BEZEL: standard('#10151d', 0.7, 0.4),
  SILVER: standard(COLORS.silver, 0.9, 0.3),
  STEEL: standard('#8f99a6', 0.9, 0.35),
  BRUSHED: standard('#98a4b3', 0.85, 0.42),
  GOLD: standard(COLORS.gold, 0.9, 0.3),
  SOLDER: standard('#a9b0b8', 0.8, 0.45),
  PCB: standard('#071427', 0.2, 0.55),
  SUBSTRATE: standard('#0d2440', 0.2, 0.5),
  SOCKET: standard('#0b0f16', 0.1, 0.6),
  CHIP: standard('#11161e', 0.1, 0.5),
  FERRITE: standard('#262b33', 0.2, 0.7),
  CERAMIC: standard('#8a7a63', 0, 0.6),
  WINDOW: standard('#050c18', 0.3, 0.25),
  SYMBOL: standard(COLORS.white, 0.2, 0.45),
}

// `show` picks parts by name; without it every part of the file is shown.
// The files are in metres with Y up; here 100 mm is 1 and the parts face +z.
export function Part({ file, show, ...props }) {
  const { scene } = useGLTF(urlOf(file), false, false)
  const meshes = useMemo(() => {
    scene.updateMatrixWorld(true)
    const found = []
    scene.traverse((o) => { if (o.isMesh && (!show || show(o.name))) found.push(o) })
    return found
  }, [scene, show])
  return (
    <group {...props}>
      <group rotation-x={Math.PI / 2} scale={10}>
        {meshes.map((o) => (
          <mesh key={o.uuid} geometry={o.geometry} material={MATERIALS[o.material.name] ?? o.material} matrix={o.matrixWorld} matrixAutoUpdate={false} />
        ))}
      </group>
    </group>
  )
}

const pane = (name) => name.startsWith('glass_')
const bezel = (name) => name === 'monitor_bezel'
export const Pane = () => <Part file="glass" show={pane} />
export const MonitorBezel = () => <Part file="glass" show={bezel} />

// Modules and nodes share one body; each shows only its own symbol.
const own = (body, symbol) => (name) => name.startsWith(body) || name.startsWith(symbol)
export const MODULES = ['sym_document', 'sym_building', 'sym_card', 'sym_people'].map((symbol) => own('mod_', symbol))
export const NODES = ['target_', 'team_', 'activation_', 'chart_'].map((symbol) => own('node_', symbol))

// LCG07 · the MindPROS sign on the empty plot: the letters of the approved wall
// sign (build_logo.py). It brightens when the gold light arrives and sinks into
// the ground in the Delivery scene, where the project is built.
import { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { clock, CUT, ss, story } from '../story/clock'
import { useModel } from './models'

const [plotX, plotZ] = story.plot
const PARTS = [
  { name: 'logo_white', color: '#98a3b0', light: [0.13, 0.15, 0.18] },
  { name: 'logo_blue', color: '#0b5f9e', light: [0.003, 0.1, 0.3] },
  { name: 'logo_silver', color: '#8d97a4', light: [0.1, 0.12, 0.15] },
  { name: 'logo_glow', color: '#000000', light: [0.06, 0.3, 0.6] },
]

export default function Logo() {
  const { nodes } = useModel('logo')
  const group = useRef(null)
  const lamp = useRef(null)
  const materials = useRef([])
  useFrame(() => {
    const { t } = clock
    const gone = t < CUT.table ? 0 : ss(30.9, 31.7, t)
    const on = (0.7 + 0.5 * ss(9.6, 11, t)) * (1 - gone)
    group.current.visible = gone < 1
    group.current.position.y = 0.05 - gone * 0.6
    materials.current.forEach((m) => { if (m) m.emissiveIntensity = on })
    lamp.current.intensity = 16 * on
  })
  return (
    <>
      <group ref={group} position={[plotX, 0.05, plotZ]}>
        {PARTS.map(({ name, color, light }, i) => (
          <mesh key={name} geometry={nodes[name].geometry} castShadow receiveShadow>
            <meshStandardMaterial ref={(m) => { materials.current[i] = m }} color={color} emissive={light} roughness={0.35} metalness={0.1} />
          </mesh>
        ))}
      </group>
      <pointLight ref={lamp} color="#8fcbff" distance={16} decay={2} position={[plotX, 4, plotZ]} />
    </>
  )
}

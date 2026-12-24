// P05-C01 · the 3D part: the ribbon cable and the circuit boards of the monitor.
import { Clone, Sparkles } from '@react-three/drei'
import { During } from '../../world/Light'
import { Part, useModel } from '../../world/models'

const SCALE = 90 // the boards of DSP-002, laid flat and grown to street size
const FLAT = [Math.PI / 2, 0, 0]

export default function Scene() {
  const { scene } = useModel('boards')
  return (
    <During from={13} to={25}>
      <Part name="ribbon" surface="graphite" />
      <group position={[20.5, 0, -89]}><Clone object={scene} rotation={FLAT} scale={SCALE} /></group>
      <group position={[-20.5, 0, -89]} rotation-y={Math.PI}><Clone object={scene} rotation={FLAT} scale={SCALE} /></group>
      <mesh position={[0, -0.02, -125]} rotation-x={-Math.PI / 2}>
        <planeGeometry args={[260, 130]} />
        <meshStandardMaterial color="#04070c" roughness={0.3} metalness={0.75} />
      </mesh>
      <Sparkles count={120} scale={[50, 16, 60]} position={[0, 8, -90]} size={22} speed={0.25} opacity={0.35} color="#9fd8ff" />
    </During>
  )
}

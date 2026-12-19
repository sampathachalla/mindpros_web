import { useRef } from 'react'
import { Environment, Lightformer } from '@react-three/drei'
import { useFrame } from '@react-three/fiber'
import sampleKeyframes from '../../utils/cinematic/sampleKeyframes'
import { lcg01Config } from './LCG01Config'

// Directions follow the Blender key, fill and rim, converted from Z-up.
// The environment provides broad specular reflections at both asset scales.
const key = [-4, 5, 4]
const fill = [4.5, 3, 3]
const rim = [1, 4, -5]
const blueRim = [0.9, 0.7, -2.4]

function setStudioLevel(scene, light, reflection, level) {
  scene.environmentIntensity = reflection * level
  light.intensity = 1.65 * level
}

export default function LCG01Lighting({ layout, playheadRef }) {
  const { environmentResolution, environmentIntensity, ambientIntensity, studioLevels } = lcg01Config.rendering
  const keyRef = useRef(null)

  useFrame(({ scene }) => {
    if (!keyRef.current) return
    const level = sampleKeyframes(studioLevels, playheadRef.current.frame)
    setStudioLevel(scene, keyRef.current, environmentIntensity, level)
  })

  return (
    <>
      <ambientLight intensity={ambientIntensity} />
      <directionalLight ref={keyRef} position={key} intensity={1.65} />
      <directionalLight position={fill} intensity={0.24} />
      <directionalLight position={rim} intensity={0.46} color="#e7f1ff" />
      <Environment resolution={environmentResolution[layout]} environmentIntensity={environmentIntensity}>
        <Lightformer position={key} scale={[4.5, 3.5]} intensity={3.2} />
        <Lightformer position={fill} scale={[5, 4]} intensity={1.25} />
        <Lightformer position={rim} scale={[4.2, 2.2]} intensity={2.6} />
        <Lightformer position={blueRim} scale={[1, 0.65]} intensity={1.25} color="#548fff" />
      </Environment>
    </>
  )
}

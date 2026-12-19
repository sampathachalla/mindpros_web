import { useLayoutEffect } from 'react'
import { useGLTF } from '@react-three/drei'
import { useLoader } from '@react-three/fiber'
import { AgXToneMapping, FileLoader } from 'three'
import CinematicCanvas from '../../components/cinematic/CinematicCanvas'
import { lcg01Config } from './LCG01Config'
import LCG01Lighting from './LCG01Lighting'
import LCG01Model from './LCG01Model'

const { assets, rendering } = lcg01Config
const gl = { toneMapping: AgXToneMapping, logarithmicDepthBuffer: true, antialias: true }

// This module only loads in animated mode. Both consumers reuse these cache entries.
useGLTF.preload(assets.model, false, false)
useLoader.preload(FileLoader, assets.signals)

export default function LCG01Canvas({ layout, onContextLost, onContextRestored, onUnmount, ...modelProps }) {
  useLayoutEffect(() => onUnmount, [onUnmount])

  return (
    <CinematicCanvas
      onContextLost={onContextLost}
      onContextRestored={onContextRestored}
      gl={gl}
      dpr={rendering.quality === 'economy' ? 1 : rendering.dpr[layout]}
    >
      <color attach="background" args={[rendering.background]} />
      <LCG01Lighting layout={layout} playheadRef={modelProps.playheadRef} />
      <LCG01Model {...modelProps} layout={layout} />
    </CinematicCanvas>
  )
}

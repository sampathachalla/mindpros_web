import { useLayoutEffect, useMemo } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import { lcg01Config } from './LCG01Config'

function installCamera(camera, get, set) {
  const previous = get().camera
  const manual = camera.manual
  camera.manual = true
  camera.updateProjectionMatrix()
  set({ camera })
  return () => {
    camera.manual = manual
    set({ camera: previous })
  }
}

export default function LCG01Camera({ camera, layout }) {
  const set = useThree((state) => state.set)
  const get = useThree((state) => state.get)
  const { width, height } = useThree((state) => state.size)
  const { authoredAspect, verticalCenter } = lcg01Config.camera
  const viewport = useMemo(() => {
    const aspect = camera.aspect || authoredAspect
    const frameWidth = Math.floor(Math.min(width, height * aspect))
    const frameHeight = Math.floor(frameWidth / aspect)
    const centeredTop = height * verticalCenter[layout] - frameHeight / 2
    // Reserve the lower part of short portrait screens for the longer captions.
    const portraitTopLimit = Math.max(0, (height - 580) * 0.9)
    const fromTop = Math.round(layout === 'compact' ? Math.min(centeredTop, portraitTopLimit) : centeredTop)
    const bottom = height - frameHeight - Math.min(height - frameHeight, Math.max(0, fromTop))
    return {
      x: Math.floor((width - frameWidth) / 2), y: bottom,
      width: frameWidth, height: frameHeight,
    }
  }, [authoredAspect, camera, height, layout, verticalCenter, width])

  useLayoutEffect(() => installCamera(camera, get, set), [camera, get, set])

  // The mixer evaluates first at priority 0. Fit the authored projection inside
  // the canvas without changing the camera's lens or clipping planes.
  useFrame(({ gl, scene }) => {
    if (viewport.width < 1 || viewport.height < 1) return
    camera.updateWorldMatrix(true, false)
    gl.setViewport(viewport.x, viewport.y, viewport.width, viewport.height)
    try {
      gl.render(scene, camera)
    } finally {
      gl.setViewport(0, 0, width, height)
    }
  }, 1)

  return null
}

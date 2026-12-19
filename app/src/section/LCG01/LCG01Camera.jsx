import { useLayoutEffect, useMemo } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import { MathUtils, Vector3 } from 'three'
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

export default function LCG01Camera({ camera, layout, board, heldViewRef, playheadRef }) {
  const set = useThree((state) => state.set)
  const get = useThree((state) => state.get)
  const { width, height } = useThree((state) => state.size)
  const { authoredAspect, verticalCenter, holdBoard, levelBoard } = lcg01Config.camera
  const view = useMemo(() => camera.clone(false), [camera])
  const edge = useMemo(() => [new Vector3(), new Vector3()], [])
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
    const { frame } = playheadRef.current
    const leveling = MathUtils.smoothstep(frame, ...levelBoard.enter)
      * (1 - MathUtils.smoothstep(frame, ...levelBoard.exit))
    const held = heldViewRef.current
    const holding = held && frame > holdBoard.frame && frame < holdBoard.zoom[1]
    let renderCamera = camera
    if (board && (leveling > 0 || holding)) {
      camera.matrixWorld.decompose(view.position, view.quaternion, view.scale)
      if (holding) {
        const slide = MathUtils.smoothstep(frame, ...holdBoard.slide)
        const zoom = MathUtils.smoothstep(frame, ...holdBoard.zoom)
        view.position.lerpVectors(held.right.position, held.left.position, slide).lerp(held.processor.position, zoom)
        view.quaternion.slerpQuaternions(held.right.quaternion, held.left.quaternion, slide).slerp(held.processor.quaternion, zoom)
      }
      view.updateMatrixWorld()
      board.updateWorldMatrix(true, false)
      // Project the front edge of the authored PCB in screen space to remove its diagonal roll.
      const [left, right] = edge
      left.set(-15, 0, 12).applyMatrix4(board.matrixWorld).project(view)
      right.set(15, 0, 12).applyMatrix4(board.matrixWorld).project(view)
      const roll = Math.atan2(right.y - left.y, (right.x - left.x) * camera.aspect)
      view.rotateZ(roll * leveling)
      renderCamera = view
    }
    gl.setViewport(viewport.x, viewport.y, viewport.width, viewport.height)
    try {
      gl.render(scene, renderCamera)
    } finally {
      gl.setViewport(0, 0, width, height)
    }
  }, 1)

  return null
}

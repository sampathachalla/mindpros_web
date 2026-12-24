// P05-C01 · Government Introduction (LCG07). From the desk's left monitor
// through its glass to the building beside the text. Reduced motion, very low
// windows and devices without WebGL get the still wallpaper with the text.
import { lazy, Suspense, useEffect, useRef, useState } from 'react'
import { setActiveScene } from '../../../../core/navigation/SceneManager'
import { useScene } from '../../../../core/rendering/SceneContext'
import { useDeviceProfile, useSceneScroll } from '../../../../hooks/cinematic/useCinematic'
import GovernmentWallpaper from '../../GovernmentWallpaper'
import { isLive } from '../../group.config'
import Overlay from './Overlay'
import { frameAt, PIN_MIN_HEIGHT, scrollConfig } from './scroll.config'
import styles from './styles.module.css'

// three.js is only downloaded where the live scene is used.
const GovernmentWorld = lazy(() => import('../../world/GovernmentWorld'))

function canPlay() {
  try {
    return window.innerHeight >= PIN_MIN_HEIGHT && !!document.createElement('canvas').getContext('webgl2')
  } catch {
    return false
  }
}

export default function Scene() {
  const { config, manifest, setStageEl } = useScene()
  const { reducedMotion, mobile } = useDeviceProfile()
  const [playable, setPlayable] = useState(canPlay)
  const [active, setActive] = useState(false)
  const ref = useRef(null)
  const live = isLive(manifest)
  const animated = live && playable && !reducedMotion
  useSceneScroll(config.sceneId, ref, scrollConfig, animated)

  useEffect(() => {
    const el = ref.current
    if (!live || !el) return undefined
    setStageEl(el)
    const io = new IntersectionObserver(([entry]) => {
      setActive(entry.isIntersecting)
      if (entry.intersectionRatio >= 0.5) setActiveScene(config.sceneId)
    }, { threshold: [0, 0.5] })
    io.observe(el)
    return () => io.disconnect()
  }, [live, config.sceneId, setStageEl])

  if (!live) return null
  return (
    <div ref={ref} data-scene-stage={config.sceneId} className={animated ? styles.stage : styles.still}>
      {animated ? (
        <Suspense fallback={null}>
          <GovernmentWorld
            className={styles.world}
            sceneId={config.sceneId}
            frameAt={frameAt}
            stacked={mobile}
            active={active}
            onFail={() => setPlayable(false)}
          />
        </Suspense>
      ) : <GovernmentWallpaper className={styles.picture} lettering={false} />}
      <Overlay animated={animated} />
    </div>
  )
}

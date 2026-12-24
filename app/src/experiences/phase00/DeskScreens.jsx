// PHASE00 · Live content on the two desk monitors. The pictures show the
// monitors as dark glass; Blender exports where each screen lies in every
// picture (manifest.screens), and the content is fitted onto it here.
// To show something else on a monitor, replace its `content` below: any React
// content that fills a box of the given size works.
import { useEffect, useRef, useState } from 'react'
import { subscribeFrame } from '../../core/animation/AnimationManager'
import { useScene } from '../../core/rendering/SceneContext'
import { recordError, sceneStats } from '../../devtools/runtimeStats'
import { assetUrl } from '../../services/manifestService'
import GovernmentWallpaper from '../LCG07-Government/GovernmentWallpaper'
import { useGovernmentLive } from '../LCG07-Government/group.config'
import MainDashboard from './MainDashboard'
import { cornersToMatrix3d, placeCorners } from './screenGeometry'

const picture = (file) => <img src={`${import.meta.env.BASE_URL}cinematic/phase00/screens/${file}`} alt="" className="h-full w-full" />

// Back to front: the main monitor stands in front of the left one.
// The main screen is dark until the visitor clicks the main monitor.
const SCREENS = [
  { id: 'left', width: 576, height: 1024, content: (mainOn, governmentLive) => (governmentLive ? <GovernmentWallpaper /> : picture('left.webp')) },
  { id: 'main', width: 1024, height: 576, content: (mainOn) => <MainDashboard on={mainOn} /> },
]

const SLEEP_BY = 0.35 // share of a zoom to another object after which the monitors are dark
const MAIN_ON_AT = 0.6 // share of the zoom into the main monitor at which its dashboard powers on

// The left screen fades as the main monitor starts to cover it.
function leftVisibility(corners) {
  if (!corners.left || !corners.main) return 1
  const overlap = Math.max(corners.left[2], corners.left[4]) - Math.min(corners.main[0], corners.main[6])
  return Math.min(1, Math.max(0, 1 - overlap / 0.02))
}

// getZoom() returns null, or { item, frame, progress } while a zoom picture is showing.
export default function DeskScreens({ getZoom }) {
  const { config, manifest, layout } = useScene()
  const [places, setPlaces] = useState(null)
  // Once on, the dashboard stays on for the rest of the visit.
  const [mainOn, setMainOn] = useState(false)
  const governmentLive = useGovernmentLive()
  const refs = useRef({})
  const src = manifest?.screens?.src
  const rect = layout?.rect

  useEffect(() => {
    if (!src) return undefined
    const controller = new AbortController()
    fetch(assetUrl(manifest.publicDir, src, manifest.asset_version), { signal: controller.signal })
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then(setPlaces)
      .catch((error) => {
        if (!controller.signal.aborted) recordError(config.sceneId, `screens: ${error.message}`)
      })
    return () => controller.abort()
  }, [src, manifest, config.sceneId])

  useEffect(() => {
    if (!places || !rect) return undefined
    let shown = ''
    return subscribeFrame(() => {
      const zoom = getZoom()
      if (zoom?.item === 'monitor-main' && zoom.progress >= MAIN_ON_AT) setMainOn(true)
      const frame = zoom ? zoom.frame : sceneStats(config.sceneId).frame ?? 0
      const key = `${zoom?.item ?? ''}:${frame}`
      if (key === shown) return
      shown = key
      const corners = (zoom ? places.zoom?.[zoom.item] : places.scroll)?.[frame] ?? {}
      const awake = !zoom || zoom.item.startsWith('monitor') ? 1 : Math.max(0, 1 - zoom.progress / SLEEP_BY)
      for (const { id, width, height } of SCREENS) {
        const el = refs.current[id]
        if (!el) continue
        const opacity = corners[id] ? awake * (id === 'left' ? leftVisibility(corners) : 1) : 0
        el.style.visibility = opacity > 0 ? 'visible' : 'hidden'
        if (!opacity) continue
        el.style.opacity = opacity
        el.style.transform = cornersToMatrix3d(width, height, placeCorners(corners[id], rect))
      }
    })
  }, [places, rect, getZoom, config.sceneId])

  if (!places) return null
  return SCREENS.map(({ id, width, height, content }) => (
    <div key={id} ref={(el) => { refs.current[id] = el }} className="mp-desk-screen" style={{ width, height }} aria-hidden="true">
      {content(mainOn, governmentLive)}
    </div>
  ))
}

// PHASE00 · Live content on the two desk monitors and the PC's own screen. The
// pictures show the monitors as dark glass and the PC's screen lit; Blender exports where each screen lies in every
// picture (manifest.screens), and the content is fitted onto it here.
// To show something else on a monitor, replace its `content` below: any React
// content that fills a box of the given size works.
import { useEffect, useRef, useState } from 'react'
import { subscribeFrame } from '../../core/animation/AnimationManager'
import { useScene } from '../../core/rendering/SceneContext'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import { recordError, sceneStats } from '../../devtools/runtimeStats'
import { assetUrl } from '../../services/manifestService'
import Scene00000 from '../LCG05-Products/Scene00000'
import Scene0000 from '../LCG07-Government/Scene0000'
import { INSIDE_MONITOR } from '../LCG07-Government/story/film'
import PcScreen from './PcScreen'
import ProductsArrival from './ProductsArrival'
import { cornersToMatrix3d, placeCorners } from './screenGeometry'

const picture = (file) => <img src={`${import.meta.env.BASE_URL}cinematic/phase00/screens/${file}`} alt="" className="h-full w-full" />

// Back to front: the main monitor stands in front of the left one.
// The main screen plays the products' carousel (LCG05 Scene00000) whenever it is in the picture.
// The left one plays its endless government scene (LCG07 Scene0000); behind it lies dark glass,
// the first picture of its film: the board inside builds itself once the camera is there.
const SCREENS = [
  { id: 'left', width: 576, height: 1024, content: ({ leftOn, credentialsRef }) => <>{picture(INSIDE_MONITOR ? 'left-monitor-dark.webp' : 'left-government.webp')}<div ref={credentialsRef} className="absolute inset-0"><Scene0000 on={leftOn} /></div></> },
  { id: 'main', width: 1024, height: 576, content: ({ mainOn }) => <Scene00000 on={mainOn} /> },
  // During the move in to the main monitor the products opening takes the carousel's place.
  { id: 'products', on: 'main', width: 1024, height: 576, solid: true, content: ({ products, ...arrival }) => products && <ProductsArrival {...arrival} monitor={{ width: 1024, height: 576 }} /> },
  { id: 'pc', width: 682, height: 2560, solid: true, content: ({ pcSeen }) => <PcScreen playing={pcSeen} /> },
]
const noZoom = () => null

const SLEEP_BY = 0.35 // share of a zoom to another object after which the monitors are dark

// `melt`: the pictures between which a move melts into its film, which shows the monitors
// itself (manifest, fly_to_section_pack.py). Beside the left monitor the products stay on, and it
// keeps its own signs: its film goes on with both (LCG07 MainScreen.jsx, LeftScreen.jsx). Beside the router both stay on: the
// film of LCG06 shows them too.
function awakeAt(zoom) {
  if (!zoom || zoom.item === 'monitor-main' || zoom.item === 'router' || zoom.item === 'monitor-left') return 1
  if (!zoom.melt) return Math.max(0, 1 - zoom.progress / SLEEP_BY)
  const [from, to] = zoom.melt
  const x = Math.min(1, Math.max(0, (zoom.frame - from) / (to - from)))
  return 1 - x * x * (3 - 2 * x)
}

const PRODUCTS_FADE = [0.12, 0.5] // shares of that move between which the carousel fades away

// The credentials play on while the camera comes closer and slowly give way to the
// picture behind them, with which the films of the left monitor and of the router begin.
const CREDENTIALS_FADE = [0.3, 0.92]
function credentialsAt(zoom) {
  if (zoom?.item !== 'monitor-left' && zoom?.item !== 'router') return 1
  const [from, to] = CREDENTIALS_FADE
  const x = Math.min(1, Math.max(0, (zoom.progress - from) / (to - from)))
  return 1 - x * x * (3 - 2 * x)
}

// The left screen fades as the main monitor starts to cover it.
function leftVisibility(corners) {
  if (!corners.left || !corners.main) return 1
  const overlap = Math.max(corners.left[2], corners.left[4]) - Math.min(corners.main[0], corners.main[6])
  return Math.min(1, Math.max(0, 1 - overlap / 0.02))
}

// Whether any of the screen lies inside the picture.
const inPicture = (c) => Math.max(c[2], c[4]) > 0 && Math.min(c[0], c[6]) < 1 && Math.max(c[5], c[7]) > 0 && Math.min(c[1], c[3]) < 1

// The corners part of the way from one picture to the next.
function between(a, b, part) {
  if (!part || !a || !b) return a
  return Object.fromEntries(Object.entries(a).map(([id, c]) => [id, b[id] ? c.map((v, i) => v + (b[id][i] - v) * part) : c]))
}

// getZoom() returns null, or { item, frame, progress } while a zoom picture is showing.
// The scenes inside the PC show only its own screen: `ids` picks the screens, and
// `fadeIn` is the picture by which it has replaced the one in the pictures.
// `awake` starts the PC's screen before it is on the page.
export default function DeskScreens({ getZoom = noZoom, ids, fadeIn = 0, awake: early = false }) {
  const { config, manifest, layout, stageEl } = useScene()
  const { mobile } = useDeviceProfile()
  const [places, setPlaces] = useState(null)
  const [mainOn, setMainOn] = useState(false)
  const [leftOn, setLeftOn] = useState(false)
  const [pcSeen, setPcSeen] = useState(false)
  const [products, setProducts] = useState(false)
  const [near, setNear] = useState(false)
  const refs = useRef({})
  const credentialsRef = useRef(null)
  const src = (mobile && manifest?.screens?.mobile) || manifest?.screens?.src
  const rect = layout?.rect
  // The corners of a scene are counted from its first picture.
  const first = ((mobile && manifest?.mobile) || manifest?.desktop)?.start ?? 0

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
    if (!stageEl) return undefined
    const io = new IntersectionObserver((entries) => setNear(entries.at(-1).isIntersecting))
    io.observe(stageEl)
    return () => io.disconnect()
  }, [stageEl])

  useEffect(() => {
    if (!places || !rect) return undefined
    let shown = ''
    return subscribeFrame(() => {
      const zoom = getZoom()
      setProducts(zoom?.item === 'monitor-main')
      const stats = sceneStats(config.sceneId)
      const frame = zoom ? zoom.frame : Math.max(0, (stats.frame ?? 0) - first)
      const at = (zoom ? zoom.place : stats.place) || rect // where the picture is drawn
      const key = `${zoom?.item ?? ''}:${frame}:${at.x}:${at.y}:${at.width}:${zoom?.part ?? 0}`
      if (key === shown) return
      shown = key
      // The zoom into the PC plays the scroll pictures.
      const set = (zoom && zoom.item !== 'pc' ? places.zoom?.[zoom.item] : places.scroll)
      const corners = between(set?.[frame], set?.[frame + 1], zoom?.part) ?? {}
      for (const { id, on = id, width, height } of SCREENS) {
        const el = refs.current[id]
        if (!el) continue
        let opacity = corners[on] ? awakeAt(zoom) * (id === 'left' ? leftVisibility(corners) : 1) : 0
        if (id === 'pc') {
          opacity = corners.pc && inPicture(corners.pc) ? Math.min(1, fadeIn ? frame / fadeIn : 1) : 0
          setPcSeen(opacity > 0)
        }
        if (id === 'products') {
          const [from, to] = PRODUCTS_FADE
          opacity = corners.main && zoom?.item === 'monitor-main' ? Math.min(1, Math.max(0, (zoom.progress - from) / (to - from))) : 0
        }
        if (id === 'main') setMainOn(opacity > 0 && inPicture(corners.main))
        if (id === 'left') {
          const credentials = credentialsAt(zoom)
          credentialsRef.current.style.opacity = credentials
          setLeftOn(opacity > 0 && inPicture(corners.left) && credentials > 0)
        }
        el.style.visibility = opacity > 0 ? 'visible' : 'hidden'
        if (!opacity) continue
        el.style.opacity = opacity
        el.style.transform = cornersToMatrix3d(width, height, placeCorners(corners[on], at))
      }
    })
  }, [places, rect, first, getZoom, fadeIn, config.sceneId])

  if (!places || !stageEl) return null
  return SCREENS.filter(({ id }) => !ids || ids.includes(id)).map(({ id, width, height, solid, content }) => (
    <div key={id} ref={(el) => { refs.current[id] = el }} className={`mp-desk-screen ${solid ? 'is-solid' : ''}`} style={{ width, height }} aria-hidden="true">
      {content({ mainOn: mainOn && near, leftOn: leftOn && near, credentialsRef, pcSeen: pcSeen && (near || early), products, getZoom, box: { width: stageEl.clientWidth, height: stageEl.clientHeight } })}
    </div>
  ))
}

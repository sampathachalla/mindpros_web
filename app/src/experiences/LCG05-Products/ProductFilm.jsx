// LCG05 · the five products as a rendered film (P04-C02), 198 pictures each:
// the camera comes to the product's display in the showroom and moves into it,
// the scroll plays the product's story, and the camera comes out to its device.
// Pictures from Blender: production LCG05 P04-C02, 07_Blender/Scripts/film05.py.
import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import ScrollFilm from '../../core/rendering/ScrollFilm'
import { fitRect } from '../../core/responsive/ViewportManager'
import { onProgress } from '../../core/scrolling/ScrollManager'
import { PRODUCTS } from './products'
import { getProductState } from './productState'

const SIZE = { width: 1280, height: 720 }
const PER_PRODUCT = 198
const TOTAL = PRODUCTS.length * PER_PRODUCT
const BASE = `${import.meta.env.BASE_URL}cinematic/LCG05/P04-C02/film_v001/`
const urlFor = (i) => `${BASE}f_${String(i).padStart(5, '0')}.webp`
// The copy stands on the left, so that side is cut first where the picture does not fit.
const placeOf = (box) => fitRect(box.width, box.height, SIZE.width, SIZE.height, { fit: 'cover', focal: { x: 0.9, y: 0.5 } })

export default function ProductFilm({ sceneId, index }) {
  const root = useRef(null)
  const [near, setNear] = useState(false) // close enough to load pictures; far away they are released
  const goal = useRef(index * PER_PRODUCT)
  const shown = useRef(-1)

  useEffect(() => {
    const load = new IntersectionObserver(([entry]) => setNear(entry.isIntersecting), { rootMargin: '150% 0px' })
    load.observe(root.current)
    return () => load.disconnect()
  }, [])

  // The scroll moves the film, except while Explore details (P04-C04) is open.
  useEffect(() => onProgress(sceneId, (p) => {
    if (getProductState().details === null) goal.current = p * TOTAL
  }), [sceneId])

  // After a jump to another product without a scroll, follow the index.
  useEffect(() => {
    if (Math.min(PRODUCTS.length - 1, Math.floor(goal.current / PER_PRODUCT)) !== index) goal.current = index * PER_PRODUCT
  }, [index])

  // The film follows the scroll with a little weight; a jump cuts.
  const frameAt = useMemo(() => (ms) => {
    const gap = Math.abs(goal.current - shown.current)
    if (shown.current < 0 || gap < 0.02 || gap > 120) shown.current = goal.current
    else shown.current += (goal.current - shown.current) * (1 - Math.exp(-Math.min(100, ms) * 0.009))
    return shown.current
  }, [])

  const [ready, setReady] = useState(false)
  const onReady = useCallback(() => setReady(true), [])

  return (
    <div ref={root} aria-hidden="true" style={{ position: 'absolute', inset: 0, opacity: near && ready ? 1 : 0, transition: 'opacity 0.5s ease' }}>
      {near && <ScrollFilm label="LCG05 film" size={SIZE} total={TOTAL} urlFor={urlFor} frameAt={frameAt} placeOf={placeOf} background="#071329" onReady={onReady} />}
    </div>
  )
}

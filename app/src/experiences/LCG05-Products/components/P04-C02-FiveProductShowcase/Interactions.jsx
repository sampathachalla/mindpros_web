// P04-C02 · Five Product Showcase (LCG05). Direct selection: five labelled
// miniature buttons, left and right arrow keys, and horizontal swipes (vertical
// touch scrolling stays native).
import { useEffect } from 'react'
import { useScene } from '../../../../core/rendering/SceneContext'
import { PRODUCTS } from '../../products'
import { getProductState, useProductState } from '../../productState'
import { selectProduct } from '../../selectProduct'
import styles from './styles.module.css'

const THUMBS = `${import.meta.env.BASE_URL}cinematic/LCG05/P04-C02/thumbs_v001/`
const SWIPE = 50 // px of horizontal travel that counts as a swipe

export default function Interactions() {
  const { config, stageEl } = useScene()
  const { index, details } = useProductState()

  useEffect(() => {
    if (!stageEl) return undefined
    const step = (d) => {
      const s = getProductState()
      if (s.details === null) selectProduct(config.sceneId, s.index + d)
    }
    const onKey = (e) => {
      if (e.target.closest?.('input, textarea, [role="dialog"]')) return
      if (e.key === 'ArrowRight') step(1)
      else if (e.key === 'ArrowLeft') step(-1)
      else return
      e.preventDefault()
    }
    let start = null
    const onDown = (e) => {
      if (e.pointerType !== 'mouse') start = { x: e.clientX, y: e.clientY }
    }
    const onUp = (e) => {
      if (!start) return
      const dx = e.clientX - start.x
      const dy = e.clientY - start.y
      start = null
      if (Math.abs(dx) > SWIPE && Math.abs(dx) > Math.abs(dy) * 1.5) step(dx < 0 ? 1 : -1)
    }
    const onCancel = () => {
      start = null
    }
    stageEl.addEventListener('keydown', onKey)
    stageEl.addEventListener('pointerdown', onDown)
    stageEl.addEventListener('pointerup', onUp)
    stageEl.addEventListener('pointercancel', onCancel)
    return () => {
      stageEl.removeEventListener('keydown', onKey)
      stageEl.removeEventListener('pointerdown', onDown)
      stageEl.removeEventListener('pointerup', onUp)
      stageEl.removeEventListener('pointercancel', onCancel)
    }
  }, [stageEl, config.sceneId])

  return (
    <nav className={styles.miniatures} aria-label="Choose a product">
      {PRODUCTS.map((p, i) => (
        <button
          key={p.id}
          type="button"
          className={styles.miniature}
          aria-current={i === index ? 'true' : undefined}
          aria-label={`${String(i + 1).padStart(2, '0')} ${p.name}`}
          disabled={details !== null}
          style={{ '--mini': p.art.color.main }}
          onClick={() => selectProduct(config.sceneId, i)}
        >
          <img src={`${THUMBS}${p.id}.webp`} width="96" height="72" alt="" loading="lazy" />
          <span>{p.name}</span>
        </button>
      ))}
    </nav>
  )
}

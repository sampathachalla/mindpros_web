// LCG05 · direct product selection (miniatures, arrow keys, swipes). Sets the
// active product and moves the page to that product's part of the pinned
// scroll, so scroll position and product stay in step.
import { getGSAP } from '../../core/animation/GSAPController'
import { scrollToY } from '../../core/scrolling/LenisProvider'
import { PRODUCTS } from './products'
import { setProductState } from './productState'

export function selectProduct(sceneId, next) {
  const n = PRODUCTS.length
  const i = Math.max(0, Math.min(n - 1, next))
  setProductState({ index: i })
  const trigger = getGSAP().ScrollTrigger.getById(`scene:${sceneId}`)
  if (trigger) scrollToY(trigger.start + (trigger.end - trigger.start) * ((i + 0.5) / n), { immediate: true })
}

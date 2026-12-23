// Creates the one ScrollTrigger a scene needs and forwards its progress to
// ScrollManager. A scene with distance 0 (static or pending) gets no trigger
// and no pinned blank space.
import { getGSAP } from '../animation/GSAPController'
import { setActive, setProgress } from './ScrollManager'

export function createSceneTrigger({
  sceneId,
  trigger,
  distance = 0,
  pin = false,
  scrub = true,
  start = 'top top',
  onEnter,
  onLeave,
  onEnterBack,
  onLeaveBack,
}) {
  if (!trigger || !(distance > 0)) return null
  const { ScrollTrigger } = getGSAP()
  const instance = ScrollTrigger.create({
    id: `scene:${sceneId}`,
    trigger,
    start,
    end: `+=${distance}`,
    pin,
    scrub,
    invalidateOnRefresh: true,
    onUpdate: (self) => setProgress(sceneId, self.progress, self.direction),
    onToggle: (self) => setActive(sceneId, self.isActive),
    onEnter,
    onLeave,
    onEnterBack,
    onLeaveBack,
  })
  // Manifests load in any order; measure pinned scenes in page order.
  ScrollTrigger.sort()
  ScrollTrigger.refresh()
  return instance
}

// Distance in px from a config value: a number is px, "150vh" is viewport-relative.
export function resolveDistance(value) {
  if (typeof value === 'number') return value
  if (typeof value === 'string' && value.endsWith('vh')) {
    return (parseFloat(value) / 100) * (typeof window === 'undefined' ? 0 : window.innerHeight)
  }
  return 0
}

export function sceneTriggerCount() {
  const { ScrollTrigger } = getGSAP()
  return ScrollTrigger.getAll().filter((t) => String(t.vars.id ?? '').startsWith('scene:')).length
}

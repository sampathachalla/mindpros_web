// Owns one scoped gsap.context per scene. Creating a scene timeline twice
// (React StrictMode, hot reload) reverts the previous one first, so tweens and
// ScrollTriggers never pile up.
import { getGSAP } from './GSAPController'

const contexts = new Map()

export function createSceneTimeline(sceneId, scope, factory) {
  const { gsap } = getGSAP()
  disposeSceneTimeline(sceneId)
  let result
  const ctx = gsap.context(() => {
    result = factory?.({ gsap, scope })
  }, scope)
  contexts.set(sceneId, ctx)
  return result
}

export function disposeSceneTimeline(sceneId) {
  const ctx = contexts.get(sceneId)
  if (ctx) {
    ctx.revert()
    contexts.delete(sceneId)
  }
}

export function activeTimelineIds() {
  return [...contexts.keys()]
}

// Runs an interactive pathway (S01-S07): save origin, preload destination,
// play the transition, enter the shared destination, and return later.
// A pathway is navigable only when both its transition media and its
// destination scene are published; until then navigate() refuses.
import { getPathway, isPublishable, loadSceneManifest, setActiveScene } from './SceneManager'
import { peekOrigin, popOrigin, pushOrigin } from './NavigationHistory'
import { scrollToY } from '../scrolling/LenisProvider'

export async function pathwayAvailability(pathwayId) {
  const pathway = getPathway(pathwayId)
  if (!pathway) return { available: false, reason: `unknown pathway ${pathwayId}` }
  try {
    const [transition, destination] = await Promise.all([
      loadSceneManifest(pathway.id),
      loadSceneManifest(pathway.destinationComponent),
    ])
    if (!isPublishable(transition)) return { available: false, reason: 'transition not rendered', pathway }
    if (!isPublishable(destination)) return { available: false, reason: 'destination not rendered', pathway }
    return { available: true, pathway, transition, destination }
  } catch (error) {
    return { available: false, reason: error.message, pathway }
  }
}

// host.playTransition(manifest) -> Promise resolving when the transition ends.
// host.enterDestination(componentId, pathway) -> shows the destination content.
export async function navigate(pathwayId, { sceneId, componentId, groupId }, host) {
  const status = await pathwayAvailability(pathwayId)
  if (!status.available) return status
  pushOrigin({ sceneId, componentId, groupId, pathwayId })
  await host.playTransition?.(status.transition, status.pathway)
  setActiveScene(status.pathway.destinationComponent)
  await host.enterDestination?.(status.pathway.destinationComponent, status.pathway)
  return status
}

// Return to the originating experience. host.returnTo(origin) restores the
// view; the scroll position is restored here.
export async function returnToOrigin(host) {
  const origin = popOrigin()
  if (!origin) return null
  await host?.returnTo?.(origin)
  setActiveScene(origin.componentId ?? origin.sceneId)
  scrollToY(origin.scrollY, { immediate: true })
  return origin
}

export function currentOrigin() {
  return peekOrigin()
}

// React bindings for the cinematic core. Frequently changing values (scroll
// progress, frame index) stay in refs and stores; these hooks only re-render on
// coarse changes such as a manifest loading or the viewport resizing.
import { useEffect, useRef, useState, useSyncExternalStore } from 'react'
import { getDeviceProfile, onProfileChange } from '../../core/responsive/DeviceProfile'
import { observeSize } from '../../core/responsive/ViewportManager'
import { loadSceneManifest } from '../../core/navigation/SceneManager'
import { createSceneTrigger, resolveDistance } from '../../core/scrolling/ScrollTriggerManager'

let profileSnapshot = null
function subscribeProfile(cb) {
  return onProfileChange(() => {
    profileSnapshot = null
    cb()
  })
}
function readProfile() {
  if (!profileSnapshot) profileSnapshot = getDeviceProfile()
  return profileSnapshot
}

export function useDeviceProfile() {
  return useSyncExternalStore(subscribeProfile, readProfile, readProfile)
}

export function useElementSize(ref) {
  const [size, setSize] = useState({ width: 0, height: 0 })
  useEffect(() => observeSize(ref.current, (width, height) => {
    setSize((prev) => (prev.width === width && prev.height === height ? prev : { width, height }))
  }), [ref])
  return size
}

// { manifest, error, loading } for a scene id. `reloadKey` forces a fresh fetch.
export function useSceneManifest(sceneId, reloadKey = 0) {
  const key = `${sceneId}#${reloadKey}`
  const [state, setState] = useState({ key: null, manifest: null, error: null })
  useEffect(() => {
    if (!sceneId) return undefined
    const controller = new AbortController()
    loadSceneManifest(sceneId, { reload: reloadKey > 0, signal: controller.signal })
      .then((manifest) => setState({ key, manifest, error: null }))
      .catch((error) => {
        if (error.name !== 'AbortError') setState({ key, manifest: null, error })
      })
    return () => controller.abort()
  }, [sceneId, reloadKey, key])
  // While a reload of the same scene is in flight, keep showing its previous
  // manifest; never show another scene's manifest.
  const sameScene = state.key?.startsWith(`${sceneId}#`)
  return { manifest: sameScene ? state.manifest : null, error: sameScene ? state.error : null, loading: state.key !== key }
}

// Binds a scene's scroll.config to one ScrollTrigger. Returns the spacer height
// (0 for static or pending scenes, so no blank scroll distance is created).
export function useSceneScroll(sceneId, ref, scrollConfig, enabled = true) {
  const triggerRef = useRef(null)
  const distance = enabled ? resolveDistance(scrollConfig?.distance ?? 0) : 0
  useEffect(() => {
    if (!enabled || !(distance > 0)) return undefined
    triggerRef.current = createSceneTrigger({ sceneId, trigger: ref.current, distance, pin: scrollConfig?.pin ?? true, scrub: scrollConfig?.scrub ?? true })
    return () => {
      triggerRef.current?.kill()
      triggerRef.current = null
    }
  }, [sceneId, ref, distance, enabled, scrollConfig?.pin, scrollConfig?.scrub])
  return distance
}

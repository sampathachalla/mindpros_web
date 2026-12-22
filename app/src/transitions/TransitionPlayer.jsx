// Shared player for every transition (sequential TR_* and interactive S01-S07).
// Plays the transition's rendered media once, full screen, then calls
// onComplete. Without rendered media it completes immediately in production
// and shows a labelled pending frame in development.
import { useEffect } from 'react'
import CinematicRenderer from '../core/rendering/CinematicRenderer'
import { isPublishable } from '../core/navigation/SceneManager'

export default function TransitionPlayer({ transitionId, manifest, onComplete, label }) {
  const ready = isPublishable(manifest)
  useEffect(() => {
    if (!ready && !import.meta.env.DEV) onComplete?.()
  }, [ready, onComplete])
  return (
    <div className="fixed inset-0 z-40 bg-black" role="presentation">
      <CinematicRenderer
        sceneId={transitionId}
        manifest={ready ? manifest : null}
        label={label}
        mode="play"
        onEnded={onComplete}
      />
    </div>
  )
}

// The one playback entry point for every scene: picks the desktop or mobile
// variant from the manifest and the renderer from the variant type
// (static | frames | video). A scene that also publishes a 3D model (GLB)
// shows it in real time over its still. Reduced motion falls back to the poster still.
// Scenes without rendered assets show nothing to visitors; in development they
// show a labelled pending frame instead.
import { lazy, Suspense, useState } from 'react'
import StaticRenderer from './StaticRenderer'
import FrameSequencePlayer from './FrameSequencePlayer'
import VideoPlayer from './VideoPlayer'
import { pickVariant } from '../responsive/DeviceProfile'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'

// three.js is only downloaded for scenes that publish a model.
const ModelRenderer = lazy(() => import('./ModelRenderer'))

// Real-time model over its still: the still shows until the model is ready,
// and stays if the model fails or the device asked to save data.
function ModelScene({ sceneId, model, still, common }) {
  const [ready, setReady] = useState(false)
  return (
    <>
      <div className={ready ? 'invisible' : undefined}>
        <StaticRenderer {...common} variant={still} />
      </div>
      <Suspense fallback={null}>
        <ModelRenderer sceneId={sceneId} model={model} onReady={() => setReady(true)} />
      </Suspense>
    </>
  )
}

export function PendingScene({ sceneId, label, reason }) {
  if (!import.meta.env.DEV) return null
  return (
    <div className="absolute inset-0 flex items-center justify-center bg-[#05070b]">
      <p className="font-mono text-xs uppercase tracking-[0.2em] text-slate-500">
        {sceneId}{label ? ` · ${label}` : ''} · {reason ?? 'pending: no rendered assets'}
      </p>
    </div>
  )
}

export default function CinematicRenderer({ sceneId, manifest, label, alt, fit = 'smart', focal, maxCrop, arrive, mode = 'scroll', progressSceneId, onLayout, onEnded }) {
  const profile = useDeviceProfile()
  const variant = pickVariant(manifest, profile)
  if (!manifest || !variant) return <PendingScene sceneId={sceneId} label={label} />

  const common = { sceneId, fit, focal, maxCrop, onLayout }
  const posterStill = variant.still ?? variant.poster ?? manifest.poster
  if (manifest.model && variant.type === 'static' && !profile.saveData) {
    return <ModelScene sceneId={sceneId} model={manifest.model} still={variant} common={{ ...common, alt }} />
  }
  if (profile.reducedMotion && variant.type !== 'static' && posterStill) {
    return <StaticRenderer {...common} alt={alt} variant={{ width: variant.width, height: variant.height, src: posterStill }} />
  }
  switch (variant.type) {
    case 'static':
      return <StaticRenderer {...common} alt={alt} variant={variant} />
    case 'frames':
      return <FrameSequencePlayer {...common} arrive={arrive} variant={variant} progressSceneId={progressSceneId} />
    case 'video':
      return <VideoPlayer {...common} variant={variant} mode={mode} progressSceneId={progressSceneId} onEnded={onEnded} />
    default:
      return <PendingScene sceneId={sceneId} label={label} reason={`unsupported renderer ${variant.type}`} />
  }
}

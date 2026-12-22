// Development-only control panel. Opens with ?devtools=1 or Shift+D. Every
// number is read from the live runtime (runtimeStats, caches, ScrollTrigger,
// the shared ticker); nothing is simulated. Polls at 4 Hz only while open.
import { useEffect, useState } from 'react'
import { allSceneStats } from './runtimeStats'
import { getDevState, setDevState, useDevFlag } from './devState'
import { allCacheStats } from '../core/loading/FrameCache'
import { frameSubscriberCount, subscribeFrame } from '../core/animation/AnimationManager'
import { sceneTriggerCount } from '../core/scrolling/ScrollTriggerManager'
import { getLenis, scrollToY } from '../core/scrolling/LenisProvider'
import { getActiveScene, reloadManifests } from '../core/navigation/SceneManager'
import { clearHistory, historyDepth } from '../core/navigation/NavigationHistory'
import { setForcedMobile } from '../core/responsive/DeviceProfile'
import { resetScene } from '../core/scrolling/ScrollManager'

const mb = (bytes) => `${(bytes / 1048576).toFixed(1)} MB`
const fmt = (v, digits = 2) => (v == null ? '-' : typeof v === 'number' ? v.toFixed(digits) : String(v))

function useTickerFps(open) {
  const [fps, setFps] = useState(null)
  useEffect(() => {
    if (!open) return undefined
    let frames = 0
    let since = performance.now()
    const off = subscribeFrame(() => {
      frames += 1
    })
    const id = setInterval(() => {
      const now = performance.now()
      setFps((frames * 1000) / (now - since))
      frames = 0
      since = now
    }, 1000)
    return () => {
      off()
      clearInterval(id)
    }
  }, [open])
  return fps
}

export default function DevControlPanel() {
  const [open, setOpen] = useState(() => new URLSearchParams(window.location.search).has('devtools'))
  const [, setTick] = useState(0)
  const showAnchors = useDevFlag('showAnchors')
  const mobilePreview = useDevFlag('mobilePreview')
  const fps = useTickerFps(open)

  useEffect(() => {
    const onKey = (e) => {
      if (e.shiftKey && (e.key === 'D' || e.key === 'd') && !/input|textarea|select/i.test(e.target.tagName)) setOpen((o) => !o)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  useEffect(() => {
    if (!open) return undefined
    const id = setInterval(() => setTick((t) => t + 1), 250)
    return () => clearInterval(id)
  }, [open])

  if (!open) return null
  const { sceneId, groupId } = getActiveScene()
  const scenes = allSceneStats()
  const s = scenes.find((x) => x.sceneId === sceneId) ?? scenes[0]
  const caches = allCacheStats()
  const decoded = caches.reduce((n, c) => n + c.bytes, 0)

  const rows = [
    ['Logical group', groupId ?? s?.groupId],
    ['Component', s?.componentId ?? sceneId],
    ['Frame', s?.frame == null ? '-' : `${s.frame} / ${s.totalFrames}`],
    ['Scroll progress', fmt(s?.progress, 3)],
    ['Renderer', s?.renderer],
    ['Media resolution', s?.mediaWidth ? `${s.mediaWidth} x ${s.mediaHeight}` : '-'],
    ['Drawn size', s?.canvasWidth ? `${s.canvasWidth} x ${s.canvasHeight}` : '-'],
    ['Viewport', `${window.innerWidth} x ${window.innerHeight} @${fmt(window.devicePixelRatio, 2)}x`],
    ['Loaded assets', s?.loadedAssets ?? 0],
    ['Decoded frames (w*h*4)', `${caches.reduce((n, c) => n + c.frames, 0)} · ${mb(decoded)}`],
    ['Draw time (last / avg)', s?.lastDrawMs == null ? '-' : `${fmt(s.lastDrawMs)} / ${fmt(s.avgDrawMs)} ms`],
    ['Ticker fps (measured)', fmt(fps, 0)],
    ['Camera', s?.camera],
    ['Asset version', s?.assetVersion],
    ['ScrollTriggers / ticker subs', `${sceneTriggerCount()} / ${frameSubscriberCount()}`],
    ['Lenis', getLenis() ? 'running' : 'off'],
    ['Return history', historyDepth()],
  ]

  const button = 'rounded border border-slate-600 px-2 py-1 text-left hover:bg-slate-800'
  return (
    <aside className="fixed bottom-3 right-3 z-50 w-80 rounded-lg border border-slate-700 bg-slate-950/90 p-3 font-mono text-[11px] text-slate-200 shadow-xl backdrop-blur" aria-label="Development controls">
      <div className="mb-2 flex items-center justify-between">
        <strong className="text-sky-300">MindPROS dev · {import.meta.env.MODE}</strong>
        <button type="button" onClick={() => setOpen(false)} className="px-1 text-slate-400 hover:text-white" aria-label="Close">x</button>
      </div>
      <dl className="grid grid-cols-[auto_1fr] gap-x-3 gap-y-0.5">
        {rows.map(([k, v]) => (
          <div key={k} className="contents">
            <dt className="text-slate-500">{k}</dt>
            <dd className="truncate text-right">{v ?? '-'}</dd>
          </div>
        ))}
      </dl>
      {s?.errors?.length > 0 && <p className="mt-2 text-red-300">{s.errors.at(-1)}</p>}
      <div className="mt-3 grid grid-cols-2 gap-1">
        <button type="button" className={button} onClick={() => { reloadManifests(); setDevState({ reloadKey: getDevState().reloadKey + 1 }) }}>Reload manifest + assets</button>
        <button type="button" className={button} onClick={() => setDevState({ showAnchors: !showAnchors })}>{showAnchors ? 'Hide' : 'Show'} anchors</button>
        <button type="button" className={button} onClick={() => { setForcedMobile(mobilePreview ? null : true); setDevState({ mobilePreview: !mobilePreview }) }}>{mobilePreview ? 'Desktop' : 'Mobile'} preview</button>
        <button type="button" className={button} onClick={() => { clearHistory(); scenes.forEach((x) => resetScene(x.sceneId)); scrollToY(0, { immediate: true }) }}>Reset experience</button>
      </div>
    </aside>
  )
}

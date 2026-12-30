// Shows how much data the page has downloaded, and scrolls it at one steady
// speed so both versions are measured the same way. Files the browser already
// had count as 0: tick "Disable cache" in the developer tools for a first visit.
import { useEffect, useState } from 'react'
import { useLenis } from '../core/scrolling/LenisProvider'

const SECONDS = 120
const VERSIONS = [
  ['Video', '?media=video'],
  ['Video, H.264', '?codec=h264'],
  ['Pictures', '?meter'],
]

const used = { video: 0, pictures: 0, other: 0, files: 0, codec: '' }

// Starts with the page, before the first scene asks for anything.
new PerformanceObserver((list) => {
  for (const { name, transferSize } of list.getEntries()) {
    const { pathname } = new URL(name)
    const kind = pathname.endsWith('.ivf') ? 'video' : /\.(webp|png)$/.test(pathname) ? 'pictures' : 'other'
    if (kind === 'video') used.codec = pathname.includes('/av1/') ? 'AV1' : 'H.264'
    used[kind] += transferSize
    used.files += 1
  }
}).observe({ type: 'resource', buffered: true })

const mb = (bytes) => `${(bytes / 1e6).toFixed(1)} MB`

export default function DataMeter() {
  const lenis = useLenis()
  const [now, setNow] = useState({ ...used, scrolled: 0 })
  const [playing, setPlaying] = useState(false)

  useEffect(() => {
    let furthest = 0
    const timer = setInterval(() => {
      const length = document.documentElement.scrollHeight - window.innerHeight
      if (length > 0) furthest = Math.max(furthest, Math.min(1, window.scrollY / length))
      setNow({ ...used, scrolled: furthest })
    }, 500)
    return () => clearInterval(timer)
  }, [])

  const play = () => {
    if (playing) {
      lenis.scrollTo(window.scrollY, { immediate: true })
      setPlaying(false)
      return
    }
    lenis.scrollTo(0, { immediate: true })
    setPlaying(true)
    lenis.scrollTo(document.documentElement.scrollHeight, { duration: SECONDS, easing: (t) => t, onComplete: () => setPlaying(false) })
  }

  return (
    <aside className="fixed bottom-3 left-3 z-[1000] rounded-lg border border-slate-600 bg-slate-950/90 p-3 font-mono text-xs leading-5 text-slate-200">
      <p className="text-lg text-white">{mb(now.video + now.pictures + now.other)}</p>
      <p>Video {mb(now.video)} {now.codec}</p>
      <p>Pictures {mb(now.pictures)}</p>
      <p>Other {mb(now.other)}</p>
      <p>{now.files} files, scrolled {Math.floor(now.scrolled * 100)}%</p>
      <button type="button" disabled={!lenis} onClick={play} className="mt-2 cursor-pointer rounded border border-slate-500 px-2 py-1">
        {playing ? 'Stop' : `Scroll for me (${SECONDS} s)`}
      </button>
      <p className="mt-2">
        {VERSIONS.map(([label, search]) => (
          <a
            key={label}
            href={`${import.meta.env.BASE_URL}${search}`}
            className={`mr-3 ${window.location.search === search ? 'text-white' : 'text-sky-300 underline'}`}
          >
            {label}
          </a>
        ))}
      </p>
    </aside>
  )
}

import { useEffect } from 'react'
import { Outlet, useLocation } from 'react-router-dom'
import SiteFooter from '../components/SiteFooter'

export default function SiteLayout() {
  const { hash, pathname } = useLocation()

  useEffect(() => {
    if (!hash) return undefined

    const id = decodeURIComponent(hash.slice(1))
    const go = () => document.getElementById(id)?.scrollIntoView({ behavior: 'instant' })
    const frame = window.requestAnimationFrame(go)
    // Parts above the section still grow while the page loads. Stay at the
    // section until the visitor moves, at most ten seconds.
    const inputs = ['wheel', 'touchstart', 'pointerdown', 'keydown']
    const observer = new ResizeObserver(go)
    const stop = () => {
      window.cancelAnimationFrame(frame)
      window.clearTimeout(timer)
      observer.disconnect()
      inputs.forEach((type) => window.removeEventListener(type, stop))
    }
    const timer = window.setTimeout(stop, 10000)
    observer.observe(document.getElementById('main-content'))
    inputs.forEach((type) => window.addEventListener(type, stop, { passive: true }))

    return stop
  }, [hash, pathname])

  return (
    <div className="flex min-h-screen flex-col bg-slate-950 text-slate-100">
      <main id="main-content" className="w-full flex-1 px-6 py-12 lg:px-12 2xl:px-20">
        <Outlet />
      </main>
      <SiteFooter />
    </div>
  )
}

import { useEffect } from 'react'
import { Outlet, useLocation } from 'react-router-dom'
import SiteFooter from '../components/SiteFooter'
import SiteHeader from '../components/SiteHeader'

export default function SiteLayout() {
  const { hash, pathname } = useLocation()

  useEffect(() => {
    if (!hash) return undefined

    const id = decodeURIComponent(hash.slice(1))
    const frame = window.requestAnimationFrame(() => {
      document.getElementById(id)?.scrollIntoView()
    })

    return () => window.cancelAnimationFrame(frame)
  }, [hash, pathname])

  return (
    <div className="flex min-h-screen flex-col bg-slate-950 text-slate-100">
      <SiteHeader />
      <main id="main-content" className="w-full flex-1 px-6 py-12 lg:px-12 2xl:px-20">
        <Outlet />
      </main>
      <SiteFooter />
    </div>
  )
}

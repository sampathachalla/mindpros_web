import { useEffect, useId, useState } from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import { siteRoutes } from '../routes/siteRoutes'

const navRoutes = siteRoutes.filter(({ showInNav }) => showInNav !== false)

function navLinkClass({ isActive }) {
  return isActive
    ? 'font-medium text-sky-300'
    : 'font-medium text-slate-100 hover:text-sky-300'
}

const focusRing =
  'rounded-sm focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-sky-300'

export default function SiteHeader() {
  const [menuOpen, setMenuOpen] = useState(false)
  const menuId = useId()
  const { pathname, hash } = useLocation()
  const onLanding = pathname === '/' || pathname === '/landing'
  const activeHash = hash || '#section-1'

  useEffect(() => {
    if (!menuOpen) return undefined

    const onKeyDown = (event) => {
      if (event.key === 'Escape') setMenuOpen(false)
    }

    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [menuOpen])

  return (
    <header className="relative border-b border-slate-800 bg-slate-900">
      <a
        href="#main-content"
        className={`absolute left-4 top-4 z-50 -translate-y-16 bg-slate-900 px-3 py-2 text-sm font-medium text-slate-100 focus:translate-y-0 ${focusRing}`}
      >
        Skip to content
      </a>
      <div className="flex flex-wrap items-center gap-x-6 gap-y-4 px-6 py-5 lg:px-12 2xl:px-20">
        <NavLink
          to="/"
          end
          className={`mr-auto text-xl font-semibold tracking-tight text-slate-100 hover:text-sky-300 ${focusRing}`}
        >
          MindPros
        </NavLink>
        <button
          type="button"
          className={`md:hidden ${focusRing} px-2 py-1 text-sm font-medium text-slate-100 hover:text-sky-300`}
          aria-expanded={menuOpen}
          aria-controls={menuId}
          onClick={() => setMenuOpen((open) => !open)}
        >
          {menuOpen ? 'Close menu' : 'Menu'}
        </button>
        <nav
          id={menuId}
          aria-label="Main navigation"
          className={`${menuOpen ? 'flex' : 'hidden'} w-full flex-col gap-3 md:flex md:w-auto md:flex-row md:flex-wrap md:items-center md:gap-x-6 md:gap-y-3`}
        >
          {navRoutes.map(({ path, label, section }) => {
            const to = section ? { pathname: '/', hash: `#${section}` } : path
            const isSectionActive = Boolean(section) && onLanding && activeHash === `#${section}`

            return (
              <NavLink
                key={path}
                to={to}
                end
                className={(state) => `${navLinkClass({
                  isActive: section ? isSectionActive : state.isActive,
                })} ${focusRing}`}
                onClick={() => setMenuOpen(false)}
              >
                {label}
              </NavLink>
            )
          })}
        </nav>
      </div>
    </header>
  )
}

import { lazy, Suspense } from 'react'
import { BrowserRouter, Link, Navigate, Route, Routes } from 'react-router-dom'
import PageHeading from './components/PageHeading'
import SiteLayout from './layouts/SiteLayout'
import { siteRoutes } from './routes/siteRoutes'
import LCG01 from './section/LCG01'

// Development previews (/dev/...), left out of production builds.
const DevRoutes = import.meta.env.DEV ? lazy(() => import('./devtools/DevRoutes')) : null

export default function App() {
  return (
    <BrowserRouter basename={import.meta.env.BASE_URL}>
      <Routes>
        {DevRoutes && (
          <Route path="/dev/*" element={<Suspense fallback={null}><DevRoutes /></Suspense>} />
        )}
        <Route element={<SiteLayout />}>
          <Route index element={siteRoutes.map(({ section }) => (
            section === 'section-1'
              ? <LCG01 key={section} id={section} />
              : <section key={section} id={section} />
          ))} />
          {siteRoutes.filter(({ path }) => path !== '/').map(({ path, section }) => (
            <Route key={path} path={path} element={<Navigate to={{ pathname: '/', hash: `#${section}` }} replace />} />
          ))}
          <Route path="*" element={(
            <>
              <PageHeading>Page not found</PageHeading>
              <Link to="/" className="mt-4 inline-block text-sky-300 underline">Return home</Link>
            </>
          )} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

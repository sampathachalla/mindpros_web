import { lazy, Suspense } from 'react'
import { BrowserRouter, Link, Navigate, Route, Routes } from 'react-router-dom'
import PageHeading from './components/PageHeading'
import SiteLayout from './layouts/SiteLayout'
import { siteRoutes } from './routes/siteRoutes'
import MasterWorkstation from './experiences/phase00/MasterWorkstation'
import Hero from './experiences/LCG01-Identity/components/P01-C01-Hero'
import CompanyIntroduction from './experiences/LCG01-Identity/components/P02-C01-CompanyIntroduction'
import OperatingPhilosophy from './experiences/LCG01-Identity/components/P02-C02-OperatingPhilosophy'
import ConnectedDeliverySystem from './experiences/LCG02-Operations/components/P01-C02-ConnectedDeliverySystem'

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
              ? <div key={section} id={section} className="-mx-6 -mt-12 lg:-mx-12 2xl:-mx-20"><MasterWorkstation /><Hero /><CompanyIntroduction /><OperatingPhilosophy /><ConnectedDeliverySystem /></div>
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

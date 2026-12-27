import { lazy, Suspense } from 'react'
import { BrowserRouter, Link, Navigate, Route, Routes } from 'react-router-dom'
import PageHeading from './components/PageHeading'
import Follow from './core/rendering/Follow'
import LenisProvider from './core/scrolling/LenisProvider'
import SiteLayout from './layouts/SiteLayout'
import { siteRoutes } from './routes/siteRoutes'
import MasterWorkstation from './experiences/phase00/MasterWorkstation'
import PcEntrance from './experiences/phase00/PcEntrance'
import PcExit from './experiences/phase00/PcExit'
import PcOverview from './experiences/phase00/PcOverview'
import Hero from './experiences/LCG01-Identity/components/P01-C01-Hero'
import CompanyIntroduction from './experiences/LCG01-Identity/components/P02-C01-CompanyIntroduction'
import OperatingPhilosophy from './experiences/LCG01-Identity/components/P02-C02-OperatingPhilosophy'
import ConnectedDeliverySystem from './experiences/LCG02-Operations/components/P01-C02-ConnectedDeliverySystem'
import EngagementModel from './experiences/LCG02-Operations/components/P03-C03-EngagementModel'
import EngagementProcess from './experiences/LCG02-Operations/components/P01-C06-EngagementProcess'
import ClientDeliveryCapabilities from './experiences/LCG02-Operations/components/P06-C05-ClientDeliveryCapabilities'
import WorkingRelationship from './experiences/LCG02-Operations/components/P06-C06-WorkingRelationship'
import LCG03Capabilities from './experiences/LCG03-Capabilities'
import LCG05Products from './experiences/LCG05-Products'
import LCG06Clients from './experiences/LCG06-Clients'
import LCG07Government from './experiences/LCG07-Government'
import LCG08People from './experiences/LCG08-People'
import LCG09Connectivity from './experiences/LCG09-Connectivity'

// Inside the PC, in page order. Each starts on the last picture of the one before.
const PC_SCENES = [
  ['PC-OVERVIEW', PcOverview],
  ['P01-C01', Hero],
  ['P02-C01', CompanyIntroduction],
  ['P02-C02', OperatingPhilosophy],
  ['P01-C02', ConnectedDeliverySystem],
  ['P03-C03', EngagementModel],
  ['P01-C06', EngagementProcess],
  ['P06-C05', ClientDeliveryCapabilities],
  ['P06-C06', WorkingRelationship],
  ['PC-EXIT', PcExit],
]

// Capabilities and Insights are places inside the story, not sections of their own.
const IN_STORY = new Set(['section-2', 'section-8'])
// On the page Clients stand before Government, as in the story; the menu keeps its own order.
const FIRST = ['section-1', 'section-5']
const PAGE = [...FIRST, ...siteRoutes.map(({ section }) => section).filter((section) => !FIRST.includes(section) && !IN_STORY.has(section))]

// Development previews (/dev/...), left out of production builds.
const DevRoutes = import.meta.env.DEV ? lazy(() => import('./devtools/DevRoutes')) : null

export default function App() {
  return (
    <BrowserRouter basename={import.meta.env.BASE_URL}>
      <Routes>
        {DevRoutes && (
          <Route path="/dev/*" element={<Suspense fallback={null}><DevRoutes /></Suspense>} />
        )}
        <Route element={<LenisProvider><SiteLayout /></LenisProvider>}>
          <Route index element={PAGE.map((section) => (
            section === 'section-1'
              ? <div key={section} id={section} className="-mx-6 -mt-12 lg:-mx-12 2xl:-mx-20"><MasterWorkstation /><PcEntrance />{PC_SCENES.map(([id, Scene]) => <Follow key={id} sceneId={id}><Scene /></Follow>)}<Follow sceneId="P03-C01"><LCG03Capabilities /></Follow><LCG05Products /></div>
              : section === 'section-5'
                ? <div key={section} id={section} className="-mx-6 lg:-mx-12 2xl:-mx-20"><LCG06Clients /></div>
              : section === 'section-3'
                ? <div key={section} id={section} className="-mx-6 lg:-mx-12 2xl:-mx-20"><LCG07Government /></div>
                : section === 'section-7'
                  ? <div key={section} id={section} className="-mx-6 lg:-mx-12 2xl:-mx-20"><Follow sceneId="LCG08-ENTER"><LCG08People /></Follow></div>
                  : section === 'section-9'
                    ? <div key={section} id={section} className="-mx-6 -mb-12 lg:-mx-12 2xl:-mx-20"><LCG09Connectivity /></div>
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

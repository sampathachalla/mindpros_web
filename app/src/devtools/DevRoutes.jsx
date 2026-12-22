// Development preview routes. Mounted by App.jsx only when import.meta.env.DEV
// is true, so none of this (or the pending scenes it exposes) ships in the
// production build.
//   /dev                       index of every preview
//   /dev/workstation           Phase 00 master workstation
//   /dev/lcg/:lcg              one logical group (01 or LCG01)
//   /dev/lcg/:lcg/:component   one component (P03-C02), nothing else loaded
//   /dev/transition/:id        one transition (S01-S07 or TR_LCG01_to_LCG02)
//   /dev/experience            the complete cinematic website
import { lazy, Suspense, useEffect } from 'react'
import { Link, Outlet, Route, Routes, useParams } from 'react-router-dom'
import LenisProvider from '../core/scrolling/LenisProvider'
import { NavigationHostContext } from '../core/navigation/NavigationHost'
import DevControlPanel from './DevControlPanel'
import { getDevState, setDevState, useDevFlag } from './devState'
import { forgetManifest } from '../services/manifestService'
import MasterWorkstation from '../experiences/phase00/MasterWorkstation'
import Experience from '../experiences/Experience'
import TransitionPlayer from '../transitions/TransitionPlayer'
import { COMPONENTS, LCGS, PATHWAYS, SEQUENTIAL_TRANSITIONS } from '../config/registry.generated'
import { useSceneManifest } from '../hooks/cinematic/useCinematic'
import '../styles/cinematic.css'

const groupModules = import.meta.glob('../experiences/LCG*/index.jsx')
const lazyGroups = Object.fromEntries(LCGS.map((g) => [g.id, lazy(groupModules[`../experiences/${g.folder}/index.jsx`])]))

// Host used by interaction buttons in dev: transitions are not rendered yet,
// so navigation simply reports what it would do.
const devHost = {
  playTransition: async (manifest, pathway) => console.info('[dev] play transition', pathway.id, manifest.asset_version),
  enterDestination: async (componentId) => console.info('[dev] enter', componentId),
  returnTo: async (origin) => console.info('[dev] return to', origin),
}

function DevShell() {
  const mobilePreview = useDevFlag('mobilePreview')
  useEffect(() => {
    document.documentElement.classList.add('mp-cinematic')
    return () => document.documentElement.classList.remove('mp-cinematic')
  }, [])
  // A scene republished by `npm run cinematic:sync` reloads in place.
  useEffect(() => {
    if (!import.meta.hot) return undefined
    const onManifest = ({ publicDir }) => {
      forgetManifest(publicDir)
      setDevState({ reloadKey: getDevState().reloadKey + 1 })
    }
    import.meta.hot.on('cinematic:manifest', onManifest)
    return () => import.meta.hot.off?.('cinematic:manifest', onManifest)
  }, [])
  return (
    <LenisProvider>
      <NavigationHostContext.Provider value={devHost}>
        <div className={mobilePreview ? 'mx-auto w-[390px] max-w-full' : 'w-full'}>
          <Outlet />
        </div>
        <DevControlPanel />
      </NavigationHostContext.Provider>
    </LenisProvider>
  )
}

function normaliseLcg(param) {
  const id = /^\d+$/.test(param) ? `LCG${param.padStart(2, '0')}` : param.toUpperCase()
  return LCGS.find((g) => g.id === id) ?? null
}

function GroupPreview() {
  const { lcg, component } = useParams()
  const group = normaliseLcg(lcg ?? '')
  if (!group) return <DevMessage>Unknown logical group "{lcg}".</DevMessage>
  if (component && !group.components.includes(component)) {
    return <DevMessage>{component} is not a component of {group.id}. Components: {group.components.join(', ')}</DevMessage>
  }
  const Group = lazyGroups[group.id]
  return (
    <Suspense fallback={null}>
      <Group only={component} />
    </Suspense>
  )
}

function TransitionPreview() {
  const { id } = useParams()
  const pathway = PATHWAYS.find((p) => p.id === id) ?? SEQUENTIAL_TRANSITIONS.find((t) => t.id === id)
  const { manifest, error } = useSceneManifest(pathway ? pathway.id : null)
  if (!pathway) return <DevMessage>Unknown transition "{id}".</DevMessage>
  return (
    <>
      <TransitionPlayer transitionId={pathway.id} manifest={manifest} label={pathway.label ?? `${pathway.source} → ${pathway.destination}`} onComplete={() => console.info('[dev] transition complete', pathway.id)} />
      <pre className="fixed left-3 top-3 z-50 max-w-md whitespace-pre-wrap rounded bg-black/80 p-3 font-mono text-[11px] text-slate-300">
        {JSON.stringify({ ...pathway, manifestStatus: manifest?.status ?? error?.message ?? 'loading' }, null, 1)}
      </pre>
    </>
  )
}

function DevMessage({ children }) {
  return <p className="p-8 font-mono text-sm text-slate-400">{children}</p>
}

function DevIndex() {
  const link = 'text-sky-300 underline-offset-2 hover:underline'
  return (
    <div className="min-h-screen bg-slate-950 p-8 font-mono text-sm text-slate-300">
      <h1 className="mb-4 text-lg text-white">MindPROS development previews</h1>
      <ul className="mb-6 space-y-1">
        <li><Link className={link} to="/dev/workstation">/dev/workstation</Link> · Phase 00 master workstation</li>
        <li><Link className={link} to="/dev/experience">/dev/experience</Link> · complete website</li>
      </ul>
      {LCGS.map((g) => (
        <section key={g.id} className="mb-4">
          <h2 className="text-white"><Link className={link} to={`/dev/lcg/${g.id.slice(3)}`}>{g.id} · {g.name}</Link> <span className="text-slate-500">{g.webStatus}</span></h2>
          <ul className="ml-4">
            {COMPONENTS.filter((c) => c.lcgId === g.id).map((c) => (
              <li key={c.id}><Link className={link} to={`/dev/lcg/${g.id.slice(3)}/${c.id}`}>{c.id}</Link> {c.name} <span className="text-slate-500">{c.webStatus}</span></li>
            ))}
          </ul>
        </section>
      ))}
      <h2 className="mt-6 text-white">Transitions</h2>
      <ul className="ml-4">
        {[...PATHWAYS, ...SEQUENTIAL_TRANSITIONS].map((t) => (
          <li key={t.id}><Link className={link} to={`/dev/transition/${t.id}`}>{t.id}</Link> {t.label ?? `${t.source} → ${t.destination}`}</li>
        ))}
      </ul>
      <p className="mt-6 text-slate-500">Dev panel: add ?devtools=1 to any preview URL, or press Shift+D.</p>
    </div>
  )
}

export default function DevRoutes() {
  return (
    <Routes>
      <Route element={<DevShell />}>
        <Route index element={<DevIndex />} />
        <Route path="workstation" element={<MasterWorkstation />} />
        <Route path="experience" element={<Experience />} />
        <Route path="lcg/:lcg" element={<GroupPreview />} />
        <Route path="lcg/:lcg/:component" element={<GroupPreview />} />
        <Route path="transition/:id" element={<TransitionPreview />} />
        <Route path="*" element={<DevMessage>Unknown dev route.</DevMessage>} />
      </Route>
    </Routes>
  )
}

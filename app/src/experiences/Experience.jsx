// The complete cinematic website in narrative order: Phase 00 master
// workstation, then LCG01-LCG09. Each group is lazy-loaded when reached in
// the tree; unpublished scenes render nothing for visitors.
import { lazy, Suspense } from 'react'
import MasterWorkstation from './phase00/MasterWorkstation'
import { LCGS } from '../config/registry.generated'

const groupModules = import.meta.glob('./LCG*/index.jsx')
const groups = LCGS.map((g) => ({ ...g, Component: lazy(groupModules[`./${g.folder}/index.jsx`]) }))

export default function Experience() {
  return (
    <div className="bg-black">
      <MasterWorkstation />
      {groups.map(({ id, Component }) => (
        <Suspense key={id} fallback={null}>
          <Component />
        </Suspense>
      ))}
    </div>
  )
}

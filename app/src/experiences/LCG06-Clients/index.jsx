// LCG06 · Clients. Logical group entry point: renders its components in order.
// Each component is lazy-loaded, so previewing one never loads the others.
import { lazy, Suspense, useLayoutEffect, useRef } from 'react'
import { createSceneTimeline, disposeSceneTimeline } from '../../core/animation/TimelineManager'
import { groupConfig } from './group.config'
import { createGroupTimeline } from './group.timeline'

const components = {
  'P06-C01': lazy(() => import('./components/P06-C01-ClientsIntroduction/index.jsx')),
  'P06-C02': lazy(() => import('./components/P06-C02-IndustriesSupported/index.jsx')),
  'P06-C03': lazy(() => import('./components/P06-C03-DeliveryContext/index.jsx')),
  'P06-C04': lazy(() => import('./components/P06-C04-ClientLogoShowcase/index.jsx')),
  'P02-C03': lazy(() => import('./components/P02-C03-CompanyStatistics/index.jsx')),
}

export default function Group_LCG06({ only }) {
  const ref = useRef(null)
  useLayoutEffect(() => {
    createSceneTimeline(groupConfig.lcgId, ref.current, createGroupTimeline)
    return () => disposeSceneTimeline(groupConfig.lcgId)
  }, [])
  const ids = only ? [only] : groupConfig.components
  return (
    <div ref={ref} data-lcg-id={groupConfig.lcgId} data-status={groupConfig.status}>
      {ids.map((id) => {
        const Component = components[id]
        return Component ? (
          <Suspense key={id} fallback={null}>
            <Component />
          </Suspense>
        ) : null
      })}
    </div>
  )
}

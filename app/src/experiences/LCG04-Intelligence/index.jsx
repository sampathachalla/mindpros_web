// LCG04 · Intelligence. Logical group entry point: renders its components in order.
// Each component is lazy-loaded, so previewing one never loads the others.
import { lazy, Suspense, useLayoutEffect, useRef } from 'react'
import { createSceneTimeline, disposeSceneTimeline } from '../../core/animation/TimelineManager'
import { groupConfig } from './group.config'
import { createGroupTimeline } from './group.timeline'

const components = {
  'P07-C01': lazy(() => import('./components/P07-C01-InsightsIntroduction/index.jsx')),
  'P07-C02': lazy(() => import('./components/P07-C02-TechnologyPerspectives/index.jsx')),
  'P11-C01': lazy(() => import('./components/P11-C01-AIServicesIntroduction/index.jsx')),
  'P11-C02': lazy(() => import('./components/P11-C02-AIUseCases/index.jsx')),
  'P11-C03': lazy(() => import('./components/P11-C03-AIDeliveryProcess/index.jsx')),
}

export default function Group_LCG04({ only }) {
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

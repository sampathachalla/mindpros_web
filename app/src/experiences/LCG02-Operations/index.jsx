// LCG02 · Operational Engine. Logical group entry point: renders its components in order.
// Each component is lazy-loaded, so previewing one never loads the others.
import { lazy, Suspense, useLayoutEffect, useRef } from 'react'
import { createSceneTimeline, disposeSceneTimeline } from '../../core/animation/TimelineManager'
import { groupConfig } from './group.config'
import { createGroupTimeline } from './group.timeline'

const components = {
  'P01-C02': lazy(() => import('./components/P01-C02-ConnectedDeliverySystem/index.jsx')),
  'P03-C03': lazy(() => import('./components/P03-C03-EngagementModel/index.jsx')),
  'P01-C06': lazy(() => import('./components/P01-C06-EngagementProcess/index.jsx')),
  'P06-C05': lazy(() => import('./components/P06-C05-ClientDeliveryCapabilities/index.jsx')),
  'P06-C06': lazy(() => import('./components/P06-C06-WorkingRelationship/index.jsx')),
}

export default function Group_LCG02({ only }) {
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

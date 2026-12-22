// LCG03 · Capabilities. Logical group entry point: renders its components in order.
// Each component is lazy-loaded, so previewing one never loads the others.
import { lazy, Suspense, useLayoutEffect, useRef } from 'react'
import { createSceneTimeline, disposeSceneTimeline } from '../../core/animation/TimelineManager'
import { groupConfig } from './group.config'
import { createGroupTimeline } from './group.timeline'

const components = {
  'P03-C01': lazy(() => import('./components/P03-C01-CapabilitiesIntroduction/index.jsx')),
  'P03-C02': lazy(() => import('./components/P03-C02-SixCoreCapabilities/index.jsx')),
  'P10-C01': lazy(() => import('./components/P10-C01-StaffingIntroduction/index.jsx')),
  'P10-C02': lazy(() => import('./components/P10-C02-StaffingModels/index.jsx')),
  'P10-C03': lazy(() => import('./components/P10-C03-StaffingDeliveryProcess/index.jsx')),
}

export default function Group_LCG03({ only }) {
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

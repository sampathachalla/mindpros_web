// LCG05 · Products. Logical group entry point: renders its components in order.
// Each component is lazy-loaded, so previewing one never loads the others.
import { lazy, Suspense, useLayoutEffect, useRef } from 'react'
import { createSceneTimeline, disposeSceneTimeline } from '../../core/animation/TimelineManager'
import { groupConfig } from './group.config'
import { createGroupTimeline } from './group.timeline'

const components = {
  'P04-C01': lazy(() => import('./components/P04-C01-ProductsIntroduction/index.jsx')),
  'P04-C03': lazy(() => import('./components/P04-C03-SolutionCategories/index.jsx')),
  'P04-C02': lazy(() => import('./components/P04-C02-FiveProductShowcase/index.jsx')),
  'P04-C04': lazy(() => import('./components/P04-C04-DetailedProductShowcase/index.jsx')),
  'P04-C05': lazy(() => import('./components/P04-C05-AIProductCapabilities/index.jsx')),
}

export default function Group_LCG05({ only }) {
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

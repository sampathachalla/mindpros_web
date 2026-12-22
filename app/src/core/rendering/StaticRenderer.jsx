// A single rendered still (WebP/AVIF) with responsive sizes. Fit follows the
// same fitRect math as the canvas players and the anchor overlay.
import { useEffect, useRef } from 'react'
import { useElementSize } from '../../hooks/cinematic/useCinematic'
import { fitRect, objectPosition } from '../responsive/ViewportManager'
import { sceneStats } from '../../devtools/runtimeStats'

export default function StaticRenderer({ sceneId, variant, alt = '', fit = 'smart', focal, maxCrop, priority = true, onLayout, onReady }) {
  const boxRef = useRef(null)
  const { width: cw, height: ch } = useElementSize(boxRef)
  const rect = fitRect(cw, ch, variant.width, variant.height, { fit, focal, maxCrop })

  useEffect(() => {
    if (cw && ch) onLayout?.(rect, { width: cw, height: ch })
    const s = sceneStats(sceneId)
    Object.assign(s, { renderer: 'static', mediaWidth: variant.width, mediaHeight: variant.height,
      canvasWidth: Math.round(rect.width), canvasHeight: Math.round(rect.height), frame: null, totalFrames: null })
  }, [cw, ch, rect.x, rect.y, rect.width, rect.height, rect.mode, variant.width, variant.height, sceneId]) // eslint-disable-line

  const srcSet = variant.srcset?.map((s) => `${s.src} ${s.w}w`).join(', ')
  return (
    <div ref={boxRef} className="absolute inset-0 overflow-hidden">
      {cw > 0 && (
        <img
          src={variant.src ?? variant.srcset?.[0]?.src}
          srcSet={srcSet}
          sizes={`${Math.ceil(rect.width)}px`}
          width={variant.width}
          height={variant.height}
          alt={alt}
          decoding="async"
          fetchPriority={priority ? 'high' : 'auto'}
          loading={priority ? 'eager' : 'lazy'}
          draggable={false}
          onLoad={(e) => {
            sceneStats(sceneId).loadedAssets = 1
            onReady?.(e.currentTarget)
          }}
          className="block h-full w-full select-none"
          style={{ objectFit: rect.mode === 'cover' ? 'cover' : 'contain', objectPosition: objectPosition(rect, cw, ch) }}
        />
      )}
    </div>
  )
}

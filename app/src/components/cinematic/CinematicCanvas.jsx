import { Suspense, useEffect } from 'react'
import { Canvas, useThree } from '@react-three/fiber'

function ContextMonitor({ onContextLost, onContextRestored }) {
  const canvas = useThree((state) => state.gl.domElement)
  const invalidate = useThree((state) => state.invalidate)

  useEffect(() => {
    function lose(event) {
      event.preventDefault()
      onContextLost()
    }
    function restore() {
      invalidate()
      onContextRestored()
    }
    canvas.addEventListener('webglcontextlost', lose)
    canvas.addEventListener('webglcontextrestored', restore)
    return () => {
      canvas.removeEventListener('webglcontextlost', lose)
      canvas.removeEventListener('webglcontextrestored', restore)
    }
  }, [canvas, invalidate, onContextLost, onContextRestored])

  return null
}

export default function CinematicCanvas({ children, onContextLost, onContextRestored, ...props }) {
  return (
    <Canvas
      {...props}
      frameloop="demand"
      style={{ pointerEvents: 'none' }}
    >
      <ContextMonitor onContextLost={onContextLost} onContextRestored={onContextRestored} />
      <Suspense fallback={null}>{children}</Suspense>
    </Canvas>
  )
}

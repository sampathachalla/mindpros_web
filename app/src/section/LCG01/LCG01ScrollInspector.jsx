import { useEffect, useState } from 'react'
import { lcg01Config } from './LCG01Config'
import './LCG01Viewer.css'

export default function LCG01ScrollInspector({ reportFrameRef, playheadRef }) {
  const [snapshot, setSnapshot] = useState(null)

  useEffect(() => {
    const report = ({ progress, frame, seconds, sceneIndex }) => {
      setSnapshot((previous) => previous?.progress === progress ? previous : { progress, frame, seconds, sceneIndex })
    }
    reportFrameRef.current = report
    report(playheadRef.current)
    return () => { reportFrameRef.current = null }
  }, [playheadRef, reportFrameRef])

  const scene = lcg01Config.scenes[snapshot?.sceneIndex ?? 0]
  const step = scene.steps.findLast(([frame]) => frame <= (snapshot?.frame ?? 1))

  return (
    <details className="lcg01-viewer" open>
      <summary>LCG01 scroll inspection</summary>
      {snapshot && (
        <output
          aria-label="LCG01 scroll playback"
          data-progress={snapshot.progress}
          data-frame={snapshot.frame}
          data-time={snapshot.seconds}
          data-scene={scene.id}
          data-step={step?.[1]}
        >
          {(snapshot.progress * 100).toFixed(2)}% · {snapshot.seconds.toFixed(3)} s · Frame {snapshot.frame.toFixed(2)}
          <br />{scene.name} · {step?.[1]}
        </output>
      )}
    </details>
  )
}

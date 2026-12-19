import { useCallback, useEffect, useRef, useState } from 'react'
import { lcg01Config } from './LCG01Config'
import './LCG01Viewer.css'

const { fps, firstFrame, lastFrame } = lcg01Config.animation

function timelineFrame(value) {
  return Math.min(lastFrame, Math.max(firstFrame, Number(value)))
}

function ViewerControls({ ready, failed, seek, clips, stats, camera, setCamera }) {
  const [frame, setFrame] = useState(firstFrame)
  const [playing, setPlaying] = useState(false)
  const [selectedClip, setSelectedClip] = useState('')
  const frameRef = useRef(firstFrame)
  const clip = clips.find(({ name }) => name === selectedClip)

  useEffect(() => {
    if (!playing || !ready) return
    let request
    const initialFrame = frameRef.current
    const start = performance.now()
    let displayedAt = 0

    function tick(now) {
      const next = timelineFrame(initialFrame + (now - start) * fps / 1000)
      frameRef.current = next
      seek(next)
      if (now - displayedAt >= 100 || next === lastFrame) {
        setFrame(next)
        displayedAt = now
      }
      if (next < lastFrame) request = requestAnimationFrame(tick)
      else setPlaying(false)
    }

    request = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(request)
  }, [playing, ready, seek])

  function jump(value) {
    const next = timelineFrame(value)
    if (!Number.isFinite(next)) return
    setPlaying(false)
    frameRef.current = next
    setFrame(next)
    seek(next)
  }

  return (
    <details className="lcg01-viewer" open>
      <summary>LCG01 inspection</summary>
      {failed && <p role="alert">The 3D canvas is unavailable.</p>}
      <fieldset disabled={!ready}>
        <legend>Playback</legend>
        <div className="lcg01-viewer-row">
          <button type="button" onClick={() => {
            if (frameRef.current >= lastFrame) jump(firstFrame)
            setPlaying(true)
          }} disabled={playing}>Play</button>
          <button type="button" onClick={() => { setPlaying(false); setFrame(frameRef.current) }} disabled={!playing}>Pause</button>
          <button type="button" onClick={() => jump(firstFrame)}>Restart</button>
          <button type="button" onClick={() => jump(Math.round(frameRef.current) - 1)}>Previous frame</button>
          <button type="button" onClick={() => jump(Math.round(frameRef.current) + 1)}>Next frame</button>
        </div>
        <label>Scrub frame
          <input type="range" min={firstFrame} max={lastFrame} value={Math.round(frame)} onChange={(event) => jump(event.target.value)} />
        </label>
        <div className="lcg01-viewer-row">
          <label>Frame
            <input type="number" min={firstFrame} max={lastFrame} value={Math.round(frame)} onChange={(event) => jump(event.target.value)} />
          </label>
          <label>Animation time (s)
            <input type="number" min={firstFrame / fps} max={lastFrame / fps} step="any" value={(frame / fps).toFixed(3)}
              onChange={(event) => jump(Number(event.target.value) * fps)} />
          </label>
          <label>Camera
            <select value={camera} onChange={(event) => setCamera(event.target.value)}>
              <option value="authored">CAM_MAIN</option>
              <option value="fixed">CAM_MAIN (fixed at frame 1)</option>
            </select>
          </label>
        </div>
        <p><output aria-label="Frame and rendering statistics">Frame {Math.round(frame)} · {(frame / fps).toFixed(3)} s · {camera === 'fixed' ? 'CAM_MAIN (frame 1)' : 'CAM_MAIN'} · {stats.calls} draw calls · {stats.triangles} triangles</output></p>
        <label>Active clips ({clips.length} concurrent)
          <select value={selectedClip} onChange={(event) => setSelectedClip(event.target.value)}>
            <option value="">Inspect a clip</option>
            {clips.map(({ name }) => <option key={name}>{name}</option>)}
          </select>
        </label>
        {clip && (
          <div>
            <button type="button" onClick={() => jump(Math.round(clip.start * fps))}>Seek to clip start</button>
            <p>{clip.start.toFixed(3)}–{clip.duration.toFixed(3)} s</p>
            <ul>{clip.tracks.map(({ name, keys }) => <li key={name}>{name} · {keys} keys</li>)}</ul>
          </div>
        )}
      </fieldset>
    </details>
  )
}

export default function LCG01Viewer({ id, Stage }) {
  const [clips, setClips] = useState([])
  const [camera, setCamera] = useState('authored')
  const [stats, setStats] = useState({ calls: 0, triangles: 0 })
  const onRender = useCallback((next) => {
    setStats((previous) => next.calls === previous.calls && next.triangles === previous.triangles ? previous : next)
  }, [])

  return (
    <Stage id={id} inspection={{
      camera,
      onClips: setClips,
      onRender,
      Controls: ViewerControls,
      clips, stats, setCamera,
    }} />
  )
}

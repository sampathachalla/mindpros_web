import { lcg01Config } from './LCG01Config'

const { animation, scenes } = lcg01Config
export const scrollTravelVh = scenes.reduce((total, { scrollVh }) => total + scrollVh, 0)

let offset = 0
const segments = scenes.map((scene, index) => {
  const start = offset
  offset += scene.scrollVh
  return {
    from: start / scrollTravelVh,
    to: offset / scrollTravelVh,
    startFrame: scene.firstFrame,
    endFrame: scenes[index + 1]?.firstFrame ?? animation.lastFrame,
  }
})

export function gltfSeconds(frame) {
  return (frame - animation.firstFrame + animation.firstGltfFrame) / animation.fps
}

export function progressForFrame(frame) {
  const value = Math.min(animation.lastFrame, Math.max(animation.firstFrame, frame))
  const segment = segments.find(({ endFrame }) => value <= endFrame)
  const ratio = (value - segment.startFrame) / (segment.endFrame - segment.startFrame)
  return segment.from + ratio * (segment.to - segment.from)
}

export function seekPlayhead(playhead, progress) {
  const value = Math.min(1, Math.max(0, progress))
  const index = segments.findLastIndex(({ from }) => value >= from)
  const segment = segments[index]
  const ratio = (value - segment.from) / (segment.to - segment.from)
  const frame = segment.startFrame + ratio * (segment.endFrame - segment.startFrame)
  playhead.progress = value
  playhead.frame = frame
  playhead.seconds = gltfSeconds(frame)
  playhead.sceneIndex = index
  return playhead
}

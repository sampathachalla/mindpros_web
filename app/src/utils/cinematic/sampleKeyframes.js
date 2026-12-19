export default function sampleKeyframes(keys, frame) {
  if (!keys?.length) return 0
  let low = 0
  let high = keys.length - 1
  if (frame <= keys[0][0]) return keys[0][1]
  if (frame >= keys[high][0]) return keys[high][1]

  while (high - low > 1) {
    const middle = Math.floor((low + high) / 2)
    if (keys[middle][0] <= frame) low = middle
    else high = middle
  }

  const [start, from] = keys[low]
  const [end, to] = keys[high]
  return from + ((to - from) * (frame - start)) / (end - start)
}

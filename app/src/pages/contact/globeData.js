// Coarse, hand-drawn continent outlines as [lon, lat] rings. Stylized, not accurate borders.
export const LAND = [
  [[-168, 66], [-162, 70], [-140, 70], [-120, 72], [-95, 72], [-80, 73], [-62, 66], [-55, 52], [-66, 45], [-70, 42], [-76, 38], [-81, 31], [-80, 25], [-82, 28], [-84, 30], [-90, 29], [-97, 26], [-97, 22], [-92, 18], [-87, 21], [-84, 15], [-83, 10], [-78, 8], [-85, 12], [-92, 15], [-105, 20], [-110, 24], [-112, 30], [-117, 32], [-124, 40], [-124, 48], [-133, 56], [-150, 60], [-165, 60]],
  [[-55, 60], [-42, 60], [-20, 70], [-20, 80], [-60, 82], [-72, 77], [-58, 70]],
  [[-80, 9], [-72, 12], [-60, 10], [-50, 0], [-35, -5], [-39, -15], [-48, -26], [-58, -38], [-65, -42], [-68, -55], [-74, -50], [-72, -30], [-71, -18], [-81, -5], [-78, 2]],
  [[-10, 36], [-9, 43], [-2, 44], [-5, 48], [-2, 51], [5, 54], [8, 57], [5, 62], [10, 70], [30, 71], [40, 66], [50, 68], [60, 60], [50, 45], [40, 42], [28, 41], [22, 36], [15, 38], [12, 44], [8, 44], [3, 43], [-5, 36]],
  [[-5, 50], [2, 51], [0, 55], [-3, 59], [-6, 57], [-5, 54]],
  [[-17, 21], [-10, 30], [-6, 36], [10, 37], [20, 32], [32, 31], [34, 28], [43, 12], [51, 12], [42, -2], [40, -15], [35, -25], [20, -35], [17, -29], [12, -18], [13, -6], [9, 4], [-8, 4], [-15, 10]],
  [[26, 40], [36, 36], [35, 31], [44, 13], [56, 24], [60, 25], [67, 24], [73, 18], [78, 8], [80, 15], [88, 22], [93, 20], [98, 15], [100, 3], [104, 1], [107, 11], [109, 20], [118, 24], [122, 31], [120, 40], [128, 35], [130, 43], [140, 48], [143, 59], [160, 61], [178, 66], [180, 70], [140, 73], [110, 77], [80, 73], [60, 70], [50, 68], [40, 66], [30, 60], [40, 47], [50, 45], [45, 40]],
  [[130, 31], [141, 36], [142, 45], [139, 40], [133, 34]],
  [[95, 5], [105, -6], [120, -9], [140, -5], [130, 0], [118, 5], [108, 2]],
  [[114, -22], [122, -18], [130, -12], [137, -12], [142, -11], [146, -19], [153, -26], [150, -37], [141, -38], [131, -31], [115, -34]],
]

const DEG = Math.PI / 180

export function latLonToVec3(lat, lon, radius = 1) {
  const phi = (90 - lat) * DEG
  const theta = (lon + 180) * DEG
  return [
    -radius * Math.sin(phi) * Math.cos(theta),
    radius * Math.cos(phi),
    radius * Math.sin(phi) * Math.sin(theta),
  ]
}

export function facingRotation(lat, lon) {
  const [x, , z] = latLonToVec3(lat, lon)
  return { x: lat * DEG, y: Math.atan2(-x, z) }
}

function pointInRing(lon, lat, ring) {
  let inside = false
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i, i += 1) {
    const [xi, yi] = ring[i]
    const [xj, yj] = ring[j]
    const crosses = yi > lat !== yj > lat && lon < ((xj - xi) * (lat - yi)) / (yj - yi) + xi
    if (crosses) inside = !inside
  }
  return inside
}

export function isLand(lat, lon) {
  return LAND.some((ring) => pointInRing(lon, lat, ring))
}

export function landPoints(samples = 14000) {
  const points = []
  const golden = Math.PI * (3 - Math.sqrt(5))
  for (let i = 0; i < samples; i += 1) {
    const y = 1 - (i / (samples - 1)) * 2
    const lat = Math.asin(y) / DEG
    const lon = ((((i * golden) / DEG) % 360) + 360) % 360 - 180
    if (isLand(lat, lon)) points.push([lat, lon])
  }
  return points
}

export function equirect(lat, lon, width, height) {
  return [((lon + 180) / 360) * width, ((90 - lat) / 180) * height]
}

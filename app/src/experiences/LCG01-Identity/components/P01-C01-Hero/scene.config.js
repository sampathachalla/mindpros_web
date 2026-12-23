// P01-C01 · Hero (LCG01). Scene configuration.
export const sceneConfig = {
  sceneId: 'P01-C01',
  componentId: 'P01-C01',
  lcgId: 'LCG01',
  name: 'Hero',
  anchorId: 'P01-C01',
  status: 'ACTIVE',
  deviceId: 'HW-001',
  publicDir: 'LCG01/P01-C01',
  productionPath: '07_LCG_Production/LCG01_Identity/P01-C01_Hero',
  // Dark studio pictures may be cropped, but never on the hardware side.
  fit: 'cover',
  focal: { x: 0.8, y: 0.5 },
}

// The phone pictures have the hardware in the middle.
export const phoneConfig = { ...sceneConfig, focal: { x: 0.5, y: 0.5 } }

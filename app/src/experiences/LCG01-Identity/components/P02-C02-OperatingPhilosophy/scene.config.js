// P02-C02 · Operating philosophy (LCG01). Scene configuration.
export const sceneConfig = {
  sceneId: 'P02-C02',
  componentId: 'P02-C02',
  lcgId: 'LCG01',
  name: 'Operating philosophy',
  anchorId: 'P02-C02',
  status: 'ACTIVE',
  deviceId: 'HW-002',
  publicDir: 'LCG01/P02-C02',
  productionPath: '07_LCG_Production/LCG01_Identity/P02-C02_Operating_Philosophy',
  fit: 'cover',
  focal: { x: 0.8, y: 0.5 },
}

// The phone pictures have the hardware in the middle.
export const phoneConfig = { ...sceneConfig, focal: { x: 0.5, y: 0.5 } }

// P02-C01 · Company introduction (LCG01). Scene configuration.
export const sceneConfig = {
  sceneId: 'P02-C01',
  componentId: 'P02-C01',
  lcgId: 'LCG01',
  name: 'Company introduction',
  anchorId: 'P02-C01',
  status: 'ACTIVE',
  deviceId: 'HW-001',
  publicDir: 'LCG01/P02-C01',
  productionPath: '07_LCG_Production/LCG01_Identity/P02-C01_Company_Introduction',
  fit: 'cover',
  focal: { x: 0.8, y: 0.5 },
}

// The phone pictures have the hardware in the middle.
export const phoneConfig = { ...sceneConfig, focal: { x: 0.5, y: 0.5 } }
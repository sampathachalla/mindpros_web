// P01-C06 · Engagement process (LCG02). Scene configuration.
export const sceneConfig = {
  sceneId: 'P01-C06',
  componentId: 'P01-C06',
  lcgId: 'LCG02',
  name: 'Engagement process',
  anchorId: 'P01-C06',
  status: 'ACTIVE',
  deviceId: 'HW-008',
  publicDir: 'LCG02/P01-C06',
  productionPath: '07_LCG_Production/LCG02_Operational_Engine/P01-C06_Engagement_Process',
  fit: 'cover',
  focal: { x: 0.8, y: 0.5 },
}

// The phone pictures have the hardware in the middle.
export const phoneConfig = { ...sceneConfig, focal: { x: 0.5, y: 0.5 } }

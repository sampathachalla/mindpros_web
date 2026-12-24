// P03-C03 · Engagement model (LCG02). Scene configuration.
export const sceneConfig = {
  sceneId: 'P03-C03',
  componentId: 'P03-C03',
  lcgId: 'LCG02',
  name: 'Engagement model',
  anchorId: 'P03-C03',
  status: 'ACTIVE',
  deviceId: 'HW-004',
  publicDir: 'LCG02/P03-C03',
  productionPath: '07_LCG_Production/LCG02_Operational_Engine/P03-C03_Engagement_Model',
  fit: 'cover',
  focal: { x: 0.8, y: 0.5 },
}

// The phone pictures have the hardware in the middle.
export const phoneConfig = { ...sceneConfig, focal: { x: 0.5, y: 0.5 } }

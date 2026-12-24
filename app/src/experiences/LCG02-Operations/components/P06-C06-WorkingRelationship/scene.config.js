// P06-C06 · Working relationship (LCG02). Scene configuration.
export const sceneConfig = {
  sceneId: 'P06-C06',
  componentId: 'P06-C06',
  lcgId: 'LCG02',
  name: 'Working relationship',
  anchorId: 'P06-C06',
  status: 'ACTIVE',
  deviceId: 'HW-015',
  publicDir: 'LCG02/P06-C06',
  productionPath: '07_LCG_Production/LCG02_Operational_Engine/P06-C06_Working_Relationship',
  fit: 'cover',
  focal: { x: 0.8, y: 0.5 },
}

// The phone pictures have the hardware in the middle.
export const phoneConfig = { ...sceneConfig, focal: { x: 0.5, y: 0.5 } }

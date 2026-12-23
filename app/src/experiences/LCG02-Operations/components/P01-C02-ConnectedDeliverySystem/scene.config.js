// P01-C02 · Connected delivery system (LCG02). Scene configuration.
export const sceneConfig = {
  sceneId: 'P01-C02',
  componentId: 'P01-C02',
  lcgId: 'LCG02',
  name: 'Connected delivery system',
  anchorId: 'P01-C02',
  status: 'ACTIVE',
  deviceId: 'HW-002',
  publicDir: 'LCG02/P01-C02',
  productionPath: '07_LCG_Production/LCG02_Operational_Engine/P01-C02_Connected_Delivery_System',
  fit: 'cover',
  focal: { x: 0.8, y: 0.5 },
}

// The phone pictures have the hardware in the middle.
export const phoneConfig = { ...sceneConfig, focal: { x: 0.5, y: 0.5 } }

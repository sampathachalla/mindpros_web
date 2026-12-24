// P06-C05 · Client delivery capabilities (LCG02). Scene configuration.
export const sceneConfig = {
  sceneId: 'P06-C05',
  componentId: 'P06-C05',
  lcgId: 'LCG02',
  name: 'Client delivery capabilities',
  anchorId: 'P06-C05',
  status: 'ACTIVE',
  deviceId: 'HW-003',
  publicDir: 'LCG02/P06-C05',
  productionPath: '07_LCG_Production/LCG02_Operational_Engine/P06-C05_Client_Delivery_Capabilities',
  fit: 'cover',
  focal: { x: 0.8, y: 0.5 },
}

// The phone pictures have the hardware in the middle.
export const phoneConfig = { ...sceneConfig, focal: { x: 0.5, y: 0.5 } }

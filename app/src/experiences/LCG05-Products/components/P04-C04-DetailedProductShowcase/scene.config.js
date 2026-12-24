// P04-C04 · Detailed Product Showcase (LCG05). Scene configuration.
// The Explore details state of the five-product carousel: it has no stage of
// its own and opens inside P04-C02's pinned stage, sharing the live
// ProductStage and the product records (LCG05.md, S04).
export const sceneConfig = {
  sceneId: 'P04-C04',
  componentId: 'P04-C04',
  lcgId: 'LCG05',
  name: 'Detailed Product Showcase',
  anchorId: 'P04-C04',
  status: 'PENDING',
  deviceId: 'DSP-001',
  publicDir: 'LCG05/P04-C04',
  productionPath: '07_LCG_Production/LCG05_Products/P04-C04_Detailed_Product_Showcase',
  scene: 'LCG05_P04-C04_S01',
  renderer: 'live-svg',
  hostComponent: 'P04-C02',
  // The disclosure panel's element id (the Explore details button controls it).
  panelId: 'p04-c04-details',
  priority: 'normal',
}

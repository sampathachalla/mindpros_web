// PHASE00 · Master workstation. Scene configuration.
// Media comes from public/cinematic/phase00/manifest.json, which the sync tool
// writes from the real Blender render. Nothing here references the reference
// image; when no render has been synced the stage stays pending.
export const workstationConfig = {
  sceneId: 'PHASE00',
  componentId: null,
  lcgId: null,
  name: 'Master workstation',
  anchorId: 'phase00',
  status: 'ACTIVE',
  publicDir: 'phase00',
  productionPath: '06_Master_Workstation',
  // Cover the viewport unless that crops more than 12% of the render on an
  // axis; then letterbox, so no workstation device is cut off.
  fit: 'smart',
  // Wide windows lose more of the desk edge than of the wall: the sign stays below the navigation.
  focal: { x: 0.5, y: 0.15 },
  maxCrop: 0.12,
  // The move into the PC ends with the framing of the scenes inside.
  arrive: { from: 0.75, fit: 'cover', focal: { x: 0.8, y: 0.5 } },
}

// Phones show the inside upright; PcEntrance.jsx blends over to it.
export const workstationPhoneConfig = { ...workstationConfig, arrive: undefined }

// Scroll moves the camera in to the PC, the same pictures as a click on it.
export const workstationScroll = {
  distance: '300vh',
  pin: true,
  scrub: true,
}

// Reduced motion shows the still, so there is nothing to scroll through.
export const workstationStillScroll = {
  distance: 0,
  pin: false,
  scrub: true,
}

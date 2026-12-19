const assetRoot = `${import.meta.env.BASE_URL}cinematic/LCG01/`

export const lcg01Config = {
  assets: {
    model: `${assetRoot}original/LCG01_S03.gltf`,
    signals: `${assetRoot}original/signals.json`,
    fallbackImage: `${assetRoot}fallback/LCG01_S03_CP07_v002_frame_0360.png`,
  },
  animation: { fps: 30, firstFrame: 1, lastFrame: 990, firstGltfFrame: 1, clips: 134, tracks: 147 },
  scroll: { scrubSeconds: 0.18 },
  hero: {
    title: [1, 30],
    initialTitleOpacity: 0.9,
    heading: [[16, 34], [24, 44]],
    // The headline gives way to the module tour, then returns with the full copy.
    summaryExit: [60, 70],
    summaryReturn: [326, 338],
    requirement: [330, 342],
    capability: [336, 348],
    // Each module's text arrives as the camera settles on it.
    tour: [
      { id: 'team', enter: [70, 78], exit: [89, 98] },
      { id: 'system', enter: [98, 107], exit: [119, 128] },
      { id: 'infrastructure', enter: [128, 137], exit: [149, 158] },
      { id: 'mission', enter: [158, 167], exit: [197, 206] },
      { id: 'talent', enter: [206, 215], exit: [227, 236] },
      { id: 'engineering', enter: [236, 245], exit: [257, 266] },
      { id: 'delivery', enter: [266, 275], exit: [287, 296] },
      { id: 'operations', enter: [296, 305], exit: [316, 326] },
    ],
  },
  introduction: {
    heroExit: [361, 375],
    title: [388, 398],
    heading: [[392, 404], [397, 410], [402, 416]],
    description: [412, 428],
  },
  philosophy: {
    introductionExit: [446, 464],
    beats: [
      { id: 'overview', title: [556, 578], heading: [586, 623], description: [661, 683], exit: [702, 719] },
      { id: 'clarity', title: [721, 733], heading: [730, 744], description: [739, 754], exit: [796, 806] },
      { id: 'fit', title: [808, 820], heading: [817, 830], description: [826, 840], exit: [871, 881] },
      { id: 'continuity', title: [883, 895], heading: [892, 905], description: [901, 916] },
    ],
  },
  scenes: [
    { id: 'awakening', name: 'The Awakening', firstFrame: 1, lastFrame: 360, scrollVh: 450, text: 'start', steps: [
      [1, 'Motherboard awakening'], [31, 'Processor activation'], [61, 'Customer requirements'],
      [208, 'MindPROS capabilities'], [321, 'Complete motherboard'],
    ] },
    { id: 'ecosystem', name: 'The Integrated Ecosystem', firstFrame: 361, lastFrame: 540, scrollVh: 220, text: 'end', steps: [
      [361, 'Ecosystem exploration'], [396, 'Processor communication'], [436, 'Integrated delivery'], [491, 'Unified motherboard'],
    ] },
    { id: 'intelligence', name: 'Operating Intelligence', firstFrame: 541, lastFrame: 990, scrollVh: 750, text: 'start', steps: [
      [541, 'Approach processor'], [586, 'Processor expansion'], [661, 'Silicon die'], [687, 'Internal semiconductor environment'],
      [721, 'Clarity'], [796, 'Fit'], [871, 'Continuity'], [946, 'Unified operating intelligence'],
    ] },
  ],
  camera: {
    name: 'CAM_MAIN',
    authoredAspect: 16 / 9,
    verticalCenter: { wide: 0.5, compact: 0.31 },
    // Scene 02 slides this view of the whole board from right to left, holds it for the copy,
    // then zooms straight to the authored camera at the last zoom frame.
    holdBoard: { frame: 361, slide: [363, 393], zoom: [444, 575] },
    levelBoard: { enter: [341, 361], exit: [554, 574] },
  },
  responsive: {
    compactQuery: '(max-width: 767px)',
    staticQuery: '(max-height: 32rem)',
  },
  rendering: {
    quality: import.meta.env.VITE_LCG01_QUALITY ?? 'auto',
    dpr: { wide: [1, 1.5], compact: [1, 1.25] },
    environmentResolution: { wide: 128, compact: 64 },
    environmentIntensity: 0.8,
    ambientIntensity: 0.08,
    studioLevels: [
      [1, 0.08], [18, 0.15], [36, 0.48], [56, 0.92],
      [360, 0.82], [540, 0.82], [638, 0.86], [672, 0.72],
      [687, 0.55], [721, 0.5], [780, 0.7], [852, 0.62], [929, 0.62], [990, 0.8],
    ],
    background: '#10161d',
  },
}

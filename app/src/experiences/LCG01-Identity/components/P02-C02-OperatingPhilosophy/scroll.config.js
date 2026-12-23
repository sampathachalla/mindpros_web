// P02-C02 · Operating philosophy (LCG01). Scroll plays the Blender pictures while the stage stays pinned.
export const scrollConfig = { distance: '750vh', pin: true, scrub: true }

// Reduced motion shows one still, so there is nothing to scroll through.
export const stillScrollConfig = { distance: 0, pin: false, scrub: true }

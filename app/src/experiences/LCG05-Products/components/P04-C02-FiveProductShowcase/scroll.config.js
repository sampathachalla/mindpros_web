// P04-C02 · Five Product Showcase (LCG05). One pinned stage, 1.3
// viewports of scrolling per product: the scroll plays the film (3.3 felt far
// too long, owner 2026-12-26). The product index is floor(progress × 5).
// Short or narrow screens release the pin and stack art and text (scene brief).
export const scrollConfig = { distance: '650vh', pin: true, scrub: true }
export const unpinnedScrollConfig = { distance: 0, pin: false, scrub: false }

// Pinning is released when the stacked layout would clip the copy.
export const PIN_MIN_HEIGHT = 560

// P04-C02 · Five Product Showcase (LCG05). One pinned stage, 3.3
// viewports of scrolling per product: the scroll plays the film, 13 s each, and
// with one viewport it ran by in about half a screen. The product index is
// floor(progress × 5).
// Short or narrow screens release the pin and stack art and text (scene brief).
export const scrollConfig = { distance: '1650vh', pin: true, scrub: true }
export const unpinnedScrollConfig = { distance: 0, pin: false, scrub: false }

// Pinning is released when the stacked layout would clip the copy.
export const PIN_MIN_HEIGHT = 560

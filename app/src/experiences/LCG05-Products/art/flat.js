// LCG05 · the flat drawing kit of the editorial sections (P04-C03, P04-C05):
// solid dark plates with a fine light outline, light ink lines and one blue
// accent. No gradients, no shadows, no glow filters. The approved product
// stories keep their own kit (scene.js).
export const INK = '#DCE6F5' // lines and small solid marks
export const PLATE = '#0B1527' // a shape's solid fill, one step above the page
export const ACCENT = '#429BFF' // the single colour that marks what matters

// A flat plate for any outline (the shape's data attributes go on the group).
export function plate(d, attrs = '', { stroke = INK, opacity = 0.55, width = 1.25 } = {}) {
  return `<g ${attrs}><path d="${d}" fill="${PLATE}" stroke="${stroke}" stroke-opacity="${opacity}" stroke-width="${width}"/></g>`
}

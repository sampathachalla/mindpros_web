// LCG03 + LCG04 Â· makes the Blender materials look touched: fine grain, brushed
// lines on metal, uneven gloss and a little dust, all worked out from the
// position on the part, so no pictures have to be loaded.
const GLASS = new Set(['clear', 'wafer', 'film'])
const BRUSHED = new Set(['steel', 'copper', 'brass', 'gold', 'shell'])
// surface -> [uneven gloss, bumps, bumps per unit, dust]
const FEEL = {
  steel: [0.2, 0.05, 34, 0.12], copper: [0.24, 0.05, 34, 0.2], brass: [0.22, 0.05, 34, 0.18], gold: [0.2, 0.05, 30, 0.12], shell: [0.12, 0.03, 60, 0.05],
  dark: [0.22, 0.05, 46, 0.25], grey: [0.2, 0.07, 52, 0.18], rubber: [0.15, 0.12, 40, 0.3], white: [0.14, 0.03, 60, 0.08], cap: [0.12, 0.035, 220, 0.05],
  deck: [0.12, 0.05, 260, 0.06], mat: [0.05, 0.4, 90, 0.2], oak: [0.3, 0.1, 6, 0.3], floor: [0.34, 0.05, 9, 0.35], pcb: [0.14, 0.03, 40, 0.15], black: [0.14, 0.03, 40, 0.15],
  chip: [0.16, 0.06, 60, 0.2], rim: [0.1, 0.02, 200, 0],
}

const HEAD = `
varying vec3 vGrain;
uniform vec4 uFeel; uniform float uBrushed;
float g_h(vec3 p) { p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float g_n(vec3 p) {
  vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(mix(g_h(i), g_h(i + vec3(1,0,0)), f.x), mix(g_h(i + vec3(0,1,0)), g_h(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(g_h(i + vec3(0,0,1)), g_h(i + vec3(1,0,1)), f.x), mix(g_h(i + vec3(0,1,1)), g_h(i + vec3(1,1,1)), f.x), f.y), f.z);
}
`

export const isGlass = (surface) => GLASS.has(surface)
export function finish(material, surface) {
  const feel = FEEL[surface]
  if (GLASS.has(surface)) Object.assign(material, { depthWrite: false, envMapIntensity: 1.6 })
  // a thin oxide film, as on a real wafer
  if (surface === 'silicon' || surface === 'wafer') Object.assign(material, { iridescence: 1, iridescenceIOR: 1.6, iridescenceThicknessMinimum: 260, iridescenceThicknessMaximum: 420 })
  if (surface === 'frost') material.depthWrite = true
  if (!feel) return material
  const brushed = BRUSHED.has(surface) ? 1 : 0
  material.onBeforeCompile = (shader) => {
    shader.uniforms.uFeel = { value: feel }
    shader.uniforms.uBrushed = { value: brushed }
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vGrain;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvGrain = position;')
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\n${HEAD}`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
        vec3 gp = vGrain * mix(vec3(uFeel.z), vec3(uFeel.z * .12, uFeel.z * 2.4, uFeel.z * 2.4), uBrushed);
        float gSee = 1. - smoothstep(.25, 1.1, length(fwidth(gp)));
        float gBig = g_n(vGrain * 1.7 + 4.) * .6 + g_n(vGrain * 5.3) * .4;
        float gFine = mix(.5, g_n(gp), gSee);
        roughnessFactor = clamp(roughnessFactor + (gBig - .5) * uFeel.x + (gFine - .5) * uFeel.x * .8, .06, 1.);
        diffuseColor.rgb *= 1. - uFeel.w * (1. - smoothstep(.25, .7, gBig));`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        vec3 gBump = vec3(gFine, g_n(gp + 17.3), g_n(gp + 41.7)) - .5;
        normal = normalize(normal + gBump * uFeel.y * gSee);`)
  }
  material.customProgramCacheKey = () => 'lcg0304-grain'
  return material
}

export { shaderMaterial } from '@drei/core/shaderMaterial.js'
export const useGLTF = (url) => globalThis.PV[url.match(/(\w+)\.glb/)[1]]
useGLTF.preload = () => {}
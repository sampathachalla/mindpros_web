import * as THREE from 'three'
import { shaderMaterial as sm } from 'F:/3Dassetgenerator/mindpros_web_lcg09/app/node_modules/@react-three/drei/core/shaderMaterial.js'
export const shaderMaterial = sm
export const useGLTF = (url) => globalThis.PV.gltf[url.match(/(\w+)\.glb/)[1]]
useGLTF.preload = () => {}
export const useTexture = (maps) => Object.fromEntries(Object.keys(maps).map((k) => [k, (globalThis.PV.tex[k] ??= Object.assign(new THREE.Texture(), { name: k }))]))
useTexture.preload = () => {}

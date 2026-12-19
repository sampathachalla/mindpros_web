# LCG01 glTF inspection

## Browser readiness

**Ready for a controlled browser integration. Visual fidelity remains unverified.** The glTF 2.0 package resolves every external dependency, all image files decode, and the installed Three.js loader supports the required instancing extension. The supplied React playback component needs repository-specific asset URLs, a canvas, lighting and environment reflections. The companion signal data and shaders are required to reproduce the animated electrical effects.

This inspection used the exported JSON, binary accessors, JPEGs, playback component, installed loader code and the Blender handoff documentation. Browser rendering, scrolling and device performance were not verified. Tests were not run.

## Asset package

The [original export](../../../app/public/cinematic/LCG01/original/) contains `LCG01_S03.gltf`, `LCG01_S03.bin`, 33 JPEG textures under `textures/`, `signals.json` and `LCG01Scene.jsx`. All 37 copies match the upstream export by SHA-256. The package is 10,610,607 bytes. The glTF references one 9,455,724-byte buffer and 33 images. Paths resolve with exact filename case. There are no embedded buffers or images, broken references, or absolute or machine-specific glTF URIs.

The inspection checked buffer length, 1,035 buffer-view and accessor spans, primitive attribute counts, triangle index bounds, sampled animation data and external image decoding. See [asset-manifest.json](asset-manifest.json) for paths, checksums, dimensions, materials and hierarchy.

## Scene and rendering cost

| Item | Exported value |
| --- | ---: |
| Scenes / nodes | 1 / 334 |
| Mesh definitions / mesh-bearing nodes / triangle primitives | 227 / 290 / 234 |
| Vertex entries / triangles across mesh definitions | 244,752 / 205,950 |
| GPU-instanced nodes / mesh placements including instances | 20 / 5,943 |
| Instance-expanded vertex entries / triangles | 795,632 / 704,742 |
| Materials / textures / images | 43 / 33 / 33 |
| Cameras / lights / skins / morph-target primitives | 1 / 0 / 0 / 0 |

Vertex entries count per-primitive POSITION records. Instance-expanded counts are scene totals before visibility, culling, and rendering passes. They are neither draw-call counts nor measured GPU cost. The seven root branches hold the camera rig, its target and focus references, the lighting controller, the micro world, the motherboard and the pulse controller. The motherboard contains the processor and eight module controllers. The micro world contains the three internal operating units and their signal circuitry.

The JPEGs total 822,459 bytes on disk. There are 25 at 512 × 512, six at 512 × 1024 and two at 1024 × 1024. A single uncompressed RGBA8 copy of each image would occupy about **45 MiB** at base resolution, or **60 MiB** with complete mip chains. These estimates exclude texture duplication by the renderer, geometry, render targets and environment maps.

`EXT_mesh_gpu_instancing` is required. `KHR_materials_anisotropy`, `KHR_materials_clearcoat` and `KHR_materials_specular` are used. The installed Three.js 0.187 loader registers all four. This export uses instancing to reuse geometry. It has no Draco or Meshopt geometry compression and no KTX2/Basis texture compression.

## Exported timeline and camera

The exported signal clock is **30 FPS, frames 1–990**. The last glTF sample is at **33.0 s**, the first is near **0.033333 s**, and the interval between those endpoints is about **32.966667 s**. The original storyboard planned 810 frames and 27 seconds. The Blender production timeline records cumulative exports ending at frames 360, 540 and 990. Its change log identifies a longer opening, with the later scenes shifted by 180 frames.

| Chapter | Original storyboard | Production frame range |
| --- | --- | --- |
| The Awakening | 1–180 | 1–360 |
| The Integrated Ecosystem | 181–360 | 361–540 |
| Operating Intelligence | 361–810 | 541–990 |

The glTF has **134 clips and 147 transform channels**: 26 translations, two rotations and 119 scales. There are 28 LINEAR channels and 119 STEP channels. Each target node/property pair is unique. The playback component samples the clips concurrently on one clock. Some objects activate later or stop moving earlier. Their clips should use endpoint clamping on the shared playhead. The clips are not sequential chapters or competing actions. The [animation metadata](animation-metadata.json) lists every clip and track with times, frame bounds, key counts and interpolation.

The authored perspective camera is `CTRL_CAMERA → CAM_MAIN`. The parent translation and camera rotation both span frames 1–990. `CTRL_CAMERA_TARGET` and `CTRL_FOCUS` are separate animated root nodes. The camera projection is static at approximately 28.4° vertical FOV, 16:9, and 0.05–2,000 clipping planes. Preserve the rig hierarchy and baked motion. Treat responsive framing as a separate browser check.

The binary channels include processor layer and contact movement. The heat spreader moves over frames 600–690, while the silicon-die mount moves over 622–660. Internal unit body tracks cover Clarity 720–795, Fit 795–870 and Continuity 870–945. The sidecar contains 258 signal curves for 127 named nodes, covering module activation, the eight pathway pulses, processor contacts and perimeter, the cover seam, the logo, and internal circuitry. Signal timestamps and the glTF transform channels are separate inputs to the same playhead.

## Blender feature compatibility

| Feature | What the export supplies |
| --- | --- |
| Procedural shaders and Geometry Nodes | The export contains concrete meshes, static PBR parameters, texture maps and GPU instances. Blender shader and Geometry Nodes graphs are absent. The origin of individual baked features cannot be established from glTF alone. |
| Animated materials and electrical pulses | No glTF material-property animation channels. The companion renderer interpolates `signals.json` and applies shader uniforms to custom `_trace_s`, `_trace_u` and `_order` attributes for effects such as pulse travel, draw masks and activation. The installed loader lowercases those attribute names as the shaders expect. |
| Object visibility | The original inventory contains Blender visibility keys. The glTF has stepped scale tracks and the companion shader applies alpha masks to selected effects. Browser review should check the resulting cuts and transitions. |
| Constraints and camera focus | The motion is available as baked transforms. Blender constraints and animated depth-of-field settings are absent. The exported focus node is a positional reference only. |
| Camera focal length | The glTF projection is static. There is no focal-length animation channel. The inspection found no evidence that an animated lens setting needs recreation. |
| Emissive properties | Seventeen materials have nonzero base emissive factors. Animated emissive intensity and masks depend on the companion shader. |
| Lighting, depth of field and compositor | No light definitions, depth-of-field configuration or compositor graph is exported. The companion renderer calls for canvas lighting and an environment for metallic reflections. Compare against Blender reference frames before selecting any additional post-processing. |

## Integration recommendation

1. Keep the source export intact. Place the adapted playback code in the existing singular `app/src/section/LCG01/` structure. Resolve the scene and signal URLs under Vite's base path using `cinematic/LCG01/original/`. The supplied component currently uses root-relative `/models/` URLs. Its public JSX copy is a reference source file. The current homepage has only an empty `section-1` anchor.
2. Mount one canvas and one model instance across all three chapters. Use one absolute GSAP ScrollTrigger playhead for the mixer, the camera, the signal uniforms and semantic HTML content. Seek from frame 1 through 990 and verify the first and final samples, stops, and reverse playback. Disable the exported component's default autoplay when scroll owns the playhead.
3. Preserve the authored transform scale and hierarchy, load the exported camera, and provision controlled lighting and environment reflections. Reuse the sidecar shader rules and verify that cloned materials, uniforms and camera state are cleaned up on unmount. Review chapter boundaries and content placement against rendered frames before committing text cue timings.
4. Measure GPU cost and visual fidelity on desktop and mobile before changing compression, pixel ratio or post-processing. Provide a reduced-motion presentation and an accessible static fallback. The optimized and fallback directories currently contain scaffolding only.

## Checkpoint

WEB-CP01 records this inspection and the evidence needed for the next phase. Application code, routing, dependencies and exported assets were preserved. See [checkpoints.json](checkpoints.json).

# WEB-CP11 · LCG01 performance report

WEB-CP10 was unavailable in the workspace and checkpoint archive. The baseline is the saved WEB-CP09 production build. The optimized build preserves the authored camera, object animations, material assignments, signal timing, and original glTF files.

## Asset inventory and delivery decisions

| Item | Original and delivered |
| --- | ---: |
| glTF JSON | 263,422 bytes |
| External binary buffer | 9,455,724 bytes |
| 33 JPEG textures on disk | 822,459 bytes |
| Signal JSON | 59,930 bytes |
| Live asset payload before HTTP overhead | 10,601,535 bytes |
| Mesh definitions / mesh-bearing nodes | 227 / 290 |
| Definition triangles / instance-expanded triangles | 205,950 / 704,742 |
| Unique images expanded to RGBA8, base / full mip chain | 45 / 60 MiB estimated |

- **Meshopt and Draco.** Neither codec is required by the source. The export contains GPU instancing, custom shader attributes, and shared buffers for animation. No encoding tools were available locally, so codec variants and decode cost were not benchmarked. A byte-level transport trial preserved every exported value and avoided additional runtime decoders. At gzip level 6 the binary shrank to 2,151,588 bytes, and at Brotli level 5 it shrank to 1,494,075 bytes. These figures are local compression trials. Serving precompressed assets depends on the deployment host and was not configured here.
- **KTX2 and resizing.** KTX2 is a candidate for reducing the estimated 45–60 MiB of expanded image storage. A production variant would need GPU-format and color-space checks, especially for normals and packed roughness/metalness. No KTX2 transcode or texture resizing was adopted. The local KTX2 encoder was unavailable, and the approved close-ups show fine texture detail.
- **WebP.** Encoding the 33 decoded textures as lossless WebP preserved their pixels but increased the total from 822,459 to 4,324,608 bytes. Quality-85 WebP reduced it to 255,264 bytes with lossy encoding. The original JPEGs were retained.
- **Materials, instancing, unused data, and keyframes.** All 43 materials, 33 textures, and 1,035 accessors are referenced. Six material definitions match another definition when names are excluded. Names participate in the signal-shader lookup, so those definitions stay separate. The export already uses GPU instancing on 20 nodes. Independently animated objects and all 134 clips were preserved. The renderer now skips subtrees hidden by exact zero-scale animation keys while the mixer continues evaluating their original tracks.

## Runtime changes

The HTML shell loads separately from the 3D chunk. Animated mode preloads the glTF and the signal sidecar together and reuses the loader cache. Reduced motion and the static quality profile skip the 3D code, geometry, and textures. The representative Blender poster and semantic copy are available during loading.

The existing demand renderer, desktop/compact DPR caps, and compact environment resolution remain in use. There are no shadow-map or postprocessing passes. The mixer skips unchanged frames. Mount-specific signal materials are disposed and mixer bindings are released on unmount. The shared source cache is bounded to this section's fixed URLs and reused on remount. During context loss, the stage shows the poster while retaining its scroll geometry. When WebGL returns, the same canvas redraws the existing playhead state.

Deployment can set `VITE_LCG01_QUALITY=economy` for a DPR of 1 or `VITE_LCG01_QUALITY=static` for the poster and complete HTML. The default `auto` profile retains approved wide and compact quality. The static path provides a fallback for deployments that cannot sustain direct WebGL rendering.

## Before and after

Chrome used SwiftShader software WebGL. Both production builds were served locally without HTTP compression. The wide viewport was 960 × 600 at DPR 1. The compact viewport was 390 × 844 with a device DPR of 2, capped at 1.25 by the section. The run measured one seven-second automated scroll sweep in each browser instance, plus settled checkpoints. Network totals cover the same-origin initial load, including the poster, and exclude the site's separately hosted fonts.

| Metric | WEB-CP09 | WEB-CP11 |
| --- | ---: | ---: |
| Initial shell JavaScript, minified | 1,446,685 B | 395,195 B |
| Initial shell JavaScript, gzip estimate | 420.72 kB | 135.33 kB |
| Separate 3D chunk, minified | Included in the shell | 1,053,849 B |
| Full animated JavaScript, minified | 1,446,685 B | 1,449,044 B |
| Full animated same-origin transfer | 12,555,342 B | 12,558,001 B |
| 3D resource requests / transfer | 36 / 10,612,335 B | 36 / 10,612,335 B |
| Wide at 37.5%, draw calls / triangles | 208 / 633,414 | 184 / 598,044 |
| Wide, internal world, draw calls / triangles at 75% | 74 / 62,384 | 53 / 55,832 |
| Wide, final frame, draw calls / triangles | 96 / 70,216 | 96 / 70,216 |
| Idle render passes after settling | 0 | 0 |
| Wide heap after first ready, forced GC | 10.30–10.31 MB | 9.94–10.07 MB |
| Wide heap after checkpoints and one sweep, forced GC | 11.97–12.01 MB | 11.79–11.92 MB |

The shell is **73% smaller**. Total JavaScript for the animated mode is broadly unchanged because that mode still needs the renderer. At 37.5% the measured draw-call count fell by 12%, and at 75% it fell by 28%. The final composition already draws all its visible units. Each wide screenshot at 0%, 12.5%, 25%, 37.5%, 50%, 62.5%, 75%, 87.5%, and 100% matched pixel-for-pixel.

Across two wide probes, navigation-to-scene-ready ranged from 3.42–3.62 s before and 3.03–3.60 s after. The browser's resource timing showed a wide asset request window of 0.24–0.26 s before and 0.16–1.70 s after. Wide median animation-frame callback intervals ranged from 96–100 ms before and 83–92 ms after; the 95th percentiles were 2.01–3.51 s and 1.55–3.52 s. The median CPU interval from WebGL clear to last draw submission ranged from 1.4–16.6 ms before and 1.3–20.2 ms after. This CPU interval is separate from GPU completion time. A controlled scroll jump took 145–1,178 ms to its last observed draw before and 96–110 ms after. These timings fluctuate heavily under software rendering. The visual and draw-call results are stronger evidence than the timing ranges.

Across two compact probes, scene-ready timing ranged from 3.83–4.68 s before and 2.13–4.05 s after. Median callback intervals were 58–92 ms before and 92–133 ms after. At the stable 37.5% compact checkpoint, draw calls and triangles fell from 208 / 633,414 to 184 / 598,044. Idle rendering stayed at zero. The compact result does not establish a frame-time improvement.

Post-GC heap grew by about 1.7–1.8 MB from the initial pose to the end of the short workload. The initial sample precedes the first visit to many shader and texture combinations. This indicates retained allocations across the sampled progression and does not establish a long-running memory bound. The experiment did not measure GPU heap or hardware FPS. The 60/30 FPS hardware targets remain unverified.

The browser forced WebGL context loss and confirmed restoration on the same canvas. A cold reduced-motion reload exposed all three HTML chapters and requested no 3D chunk or glTF. Production build and lint completed with existing warnings. All 37 original asset checksums matched the inspection manifest.

# WEB-CP03 browser validation

Open `/?lcg01-viewer=1` on the Vite development server to inspect LCG01. The viewer offers play, pause, restart, frame and time inputs, bidirectional scrubbing, clip details and a choice between the animated camera and its fixed frame-1 view. The glTF supplies one authored camera. Selecting a clip shows its tracks and allows seeking to its first key while the complete animation remains synchronized.

## Verified in Chrome

- The browser received HTTP 200 for the glTF, its external buffer, all 33 JPEGs and the signal sidecar. The original export files still match the WEB-CP01 checksums. The loader runs with Draco and Meshopt disabled. The scene uses no KTX2 textures.
- The development viewer played from frame 1 through frame 990 (33.000 s). Pause held the playhead. Restart returned to frame 1, forward and reverse seeks changed the selected frame, and the inspector switched between both camera views.
- One canvas filled the stage at the desktop and emulated 390 × 844 compact widths. The camera view and active chapter remained available after resizing. Reduced motion displayed all three content chapters and the poster without a canvas.
- The loading poster uses the earliest standalone still from the matching Blender render set, frame 360. The poster is separate from the preserved glTF export.
- Production build and lint ran successfully. The viewer text and entry chunk were absent from production assets. Lint reported three existing warnings. Vite reported the existing large-chunk warning. Browser logs contained a favicon 404 and a Three.js Clock deprecation warning. There were no failed LCG01 package requests or shader compile errors in this run.

| Browser capture | Authoring time | Draw calls | Triangles |
| --- | ---: | ---: | ---: |
| [Scene 01, frame 300](screenshots/scene-01-frame-0300.jpg) | 10.000 s | 97 | 502,470 |
| [Scene 02, frame 495](screenshots/scene-02-frame-0495.jpg) | 16.500 s | 209 | 633,426 |
| [Scene 03, frame 830](screenshots/scene-03-frame-0830.jpg) | 27.667 s | 71 | 65,732 |
| [Compact Scene 02, frame 495](screenshots/compact-scene-02-frame-0495.jpg) | 16.500 s | 307 | 705,174 |

## Visual findings

The representative frames showed the authored camera movement, board transitions, processor interiors, materials and electrical traces with no visible missing textures. Scene 02's desktop copy was moved to the right after the first capture showed it covering the motherboard. At compact widths the authored wide composition makes the Scene 02 board small and dark; it still needs a responsive framing and contrast review.

The web scene uses an approximation for lighting and reflections. Blender depth of field and compositor effects are absent from the export, so visual parity remains unverified. Chrome used software WebGL for this run. The draw counts describe the sampled frames, with no hardware frame-rate conclusions.

# Cinematic guidelines

- Motion: smooth, deliberate camera moves at 30 fps, with no gratuitous rotation. Every move reveals something narrative.
- Continuity: each component and scene ends in an `exit_state.json` that the next one's `entry_state.json` reproduces. Transitions record the full camera, light, material, signal and device state.
- Camera: author real Blender cameras (`CAM_*`), with focal length and focus distance recorded. Depth of field and motion blur are set per shot and validated at P04 and P06.
- Light: the global lighting rig lives in the master workstation. Shots add local lights (`LGT_*`) instead of changing global ones.
- Effects (signal pulses, circuit glow) come from the shared FX assets (FX-001..007), not one-off duplicates.
- Text is never baked into renders. Website copy stays semantic HTML over the video (`AGENTS.md`).
- Process: keyframe stills (P04) before animation (P05) before final (P06). Use reduced frame sampling for early motion checks.

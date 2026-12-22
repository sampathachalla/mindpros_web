---
name: 3dhskill
description: Build or improve any 3D asset so it matches its reference and has a cinematic, real-product finish, using Sculta (Rust) for hard shapes and Blender for assembly, materials, light and renders. Use it whenever the user wants to create, rebuild, refine or detail a 3D model of any kind (device, computer part, screen, keyboard, mouse, furniture, room, prop, product or full scene), match a picture, or look premium, realistic or cinematic, or says a render looks fake, plain, cheap or different from the reference, even if they do not name a tool.
---

# 3dhskill: build 3D assets that match the reference and look real

Proportions come first. Good light and materials on wrong proportions never look right, and fixing the shape later means redoing both. So the order below matters more than any single trick.

If the project has its own rules (`CLAUDE.md` or similar), follow them first: base files, versions, checkpoints, approvals, branding, render limits and folders. This skill adds the how.

## Before you start

Find out, from the files if possible:

- **Reference:** which pictures count, and which one wins if they disagree. If there is none, ask for one, or prepare an image prompt if the project works that way.
- **Real size:** the maker's figures or a known standard. Never invent a dimension; mark an estimate as an estimate.
- **Where it will be seen:** how close, from which cameras, still or moving. This decides how much detail is worth making.
- **What must not change:** position, root object, names, anchors, approved items.
- **What moves, opens, lights up or hides later:** those must be separate parts.

Then pick the depth of work:

| Asset | Put most effort into |
|---|---|
| Hard product (computer, speaker, lamp, dock) | Outline, panel gaps, edges, ports, inside parts if visible |
| Many repeated parts (keyboard, rack, vents) | One perfect part, exact spacing, small variation, real instances |
| Screens | Bezel thickness, glass reflection, artwork at the real resolution |
| Smooth or soft forms (mouse, chair, cable, cloth) | Clean curvature and seams; model these in Blender, not Sculta |
| Furniture and rooms | Scale, edge thickness, contact with the floor, surface texture, light falloff |
| Full scene | Camera and layout first, then every visible item to the same level |

## Order of work

1. **Match the camera.** Read the pixels of 8 or more points with known real positions and run `scripts/camera_solve.py`. Without the same camera you cannot tell a wrong shape from a different viewpoint. With only soft shapes, use the desk, floor, a box edge or a nearby hard item. If no solve is possible, match by eye with an overlay and say so.
2. **Measure and list.** For each part: reference, current, cause (shape, camera or light), fix. If the picture and the real size disagree, keep the real size and tell the user.
3. **Shape and position.** Outline first, then big parts, then small ones. Check with an overlay before adding detail.
4. **Detail.** See "What makes it look real".
5. **Materials, then light.** Judge them only in a render, next to the reference.
6. **Compare again.** Overlay, close-up crops, measured offsets. Fix the biggest gap first, about three rounds at most, then list what is left and why.
7. **Show and ask.** One picture: reference, previous, current. Approval is the user's, for each asset.

Compare zoomed crops early, one part at a time. A part can look fine in the full picture and clearly wrong in a crop.

With no reference picture, skip step 1, use real products and standard sizes for step 2, and show the user the plain shape before adding detail.

## Which tool does what

| Job | Tool |
|---|---|
| New hard shapes: shells, brackets, vents, slots, keycaps, stands, connectors | **Sculta** (`.sculta` script to `.glb`) |
| Repair, simplify, unwrap or prepare a mesh | **Hullyeah**, only if needed |
| Quick look at a GLB | **Jolteon** (CPU) or Sculta's own `--render` |
| Real mechanisms with several joints | **BoneDry**; simple moves are Blender keyframes |
| Smooth or soft forms, cables, text, glass, assembly, materials, light, cameras, renders, checks | **Blender Python**, headless |
| Flat artwork such as screens, labels, decals | **Python with Pillow**, each layer saved separately |

Use Sculta when a shape has cut-outs, steps or repeated features. Use Blender for thin plates that follow a measured outline, curves, and anything that depends on other parts in the scene. Use only the tools the asset needs, and say which one before each stage. If a tool is not installed, say so and use Blender.

Read `references/sculta.md` before writing a `.sculta` file, and `references/blender.md` before materials, glass or light.

## How the two fit together

1. Write the part in Sculta in millimetres, in the asset's own space, one named part per material.
2. Export the GLB and check that every part reports `WT=ok` (watertight).
3. Import it in a Blender build script, add a small bevel, drop imported materials, assign project materials by part name.
4. Keep one build script per asset that starts from a fixed base `.blend` and saves a new version. Never overwrite a version. Rebuilding from a script makes each correction cheap and repeatable.
5. Put values you may tune (size, position, colour, strength) in one place, so a correction is one number.

## What makes it look real

- **Thickness:** every plate has an edge, a small bevel and a gap to its neighbour.
- **Layers:** a light has a housing, diffuser and core; a screen has a frame, glass and picture; a key has a cap, a gap and a plate.
- **Connections:** cables with a plug at one end and an opening at the other, brackets, screws, hinges, feet that touch the surface.
- **Small print and a small mark**, in the user's own branding. Never copy another brand's logo or name.
- **Variation:** tiny differences between repeated parts, slight roughness changes, no perfect copies.
- **No filler.** If a part has no purpose, leave it out.

## Checks before saying it is done

Run through Blender in the background; they are quick and can run beside one render:

```
blender -b --factory-startup -P scripts/camera_solve.py -- --points points.json --out cam.json
python  scripts/compare.py --ref REF.png --render NEW.png --previous OLD.png --out DIR --region 'name=x0,y0,x1,y1'
blender -b FILE.blend --factory-startup -P scripts/overlap_check.py -- --root ROOT_OBJECT --only 'part,other'
blender -b FILE.blend --factory-startup -P scripts/render_region.py -- --camera CAM --root ROOT_OBJECT --region 'x0,y0,x1,y1' --out crop.png
```

Keep the quotes around comma lists (PowerShell splits them otherwise). Each script explains its inputs at the top.

- **Overlaps:** judge each pair. Bonded layers and plugs in sockets are fine; two panes or shells cutting into each other are not.
- **Project validator:** run it if there is one. If a wanted change breaks a check, show the user; do not loosen the check.
- **Protected things** did not move: root object, main camera, other assets.
- **Scene view:** look at the asset in the main camera too, not only close up.
- **Look at the picture yourself** before you describe it.
- **Report honestly:** offsets, remaining differences, what was not checked. No invented similarity percentage.

If something odd shows in a render, find the cause before fixing it: hide the glass, then ray-cast from the camera through those pixels to get the object name.

## Cinematic finish

Raise every visible item to the same level first; one detailed item makes plain neighbours look worse. Then finish the scene: a clear main subject, few and deliberate lights, deep blacks, depth of field, slight glow, slow camera movement, and high-quality final frames only after approval.

## Learn from each asset

When a new asset teaches something that would help the next one, tell the user and offer to add it to the matching reference file, as a short general rule with its reason.

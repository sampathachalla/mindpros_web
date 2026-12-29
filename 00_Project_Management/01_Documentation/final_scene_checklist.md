# Final scene checklist

The one checklist for every scene of the MindPROS website: the desk and LCG01 to LCG09. It brings a scene to a photorealistic, cinematic finish **before** its final render.
It replaces the earlier scene checklist, the owner's list of 95 techniques and `cinematic-checklist.md` (combined on 2026-12-27, every check written once).

**The goal:** pictures that look like professional product photography, with the MindPROS identity, the approved arrangement and the story unchanged.

**Check → Fix → 10 test pictures → Look → 10 other test pictures → Watch it move → Owner approves → Final render**

This file holds the list and the method. The marks of a scene stand in its own record, `Scene_Checks/<ID>.md` (the desk: `Scene_Checks/DESK.md`).

### Marks

| Mark | Meaning |
|---|---|
| `PASS` | Was already right, and was looked at |
| `FIXED` | Was corrected, and the new picture was looked at |
| `PENDING` | Still to do, or not checked yet; write the reason behind it |
| `FAILED` | Was tried, but the picture is still wrong |
| `N/A` | This scene does not need it |

**Never mark anything as done without looking at a picture of it.** Only the owner approves.
Six LCG07 records from 2026-12-26 still use the older list of 77 techniques: `Good` = `PASS`, `Fix` or `Not checked` = `PENDING`, `Not needed` = `N/A`.

### What to avoid

- Plastic-looking materials
- Artificial neon glow
- Floating objects
- Perfectly uniform surfaces
- Flat lighting
- Artificial reflections
- Excessive post-processing
- Unnecessary redesign
- Unmotivated lighting
- Obvious CGI appearance

## The method

Written with the owner on 2026-12-26. One scene at a time; the next scene starts when this one is done.

1. **Check.** Go through the 82 checks in order and mark each one in the scene's record. Under 11, use only the devices that are in the picture.
2. **Fix.** Collect everything that is wrong and correct it in Blender. Keep what is already right. Numbers in this file are starting values; adjust them to the scene. Save a **new version** of the file; never overwrite an older one.
3. **Set A: 10 random pictures.** Take one random picture from each tenth of the scene, so they are spread from start to end. Always add the first and last picture and one picture of every fix. Write the picture numbers down. Small test quality.
4. **Look.** Compare Set A with the list: is every fix done, and is anything new wrong?
5. **If something is wrong:** fix it, save a new version and make **exactly the same pictures** again (same numbers, camera, size and quality). Repeat until Set A is clean.
6. **When Set A is clean, Set B: 10 new random pictures**, chosen the same way, none of them from Set A. If Set B shows a mistake, fix it and make both Set B and Set A again, because a fix can break something else.
7. **Movement.** Play the whole scene forwards and backwards, in Blender or on the website, on computer and phone size. Single pictures cannot show jumps, popping or bad timing.
8. **Done** when Set A and Set B are clean, the movement is right, nothing is `FAILED`, and the owner says yes. `PENDING` is only allowed for what needs full-quality pictures (gates 3 and 4). Then the next scene starts.

**Rounds:** one round is one fix plus its new pictures. Plan 3 rounds, 5 at most. If it is still not right after round 5, stop and show the owner what is left and the choices; the scene is not passed by itself.

**Shared parts:** when a fix changes a part, material or light setup that other scenes also use, note those scenes and make at least one picture of each again, even if they were already done.

**What is rendered while refining:** only Set A, Set B and the pictures of the fixes, in small test quality. No whole-scene render. Full-quality pictures, the flicker test, the website with the new look and the final render come later, for all scenes together, on the owner's word.

**Time to expect:** about 25 to 40 minutes per scene (estimate of 2026-12-26). Write the real time in the scene's record.

**Order that saves time:** fix shared parts first (motherboard, memory, fans, graphics card, pump), because one fix improves many scenes. Refine 3 or 4 scenes, then show them to the owner in one before and after PDF.

### Working with several Claude chats

1. **Take a scene.** One chat per scene, and one chat per LCG where possible. Start its record:
   `python F:\mindpros\09_Automation\01_Project\scene_check.py P01-C06_S01 "Engagement process" 240 "name of this chat"`
   (scene ID, name, number of pictures in the scene, chat). It makes `Scene_Checks/<ID>.md` with the 82 checks and the picture numbers for Set A and Set B.
2. **If it says `TAKEN`,** another chat has that scene. Do not touch it; take another one. Only the owner can hand a scene over.
3. **Write only in your own scene record.** Marks, rounds, versions and picture numbers go there. In this file, change only your scene's row in the gate table and add one log line; read the file again just before you write.
4. **One render at a time on this PC.** Before rendering, look for a running `blender.exe` with ` -b ` in its command line. If there is one, wait. Never stop another chat's render.
5. **Shared parts belong to nobody.** Before changing one, look in all records in `Scene_Checks` for the same part under "Shared parts changed". Save it as a new version, write it in your record with the scenes that use it, and tell the owner. Never overwrite a version.
6. **The look is the same everywhere:** the checks are shared; colours, parts and message stay those of each LCG. For LCG01 and LCG02 the test setup is `07_LCG_Production\LCG02_Operational_Engine\_Group\03_Assembly\Scripts\look_test_v002.py` (its first lines explain how to run it; it changes no files). The owner agreed to the look of v001; v002 adds six fixes and waits for the owner's answer.
7. **When you stop,** set the status in your record: `WORKING`, `WAITING FOR OWNER`, `READY FOR FINAL TESTS` or `PAUSED` with the next step, so another chat can continue.
8. **Approval is only the owner's.** Never write "approved" because the pictures are clean.
9. **This folder is the original:** `F:\mindpros\00_Project_Management\01_Documentation`. The copy in the repository follows; do not edit the copy by itself.

## The checklist: 82 checks

### 1. Keep what is right

- [ ] 1. Approved composition, positions, camera path and timing are unchanged
- [ ] 2. Branding is right: MindPROS name, letters and brand colours
- [ ] 3. The dark, premium mood is kept and matches the neighbouring scenes
- [ ] 4. Screen content and its animations still work

### 2. Shape and size

- [ ] 5. **Real-world scale:** sizes come from the maker or a standard, estimates are marked, and all objects fit each other
- [ ] 6. **Beveled edges and chamfers:** every visible edge has a small bevel that catches light; nothing is razor-sharp
- [ ] 7. **Thickness and gaps:** parts have thickness and a real gap to their neighbour
- [ ] 8. **Making details:** seams, screws, joints, ports and mounts where the real product has them
- [ ] 9. **Clean mesh:** good topology, correct normals, smooth shading, no faults
- [ ] 10. **UV unwrapping:** no stretched texture, and textures have their real scale
- [ ] 11. **Cables:** real thickness, natural curves, plugged in at both ends

### 3. Materials

- [ ] 12. **Physically based materials:** metal, plastic, glass, rubber and circuit board are easy to tell apart
- [ ] 13. **Base colour:** accurate, never pure black or pure white
- [ ] 14. **Roughness:** varies slightly across each large surface
- [ ] 15. **Metalness:** metal parts are fully metallic, other parts are not
- [ ] 16. **Fresnel reflections:** surfaces reflect more at a flat angle
- [ ] 17. **Glass:** thickness, refraction and a visible edge
- [ ] 18. **Lit parts:** a housing, a diffuser and a brighter core, not one flat colour
- [ ] 19. **Fine surface detail:** noise, bump or normal map in close shots
- [ ] 20. **Micro-scratches and imperfections:** only just visible, never too much

### 4. Light

- [ ] 21. **Three-point lighting:** one clear soft main light, a weaker fill from the other side
- [ ] 22. **Rim light:** separates the subject from the background
- [ ] 23. **HDRI and large softboxes:** metal and glass have something to reflect
- [ ] 24. **Global illumination:** bounced light fills the scene and falls off naturally
- [ ] 25. **Believable sources:** every light has a reason, and warm and cool light differ slightly
- [ ] 26. **Light between objects:** neighbours pick up each other's light, colour and reflections
- [ ] 27. **The important part is the brightest;** dark areas still show some shape
- [ ] 28. **Reflections** look real and do not hide text or displays

### 5. Shadows and contact

- [ ] 29. **Contact shadows:** every object sits on, or belongs to, something
- [ ] 30. **Soft shadows** that all follow the light, with natural gradients
- [ ] 31. Nothing floats or cuts through another part; plugs sit in their sockets

### 6. Camera

- [ ] 32. **Composition:** one clear subject, rule of thirds, calm empty space for the text
- [ ] 33. **Focal length:** natural, about 50 to 100 mm for parts, wider only for the whole desk; no distortion
- [ ] 34. **Depth of field:** shallow, focus on the subject; everything important or clickable stays sharp
- [ ] 35. The subject is not cut off by accident
- [ ] 36. The subject is large enough on a phone
- [ ] 37. **Macro shots:** materials and shapes still look real from very close
- [ ] 38. **Camera moves** used where the story needs them: dolly, orbit, tracking, fly-through, parallax, rack focus

### 7. Movement

- [ ] 39. **Slow start and slow stop;** one main move at a time
- [ ] 40. **Mechanical movement:** parts move the way the real part would, small parts follow naturally
- [ ] 41. **Story animation** where needed: exploded view, assembly, light or signal running, colour or material change, pixels, procedural (Geometry Nodes)
- [ ] 42. **Joins:** first and last pictures match the neighbouring scenes, with no cut in the camera
- [ ] 43. **Loops** (fans, lights) have no visible jump
- [ ] 44. **Backwards** looks as good as forwards
- [ ] 45. **Steady pictures:** light, shadows, reflections and textures do not flicker
- [ ] 46. Nothing cuts through anything while it moves or in close shots

### 8. Render

- [ ] 47. **Cycles path tracing with OptiX** on the graphics card
- [ ] 48. **Adaptive sampling and denoising,** without grain or smeared detail
- [ ] 49. **Samples:** small tests 32 to 64, final 128 to 256 (128 is used so far)
- [ ] 50. **Light bounces:** 12 in total, 4 diffuse, 6 glossy, 12 transmission
- [ ] 51. **High dynamic range with AgX colours,** the same setting as the neighbouring scenes
- [ ] 52. **Final size:** computer 1920 x 1080; phone size is decided before the final phone render
- [ ] 53. **Fits the RTX 4050 (6 GB):** linked copies, sensible textures, subdivision and shaders; memory use is watched
- [ ] 54. **Time per picture** is reasonable for the quality

### 9. Finish

- [ ] 55. **Bloom:** slight glow on lit parts only, no neon look
- [ ] 56. **Bright areas keep their detail:** nothing is burnt out
- [ ] 57. **Dark areas keep their detail:** nothing is crushed to black
- [ ] 58. **Colour grading, exposure and contrast:** natural and controlled

### 10. Website

- [ ] 59. **Scroll animation:** picture and camera follow the scroll smoothly in both directions, on computer and phone
- [ ] 60. **Text** is readable over every picture, and screens are readable
- [ ] 61. **Navigation:** dots, chapter list, buttons and clickable objects go to the right place
- [ ] 62. **Hover effects** are small and helpful
- [ ] 63. **Loading:** the first picture appears fast, the rest load in the background, files are small
- [ ] 64. **Reduced motion** shows still pictures
- [ ] 65. Everything still works after the new pictures are in

### 11. Devices and room: only those in the picture

- [ ] 66. **Desk:** fine directional grain, varied roughness, beveled edge, faint reflections and scratches
- [ ] 67. **Desk mat:** woven fabric, stitched edge, real thickness, clearly less shiny than the desk
- [ ] 68. **PC glass:** real tempered glass (thickness, IOR about 1.50, slight roughness, Fresnel), reflects the room, faint fingerprints
- [ ] 69. **PC body and inside:** hardware is easy to see; good metal, fan blades, vents and braided cables; touchscreen glass; shadow under the case
- [ ] 70. **PC lights:** soft RGB that bounces inside the case and spills slightly onto the desk and devices, no neon
- [ ] 71. **Monitors:** anti-glare glass with soft reflections, deep blacks, real frame and bezel, detailed arms with shadows
- [ ] 72. **Monitors switched on:** content in correct perspective; its light and colour reach the keyboard, mat and nearby objects
- [ ] 73. **Keyboard:** rounded keycaps with fine plastic grain, clear letters, even gaps with shadows, aluminium body, light from its neighbours
- [ ] 74. **Mouse:** smooth curves, plastic grain, rubber grip, separate buttons, detailed wheel, seams, faint wear, contact shadow
- [ ] 75. **Codex Micro:** detailed keys and switches, translucent body with soft light inside, fine texture, USB-C cable, light on the mat
- [ ] 76. **DGX Spark:** brushed metal with a directional shine, detailed grille, fine machining marks, beveled edges, ports, contact shadow
- [ ] 77. **Router:** matte white plastic with fine texture, thickness, seams, a real stand, curved cable, never flat or burnt out
- [ ] 78. **Webcam:** layered lens with real reflections and coating colours, metal and plastic easy to tell apart, real mount, contact shadow
- [ ] 79. **Wall:** textured panels with thickness, bevels, shadows between them, slight variation, natural light falloff, depth behind the desk
- [ ] 80. **Wall logo:** solid letters with thickness, bevels and shadows, a gap to the wall, soft light on the wall, fully readable

### 12. Final look

- [ ] 81. An old and a new picture from the same camera were compared
- [ ] 82. Every object in the picture was looked at on its own, close up

### 13. Only when the shot needs it

Give these one quick look. Leave out what the shot does not need.

| Use | When |
|---|---|
| Anisotropy | Brushed or turned metal in close-up (processor lid, pump ring, fan hubs, DGX Spark) |
| Clearcoat | Painted or lacquered covers |
| Subsurface scattering | Thick, soft, lit plastic (Codex Micro body) |
| 2K to 4K textures, displacement | A surface fills most of the picture |
| Ambient occlusion map | Small gaps still look flat with the normal light |
| Dust, fingerprints, smudges | Very close shots, barely visible |
| Volumetric light or fog | Only to show depth; never as decoration |
| Bokeh, low-angle hero shot | One strong close-up or hero picture |
| Speed ramping | The story needs one fast moment |
| Particles, physics, moving refraction | Only if the story needs them |
| Vignette, sharpening, film grain, lens faults | Very slight, at the very end, or not at all |
| Motion blur | Normally **off**: the visitor can stop on any picture, and a blurred still looks like a fault |

## The 5 gates before the final render

Goal: render the full quality only once. A scene passes the gates in order. If one fails, fix it and repeat that gate, not the whole scene.

| Gate | Test | Catches | Passed when |
|---|---|---|---|
| 1. Look | Set A and Set B, 10 random small pictures each (see the method above) | Wrong light, plastic materials | Both sets are clean and the owner likes the before and after pictures |
| 2. Movement | Quick test pictures of the whole scene on the website, computer and phone | Jumps, wrong camera, text over the subject | The owner has scrolled through it both ways |
| 3. Real quality | 3 full-quality pictures: start, middle, end | Problems too small for the trials | Nothing left to fix at full size |
| 4. Flicker | About 10 full-quality pictures in a row | Grain or flicker between pictures | The pictures play cleanly; time and disk space per picture are noted |
| 5. Lock | The owner approves; the file version is frozen | Changes by accident | Date and file version are in the table below |

### Final render rules
- [ ] All scenes that meet each other have passed gate 5, so the joins match
- [ ] Each group of lights is saved separately (light groups), so strength and colour can still change without a new render. Test this at gate 4 first
- [ ] Enough free disk space, worked out from gate 4
- [ ] Scene by scene; finished pictures are kept, so a stopped render continues where it was
- [ ] No other render at the same time
- [ ] The owner looks at each finished scene before it goes on the website

**After the final render:** light strength, light colour, glow and contrast can change without rendering. A moved light, or a changed material, shape or camera, means rendering that scene again.

### Gate progress
Write the date when a gate is passed. Only the owner passes gates 1, 2 and 5.

| No. | Scene | 1 Look | 2 Movement | 3 Real quality | 4 Flicker | 5 Locked (file version) |
|---|---|---|---|---|---|---|
| 08 | Engagement process (model scene, first) | 2026-12-26 | | | | |
| 07 | Engagement model | 2026-12-26 | | | | |
| 10 | Working relationship | 2026-12-26 | | | | |
| 09 | Client delivery | 2026-12-26 | | | | |
| 06 | Connected delivery | 2026-12-26 | | | | |
| 05 | Operating philosophy | 2026-12-26 | | | | |
| 04 | Company introduction | | | | | |
| 03 | Hero | | | | | |
| 00 | Desk | 2026-12-27 (master v054) | | | | |
| 01 | Into the PC | | | | | |
| 02 | PC overview | | | | | |
| 11 | PC exit | | | | | |
| 12-13 | Across the desk, Codex Micro | | | | | |

## Results and fix list

### First check, 2026-12-26

**Marks in this table:** `OK` good enough for the final render · `FIX` should be better · `WEAK` fix this first · `?` not checked yet

**How it was checked:** 2 to 4 pictures of each scene on the website (computer), one phone picture for each of the 8 chapters and for the exit, and the settings in the Blender files.
**Not checked:** real sizes, mesh and UV quality, every picture in between, and scrolling on a real phone. Movement and website results come from the check on 2026-12-24.

| No. | Scene | 1 Shape | 2 Material | 3 Light | 4 Camera | 5 Movement | 6 Render | 7 Finish | 8 Website | Owner approved |
|---|---|---|---|---|---|---|---|---|---|---|
| 00 | Desk | OK | OK | FIX | FIX | OK | OK | OK | OK | |
| 01 | Into the PC | OK | FIX | OK | OK | OK | OK | FIX | OK | |
| 02 | PC overview | OK | FIX | OK | OK | OK | FIX | FIX | OK | |
| 03 | Hero | OK | OK | OK | OK | OK | FIX (phone) | OK | OK | |
| 04 | Company introduction | OK | OK | FIX | FIX | OK | FIX (phone) | OK | OK | |
| 05 | Operating philosophy | OK | FIX | FIX | OK | OK | FIX (phone) | FIX | OK | |
| 06 | Connected delivery | OK | FIX | FIX | FIX | OK | FIX (phone) | OK | OK | |
| 07 | Engagement model | FIX | WEAK | WEAK | FIX | OK | FIX (phone) | FIX | OK | |
| 08 | Engagement process | FIX | WEAK | WEAK | FIX | OK | FIX | FIX | OK | |
| 09 | Client delivery | ? | FIX | WEAK | FIX | OK | FIX | FIX | OK | |
| 10 | Working relationship | OK | FIX | WEAK | FIX | OK | FIX | FIX | OK | |
| 11 | PC exit | OK | FIX | OK | OK | OK | FIX | FIX | OK | |
| 12-13 | Across the desk, Codex Micro | OK | OK | FIX | OK | OK | FIX | OK | OK | |

`FIX` under Render for scenes 02 and 08 to 13 means that both computer and phone pictures are still quick test quality.

### Problems found in several scenes

| Problem | Scenes | Fix |
|---|---|---|
| Lit strips are one flat white or blue shape | 01, 02, 05, 07, 10, 11 | Diffuser with a brighter core and softer ends; lower strength |
| No brushed-metal reflection: anisotropy is not used in any scene file | 03 to 09 | Add it to the processor lid, pump ring and fan hubs |
| Subject floats in pure black | 08, 09 | Faint dark ground or background gradient, soft contact shadow, rim light |
| Large covers look like plain grey plastic | 06, 07, 08, 09, 10 | Slight roughness variation and a long soft reflection |
| Subject is small on the phone, with much empty black | 06, 07, 08, 09 | Move the phone camera closer; keep only the space the text needs |

### Fix list by scene

**00 Desk** (first check; the desk was improved and its look approved on 2026-12-27, see `Scene_Checks/DESK.md`)**:** the desk front and wall are evenly dark, so add a little more light shape around the keyboard and monitors. The desk camera has no depth of field; try a very slight one.

**01 and 02 Into the PC, overview:** memory light bars are flat white and the brightest thing in the picture. Lower them so the pump and markers lead.

**03 Hero:** the strongest scene; use it as the standard for the others. Try anisotropy on the processor lid.

**04 Company introduction:** in the opened view, the layers are small and the thin ones are hard to read. Add an edge light to each layer and bring the camera slightly closer.

**05 Operating philosophy:** at the end a white reflection covers the pump display. Move that light. Memory bars are flat blue.

**06 Connected delivery:** the graphics card covers much of the board and its long top is plain grey. Add a soft reflection along it. The outline around the board looks drawn on; make it thinner and let it light the board edge.

**07 Engagement model:** the board and the background parts are almost black. Add a rim light along the board edge and a soft light across the memory. The slot and its grey clips look blocky in close-up; add bevels and finer detail.

**08 Engagement process:** the weakest scene. The pump, radiator and hoses float in black with little light shape. Give it the same studio light as the Hero, a dark ground, a real hose surface (woven or rubber, with fittings at both ends) and finer radiator fins.

**09 Client delivery:** the fan hubs are nearly white at the end, so lower that light. Orange shapes under the fans in the opened view are distracting; check whether they are the motor coils and tone them down. Shape needs a separate close check. The scene file has no depth of field.

**10 Working relationship:** the start is too dark, and the plug is cut off at the top in the checked picture. Light the plug and its socket clearly, because that connection is the story.

**11 PC exit:** same memory bars as scene 02.

**12-13 Across the desk, Codex Micro:** good end picture. The light on the desk behind it is greyish; make it slightly darker so the green edge stands out.

### Suggested order of work

1. **08 Engagement process**
2. **07 Engagement model**
3. **10 Working relationship**
4. **09 Client delivery**
5. Memory light bars, once, for 01, 02, 05, 07, 10 and 11
6. **06 Connected delivery**
7. **05** and **04**
8. **00 Desk** and **12-13**
9. **03 Hero**, small improvements only

Scenes 00, 01 and 03 to 07 already have full-quality computer pictures. Changing their light or material means rendering them again, so all changes to one scene are collected first and rendered once.

## Log

| Date | Scene | Change | Result |
|---|---|---|---|
| 2026-12-26 | All | First check with this list | Table above; nothing changed yet |
| 2026-12-26 | 05 to 10 | Look trial: 11 before and after pictures (look_test_v001.py) | Owner: "i agree to the look". Gate 1 passed for the look shown; six small points left (hoses, two name prints, memory light, slot clips, fan frames) go to look_test_v002.py |
| 2026-12-26 | 05 to 10 | The six small points fixed in test pictures (look_test_v002.py), 11 pictures remade | Sent to the owner in a PDF; waiting for the owner's answer. Blender files and website unchanged |
| 2026-12-26 | All | Method per scene written down with the owner: check 77, fix, 10 random pictures, same 10 again, then 10 new ones, 3 to 5 rounds | Starts with Engagement process. Its look was agreed before this method, so it still needs Set A and Set B |
| 2026-12-26 | All | Rules for several chats, scene records (scene_check.py), only small picture sets while refining | No scene taken yet |
| 2026-12-26 | LCG07, 6 scenes | First check of the government film (Set A from film v001, 77 techniques per scene), results in Scene_Checks | Mistakes found in every scene, nothing fixed yet; waits for the owner |
| 2026-12-26 | LCG07, 6 scenes | Mistakes corrected in film07_v002.py and Set A made again, before and after pictures in LCG07 Film/Test/set_a_v002 | 22 of 24 corrected; waits for the owner, then Set B |
| 2026-12-26 | LCG07, 6 scenes | Set B made and checked with film07_v002.py | 2 new mistakes in P05-C03, both corrected; waits for the owner before the full film |
| 2026-12-27 | 00 Desk | Checked against the 249 workstation checks, look improved up to master v054, all 128 desk pictures rendered at 128 samples | Owner approved the look; on the React page as v018. Open points: `PENDING` in `Scene_Checks/DESK.md` |
| 2026-12-27 | 08 | All 240 computer pictures rendered at 1920 x 1080, 128 samples, on the owner's word; on the React page as v005 | The scene's look was not changed: its fixes in the fix list are still open, and making them means rendering again |
| 2026-12-27 | All | `cinematic-checklist.md` combined into this file | One list of 82 checks; every old check has a place in it. The desk's 249 results moved to `Scene_Checks/DESK.md` |

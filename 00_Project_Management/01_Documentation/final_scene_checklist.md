# Final scene checklist

Used to bring every scene to a photorealistic, cinematic finish **before** its final render.
The method is for every scene of LCG01 to LCG09 and the desk. The first-check results further down cover the desk, LCG01 and LCG02 so far.

## How to use it: the method for every scene

Written with the owner on 2026-12-26. One scene at a time; the next scene starts when this one is done.

1. **Check.** Go through the 39 checks (the 8 steps) in order, then mark all 77 main techniques for the scene: `Good`, `Fix`, `Not needed` or `Not checked`. The 18 "only when required" items get one quick look.
2. **Fix.** Collect everything marked `Fix` and correct it in Blender. Save a **new version** of the file; never overwrite an older one.
3. **Set A: 10 random pictures.** Take one random picture from each tenth of the scene, so they are spread from start to end. Always add the first and last picture and one picture of every fix. Write the picture numbers down. Small test quality.
4. **Look.** Compare Set A with the list: is every fix done, and is anything new wrong?
5. **If something is wrong:** fix it, save a new version and make **exactly the same pictures** again (same numbers, camera, size and quality). Repeat until Set A is clean.
6. **When Set A is clean, Set B: 10 new random pictures**, chosen the same way, none of them from Set A. If Set B shows a mistake, fix it and make both Set B and Set A again, because a fix can break something else.
7. **Movement.** Play the whole scene forwards and backwards, in Blender or on the website, on computer and phone size. Single pictures cannot show jumps, popping or bad timing.
8. **Done** when Set A and Set B are clean, the movement is right, no technique is marked `Fix`, and the owner says yes. `Not checked` is only allowed for what needs full-quality pictures (gates 3 and 4). Then the next scene starts.

**Rounds:** one round is one fix plus its new pictures. Plan 3 rounds, 5 at most. If it is still not right after round 5, stop and show the owner what is left and the choices; the scene is not passed by itself.

**Shared parts:** when a fix changes a part, material or light setup that other scenes also use, note those scenes and make at least one picture of each again, even if they were already done.

**What is rendered while refining:** only Set A, Set B and the pictures of the fixes, in small test quality. No whole-scene render. Full-quality pictures, the flicker test, the website with the new look and the final render come later, for all scenes together, on the owner's word.

**Time to expect:** about 25 to 40 minutes per scene (estimate of 2026-12-26). Write the real time in the scene's record.

**Order that saves time:** fix shared parts first (motherboard, memory, fans, graphics card, pump), because one fix improves many scenes. Refine 3 or 4 scenes, then show them to the owner in one before and after PDF.

## Working with several Claude chats

1. **Take a scene.** One chat per scene, and one chat per LCG where possible. Start its record:
   `python F:\mindpros\09_Automation\01_Project\scene_check.py P01-C06_S01 "Engagement process" 240 "name of this chat"`
   (scene ID, name, number of pictures in the scene, chat). It makes `Scene_Checks/<ID>.md` with the 77 techniques and the picture numbers for Set A and Set B.
2. **If it says `TAKEN`,** another chat has that scene. Do not touch it; take another one. Only the owner can hand a scene over.
3. **Write only in your own scene record.** Marks, rounds, versions and picture numbers go there. In this file, change only your scene's row in the gate table and add one log line; read the file again just before you write.
4. **One render at a time on this PC.** Before rendering, look for a running `blender.exe` with ` -b ` in its command line. If there is one, wait. Never stop another chat's render.
5. **Shared parts belong to nobody.** Before changing one, look in all records in `Scene_Checks` for the same part under "Shared parts changed". Save it as a new version, write it in your record with the scenes that use it, and tell the owner. Never overwrite a version.
6. **The look is the same everywhere:** the rules in the 8 steps are shared; colours, parts and message stay those of each LCG. For LCG01 and LCG02 the test setup is `07_LCG_Production\LCG02_Operational_Engine\_Group\03_Assembly\Scripts\look_test_v002.py` (its first lines explain how to run it; it changes no files). The owner agreed to the look of v001; v002 adds six fixes and waits for the owner's answer.
7. **When you stop,** set the status in your record: `WORKING`, `WAITING FOR OWNER`, `READY FOR FINAL TESTS` or `PAUSED` with the next step, so another chat can continue.
8. **Approval is only the owner's.** Never write "approved" because the pictures are clean.
9. **This folder is the original:** `F:\mindpros\00_Project_Management\01_Documentation`. The copy in the repository follows; do not edit the copy by itself.
**Marks in the first-check results table below:** `OK` good enough for the final render · `FIX` should be better · `WEAK` fix this first · `?` not checked yet

## The 8 steps

### 1. Shape and surface
- [ ] Sizes are real, from the maker or a standard (estimates are marked)
- [ ] Every visible edge has a small bevel that catches light
- [ ] Parts have thickness and a gap to their neighbour
- [ ] Nothing floats or cuts through another part; plugs sit in their sockets
- [ ] Clean mesh and UVs: no shading faults or stretched texture
- [ ] Fine surface detail in close shots (noise, bump or normal map, very light scratches)

### 2. Materials
- [ ] Metal, plastic, glass, rubber and circuit board are easy to tell apart
- [ ] Base colour is not pure black or pure white
- [ ] Roughness varies slightly across each large surface
- [ ] Metal parts are fully metallic, other parts are not
- [ ] Glass has thickness, refraction and an edge
- [ ] Lit parts have a housing, a diffuser and a brighter core, not one flat colour

### 3. Light
- [ ] One clear main light, a weak fill and a rim light that separates the subject from the background
- [ ] Large soft lights or an HDRI give metal and glass something to reflect
- [ ] Contact shadows: every object sits on, or belongs to, something
- [ ] Reflections do not hide text or displays
- [ ] The important part is the brightest; dark areas still show some shape

### 4. Camera
- [ ] One clear subject, and calm empty space for the text
- [ ] Natural lens (about 50 to 100 mm for parts; wider only for the whole desk)
- [ ] Shallow depth of field, with the focus on the subject
- [ ] The subject is not cut off by accident
- [ ] The subject is large enough on a phone

### 5. Movement
- [ ] Slow start and slow stop; one main move at a time
- [ ] Parts move the way the real part would
- [ ] Works backwards as well as forwards
- [ ] First and last pictures match the neighbouring scenes
- [ ] Loops (fans, lights) have no visible jump

### 6. Render
- [ ] Cycles with OptiX, adaptive sampling and denoising
- [ ] AgX colours, the same setting as the neighbouring scenes
- [ ] No grain, no flicker, no smeared detail between pictures
- [ ] Final size: computer 1920x1080; phone size is decided before the final phone render

### 7. Finish
- [ ] Slight glow on lit parts only
- [ ] Bright areas keep their detail; dark areas are not crushed
- [ ] Same colour mood as the neighbouring scenes

### 8. Website
- [ ] Smooth scrolling in both directions on computer and phone
- [ ] Text is readable over every picture
- [ ] Dots, chapter list and buttons go to the right place
- [ ] First picture appears fast; the rest load in the background
- [ ] Reduced-motion setting shows still pictures

### Only when the shot needs it
| Use | When |
|---|---|
| Anisotropy | Brushed or turned metal in close-up (processor lid, pump ring, fan hubs) |
| Clearcoat | Painted or lacquered covers |
| Subsurface scattering | Thick, soft, lit plastic (Codex Micro body) |
| 2K to 4K textures, displacement | A surface fills most of the picture |
| Dust, fingerprints | Very close shots, barely visible |
| Fog or light beams | Only to show depth; never as decoration |
| Vignette, sharpening | Very slight, at the very end |
| Particles, physics | Only if the story needs them |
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
| 00 | Desk | | | | | |
| 01 | Into the PC | | | | | |
| 02 | PC overview | | | | | |
| 11 | PC exit | | | | | |
| 12-13 | Across the desk, Codex Micro | | | | | |

## Full technique list from the owner (95 items)

The 8 steps above are the short version for judging a scene. This is the complete list. For each scene, tick what it uses and what looks right.
Not every scene needs every item: one scene needs an exploded view, another a camera orbit. Write "not needed" instead of forcing it in.

### Main techniques (77)

**1. Modeling and surface (9)**

- [ ] Accurate real-world scale
- [ ] Beveled edges and chamfers
- [ ] Clean topology
- [ ] UV unwrapping
- [ ] Procedural noise
- [ ] Normal mapping
- [ ] Bump mapping
- [ ] Micro-scratches
- [ ] Surface imperfections

**2. Photorealistic materials (7)**

- [ ] Physically based rendering (PBR)
- [ ] Base color / albedo map
- [ ] Roughness map
- [ ] Metalness map
- [ ] Fresnel reflections
- [ ] Transmission and refraction
- [ ] Emissive materials

**3. Cinematic lighting (8)**

- [ ] HDRI environment lighting
- [ ] Three-point lighting
- [ ] Large softbox area lights
- [ ] Soft directional shadows
- [ ] Contact shadows
- [ ] Global illumination
- [ ] Rim lighting
- [ ] Ray-traced reflections

**4. Cinematic camera (14)**

- [ ] Cinematic composition
- [ ] Realistic focal lengths
- [ ] Shallow depth of field
- [ ] Rack focus
- [ ] Rule of thirds
- [ ] Negative space
- [ ] Macro detail shots
- [ ] Dolly movement
- [ ] Camera orbit
- [ ] Camera tracking
- [ ] Camera fly-through
- [ ] Parallax
- [ ] Smooth acceleration and deceleration
- [ ] Continuous camera transitions

**5. Animation (14)**

- [ ] Mechanical animation
- [ ] Exploded-view animation
- [ ] Assembly animation
- [ ] Procedural animation
- [ ] Geometry Nodes
- [ ] Secondary motion
- [ ] Light propagation
- [ ] Material animation
- [ ] Electrical signal animation
- [ ] Pixel transformation
- [ ] Seamless transitions
- [ ] Match transitions
- [ ] Seamless ambient loops
- [ ] Reversible scroll animation

**6. Rendering (8)**

- [ ] Path tracing
- [ ] Ray tracing
- [ ] Adaptive sampling
- [ ] GPU OptiX rendering
- [ ] Denoising
- [ ] High dynamic range rendering
- [ ] AgX tone mapping
- [ ] Temporal consistency

**7. Cinematic post-processing (5)**

- [ ] Subtle emissive bloom
- [ ] Cinematic color grading
- [ ] Controlled contrast
- [ ] Highlight preservation
- [ ] Shadow detail preservation

**8. Interactive website animation (12)**

- [ ] Scroll-synchronized animation
- [ ] Reversible playback
- [ ] Scroll-driven camera movement
- [ ] Smooth scrolling
- [ ] Direct component navigation
- [ ] Seamless camera continuity
- [ ] Interactive object selection
- [ ] Hover micro-interactions
- [ ] Responsive composition
- [ ] Progressive asset loading
- [ ] Optimized video delivery
- [ ] Reduced-motion support

### Use only when required (18)

**1. Modeling and surface (3)**

- [ ] High-resolution textures (2K to 4K)
- [ ] Displacement mapping
- [ ] Fingerprints, dust and smudges

**2. Photorealistic materials (4)**

- [ ] Ambient occlusion map
- [ ] Clearcoat
- [ ] Anisotropy
- [ ] Subsurface scattering

**3. Cinematic lighting (2)**

- [ ] Volumetric lighting
- [ ] Volumetric fog

**4. Cinematic camera (4)**

- [ ] Bokeh
- [ ] Low-angle hero shots
- [ ] Motion blur
- [ ] Speed ramping

**5. Animation (3)**

- [ ] Particle simulation
- [ ] Physics-based animation
- [ ] Optical refraction animation

**7. Cinematic post-processing (2)**

- [ ] Subtle vignette
- [ ] Subtle sharpening

## Results: first check, 2026-12-26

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

## Problems found in several scenes

| Problem | Scenes | Fix |
|---|---|---|
| Lit strips are one flat white or blue shape | 01, 02, 05, 07, 10, 11 | Diffuser with a brighter core and softer ends; lower strength |
| No brushed-metal reflection: anisotropy is not used in any scene file | 03 to 09 | Add it to the processor lid, pump ring and fan hubs |
| Subject floats in pure black | 08, 09 | Faint dark ground or background gradient, soft contact shadow, rim light |
| Large covers look like plain grey plastic | 06, 07, 08, 09, 10 | Slight roughness variation and a long soft reflection |
| Subject is small on the phone, with much empty black | 06, 07, 08, 09 | Move the phone camera closer; keep only the space the text needs |

## Fix list by scene

**00 Desk:** the desk front and wall are evenly dark, so add a little more light shape around the keyboard and monitors. The desk camera has no depth of field; try a very slight one.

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

## Suggested order of work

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

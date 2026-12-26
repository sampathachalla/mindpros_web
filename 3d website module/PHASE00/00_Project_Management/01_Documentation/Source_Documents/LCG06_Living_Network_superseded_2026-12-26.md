# LCG06: The Living Network

MindPROS / LCG06 Clients / production guide, written on 2026-12-25 from the owner's scene guide.

A signal enters the desk router, shows the organizations MindPROS supports, and travels on to the government monitor. Visitors scroll through the story or pick a sector and look at its clients.

**Source.** `LCG06_source_2026-12-25/MindPROS_LCG06_Scene_Guide.pdf` (10 pages). Story, scenes, order and copy come from there. Where this file and `F:\mindpros\CLAUDE.md` disagree, `CLAUDE.md` wins. Lines marked **proposal** are not from the owner's guide.

**Owner's instructions, 2026-12-25:** turn the guide into this file, fit it to the project structure and the Rust tools, and use the supplied client logos with transparent backgrounds. Style reference: activetheory.net.

**Status, 2026-12-25.** The owner approved the look of the **client network map** (`_Group/03_Assembly/Film/Stills/review_v004_network_map/`) and asked for it on the React homepage. A draft film of S01, S04 and S04.5 (P06-C01, P06-C02, P06-C04) is built for the Clients section. S00, S02, S03 and S05 are not built. The other look-test pictures (contacts, 100+, shield; `review_v001/`) have no answer from the owner yet. No checkpoint is approved.

## 1. How it is made

**Proposal: a film rendered in Blender and played by scroll, with live web text and logos on top.** LCG01 to LCG04, LCG08 and LCG09 work this way.

| Job | Tool |
|---|---|
| Hard parts: contacts, chips, shield, rings, modules, tiles and their feet | **Sculta** (Rust) |
| Mesh repair or lighter meshes, only when needed | **Hullyeah** (Rust) |
| Quick look at a part, no render | **Jolteon** (Rust, CPU) |
| Rebuilding only what changed | **Goal Planner** (Rust) |
| Jointed mechanisms | **BoneDry** (Rust): not needed, the rings are simple turns and slides |
| Glass fibers, particles, number shapes, assembly, materials, light, cameras, all movement, pictures | **Blender** (`bpy` scripts, Geometry Nodes) |
| Headlines, captions, sector list, logos, client names, buttons | **React HTML** |
| Particles that follow the pointer | one small 2D canvas over the picture |
| Scroll | GSAP ScrollTrigger, Lenis and the shared engines in `app/src/core/` |

- **What we take from the style reference** (**proposal**): one continuous camera journey, deep dark space, light as the guide, scenes that answer the pointer. The site is a reference for feeling only; copy no code, art or text from it. Only its page description could be read here, so the look itself comes from the guide's pictures.
- No live 3D in LCG06, and no new packages.
- No Nano Banana or Flow reference is needed to start: the guide's pictures (pages 1 and 5) are the look reference.
- The approved desk master is linked, never edited or saved over.

## 2. Rules that must not break

1. **One map, one path.** The board, the 43 tiles and the camera path are the same in every scene. The camera glides from district to district and never cuts.
2. **One color per sector, everywhere.** Government blue, Healthcare teal, Financial Services amber, Enterprise violet. The four fibers of the M use the same colors.
3. **Tiles are rendered blank; logos are live images on top.** Some logo files will be replaced. This way, changing a logo never needs a new render.
4. **Every client has one fixed tile.** Its place comes from `logos.json` and `film06.py`. The website places logos only by the exported cameras and corners (`map.json`), never by eye.
5. **The picture stands still while visitors read.** Every sector has a stop with extra scroll distance. The story never leaves a sector, a number or a paragraph by itself.
6. **Logos keep their own colors and proportions.** Never recolor, redraw, stretch or crop a logo, and never bend it into the glass.
7. **The two 100+ figures stay distinct.** Each always shows its own caption. The 43 displayed clients are a selection and never explain the 100+.
8. **No invented client facts.** A selected logo shows the name and the sector, nothing more, until the owner supplies details.
9. **The inside is an interpretation.** Never present the board, fibers or transformations as the real inside of the product, and show no manufacturer's logo. The outside stays the approved router with its MindPROS face.
10. **Every picture can be rendered alone.** Movement depends only on the frame number and a fixed seed, with no simulation. A render can stop and resume, and scrolling back looks exactly like scrolling forward.

## 3. Scene map

The guide gives no times. All lengths are **proposals**, at 30 pictures per second.

| Guide | Project ID | Place | Seconds | Pictures |
|---|---|---|---|---|
| S00 Entering the router | `TR_LCG05_to_LCG06` | port, contacts, board | 5 | 150 |
| S01 Clients introduction | `LCG06_P06-C01_S01` | processor | 6 | 180 |
| S02.1 to S02.4 Company statistics | `LCG06_P02-C03_S01` to `S04` | radio circuitry | 3 + 3 + 3 + 3 | 360 |
| S03.1 to S03.4 Delivery context | `LCG06_P06-C03_S01` to `S04` | switch, shield, modules, junction | 3 + 4 + 3 + 3 | 390 |
| S04.1 Government | `LCG06_P06-C02_S01` + `P06-C04_S01` | blue district | 3.2 | 96 |
| S04.2 Healthcare | `LCG06_P06-C02_S02` + `P06-C04_S02` | teal district | 2.6 | 78 |
| S04.3 Financial Services | `LCG06_P06-C02_S03` + `P06-C04_S03` | amber district | 2.4 | 72 |
| S04.4 Enterprise | `LCG06_P06-C02_S04` + `P06-C04_S04` | violet district | 2.8 | 84 |
| S04.5 Complete client network | `LCG06_P06-C04_S05` | wide view, all 43 | 3.4 | 102 |
| S05 Exit to the government monitor | `TR_LCG06_to_LCG07` | router to left monitor | 5 | 150 |
| **Total to render** | | | **55.4** | **1662** |

**Two components share S04.** P06-C02 owns the sector list and the descriptions. P06-C04 owns the tiles, the logos, "View All Clients" and S04.5. They share one stage and one camera, so each can still be changed on its own.

**The draft clock** (`Film/story.json`, one source for Blender and React): 16.4 s at 15 pictures per second, 246 pictures. It has a shorter S01 (2 s) because S00, S02 and S03 are missing.

| | Intro | Government | Healthcare | Financial Services | Enterprise | All 43 |
|---|---|---|---|---|---|---|
| Signal arrives, s | | 2.4 | 5.2 | 7.6 | 10.1 | 13.4 |
| Stop for reading, s | 1.2 | 4.4 | 7.0 | 9.4 | 12.2 | 15.2 |

**Way through.** Scroll: S00, S01, S02, S03, then Government, Healthcare, Financial Services, Enterprise, S04.5, S05.

## 4. The router

The approved desk router, asset **AST-009**, at the far left of the desk in `MW_P00_Master_v051.blend`. Measured there on 2026-12-25, in millimetres in the desk's own axes (-y towards the viewer, z up).

| Item | Object | Measure |
|---|---|---|
| Body | `AST_009_router_body` | x -834 to -699, y -83 to -11, z 753 to 972 |
| Port in the desk model | `AST_009_router_port` | one simple block about 30 wide and 7 high, on the **back** |
| Markers | `ROUTER_IN`, `GLOBAL_EXIT` | (-799, -44, 773) and (-772, -31, 979) |
| Room behind it | rear of the body to the wall felt at y 548 | about 56 cm |

**The port faces away from the visitor, and network cables run to it from the PC and the DGX Spark.** So the camera goes past the side of the router, turns behind it and follows the light along a cable into the port (section 6, S00). The desk port is too simple for a close-up; the detailed one below replaces it once the camera is near.

### The inside already exists

`03_Asset_Library/06_Peripherals/_Proposed/AST-009_Router/`, version `internals_v002`: 69 parts from Sculta, 269 pairs checked with no overlaps, real scale, an invented layout. Check it before building anything.

| Part in v002 | Use in LCG06 |
|---|---|
| `int_lan_shell`, `int_lan_inserts`, `int_lan_contacts` | S00: port, 16 gold contacts |
| `int_pcb`, board wiring from `router_internals_v002.py`, small parts | board in every scene |
| `int_soc_*`, `int_memory` | S01: processor, needs a finer version for close-ups |
| `int_radio_chips`, `int_radio_amplifiers`, `int_coax*` | S02 |
| `int_eth_switch` and leads | S03.1 |
| `int_radio_shield_frames`, `int_radio_shield_lids` | S03.2: start of the shield |
| **Four** `int_antenna_boards` with copper traces | not used since the network map |
| `int_heatsink`, `int_thermal_pad` | left out: they would hide the processor |

### Two sizes, one move (**proposal**, same method as LCG08)

The real board is only 108 x 143 mm. The network is a **separate set at ten times the size**, lying flat, so the parts can tower above the lens.

- **The join** is in S00 while the camera passes between two gold contacts. One contact fills the picture, and the set starts on a matching picture.
- **Layout:** the guide calls the board conceptual. The processor stands in the centre under the M with the four client districts around it. The other stations (radio, switch, shield, modules, junction) still need a place that does not disturb the approved map.
- **Miniature feel:** shallow focus and small-scale surface marks, as if photographed with a macro lens.

## 5. Quality: the LCG0102 level

Same standard as the approved LCG01 and LCG02 pictures. Reuse `LCG01_Identity/_Group/03_Assembly/Scripts/core_set.py` and the LCG03 film scripts (`kit.py`, `film.py`, `render_all.ps1`, `pack.py`) before writing anything new.

| Item | Setting |
|---|---|
| Final pictures | Cycles OptiX, 1920 x 1080, 128 samples, denoised, 30 fps |
| Phone pictures | own camera, subject in the upper part, 720 x 1080 |
| Website files | WebP, quality 84 |
| Color | AgX, "Medium High Contrast". Strong blue light turns pale in AgX: use a deeper blue at lower strength |
| Light | nearly black room in deep teal-blue; two or three narrow soft strips draw the metal edges; the sector color comes from the signal itself |
| Sector colors (**proposal**, shared by Blender and CSS) | blue #429BFF, teal #35E0C8, amber #FFB35C, violet #A879FF |
| Metal | warm gold contacts and leads, dark brushed chip lids, copper traces |
| Lens | 60 to 90 mm for close-ups; for the map, the approved cameras in `film06.py` |
| Focus | shallow, the described part always sharp |
| Movement | one move at a time, slow start and stop, no shake |
| Text area | dark and calm behind the text, 4.5:1 contrast |

**A shot is good enough when**
- it stands beside an approved LCG0102 picture and beside the guide's pages 1 and 5 without looking plainer;
- the fibers look like glass with light inside, not like neon tubes;
- edges, gaps, leads and contact shadows are visible at full size;
- no part passes through another at start, middle and end (reuse the overlap check in `router_internals_v002.py`);
- there is no flicker in glass or particles, and no jump at a join.

## 6. Scenes

Times are seconds inside each scene. **Hold** means the story waits for the visitor.

### S00 Entering the router · `TR_LCG05_to_LCG06` · 5 s · no text

| Time | Picture |
|---|---|
| 0–2 | From the router, move past its side and turn behind it. The desk stays visible. An electric-blue pulse runs along a network cable |
| 2–3 | Follow the pulse through the plug and between the gold contacts |
| 3–5 | Down to board level until the parts tower above the lens. Follow the copper traces as clear fibers rise above them. End on the processor, already moving |

- **Start:** the last picture of the site's router zoom (`phase00/v011/zoom/router`, frame 30), which shows the front of the router. A click on the desk router then flows straight in.
- **From LCG05:** LCG05 is live 3D on the main monitor and its way out is not built. **Proposal:** cross the desk from the monitor to the same start picture, 1.5 s extra (45 pictures), once LCG05 has its last view.
- **No blackout.** The join hides behind a contact, not behind a fade.

### S01 Clients introduction · P06-C01 · 6 s

| Time | Picture |
|---|---|
| 0–2 | The pulse reaches the processor. Teal, blue, violet and amber particles leave through four clear fibers |
| 2–5 | The fibers lift, twist and weave into a floating M. Heading, then paragraph |
| 5–6 | Slow orbit with the M on the right. **Hold** |

- **Build:** four Blender curves with fixed keys for "flat on the board" and "M"; every fiber is a bundle of thin glass strands with particles traveling along it. Use the same curves again in S04.5 and S05.
- **Pointer:** nearby particles drift towards it. These are canvas particles over the held picture; without a pointer they drift slowly.
- **Way out:** the particles leave the M and lead to the radio circuitry.

### S02 Company statistics · P02-C03 · 12 s

| Scene | Picture |
|---|---|
| **S02.1** 14+ | Particles gather above the radio circuitry. Rings expand while the particles spiral into 14+. Slow push in, then the caption. **Hold** |
| **S02.2** 100+ | The number breaks apart. Nodes on the board light up in turn and send particles up to form 100+. Thin lines keep it tied to the electronics. **Hold** |
| **S02.3** 100+ | The number spreads into a wider field. Distant paths wake, 100+ forms again, and the camera pulls back to the larger board. The caption changes as the shape settles. **Hold** |
| **S02.4** all three | The three numbers stand side by side with their captions. A pulse passes between them. **Hold.** Then three streams flow down into the switch |

- **Build:** one set of particles for the whole scene. Each particle has a fixed place in every formation and a seeded path between them. The number shapes come from the site's Inter font.
- **The numbers are part of the picture.** If a figure changes, S02 must be rendered again. Confirmed by the owner on 2026-12-25.
- HTML carries the same figures and captions for screen readers.

### S03 Delivery context · P06-C03 · 13 s

The heading stays while the three environments change.

| Scene | Picture |
|---|---|
| **S03.1** Public-sector missions, 3 s | A blue signal enters the switch. Three routes light up in turn: federal, state, local. Rise until all three work together. **Hold** |
| **S03.2** Regulated operations, 4 s | A teal signal enters a metal shield, shown in cutaway. Three precision rings line up, a scanning wave crosses the chamber, the signal passes. The shield closes again. **Hold** |
| **S03.3** Scaled technology teams, 3 s | One processing module lights, then its neighbors. Particles run along parallel channels. Pull back until the whole array moves together. **Hold** |
| **S03.4** Industry distribution, 3 s | The three streams meet at one junction and split into four colored routes that run to the four districts. End on the first picture of S04.1 |

- **Build:** in S03.2 the front half of the shield is its own part and slides away; nothing is cut by the camera.
- The signal passes only **after** the rings line up.

### S04.1 to S04.4 The four sectors · P06-C02 + P06-C04

**The client network map** *(owner, 2026-12-25: chosen instead of discs, a spiral or a carousel; look approved the same day)*. The router board is a map with four districts around the processor and the M. Every client is a glass tile on a gold foot, wired to the processor.

| Sector | Color | Clients | Text stands |
|---|---|---|---|
| **Government** | blue | 12 | left |
| **Healthcare** | teal | 4 | left |
| **Financial Services** | amber | 3 | right |
| **Enterprise** | violet | 24 | right |

- **Signal:** it leaves the processor and reaches one district at a time. Its tiles light up and the logos appear. Districts not reached yet stay dark; lit ones stay lit.
- **Tile:** a pale logo area with a strip of glass in the sector color. Most of the real logos are dark blue or black and vanish on dark glass; on the pale area all 43 can be read. The ACI Group, Paradigm Infotech and MacroGenics are the faintest.
- **Logo and name on the tile:** Blender writes the camera of every picture and the corners of every tile (`map.json`). The website computes the perspective from them, so logos sit on the tiles in every picture. In the draft, Alliance Sourcing Network and NewWave Telecom & Technologies have the smallest names, about 10 to 11 px on a 1920 page; "View All Clients" shows every name at normal size.
- **Sector list:** four headings, the open one follows the signal. Choosing another moves the page to its stop. Only one sector is open at a time.

### S04.5 Complete client network · P06-C04 · 3.4 s

The camera pulls back until all four districts and all 43 tiles are in the picture, wired to the M. **Hold.** Visitors can go back to any sector, open "View All Clients" or move on.

### S05 Exit to the government monitor · `TR_LCG06_to_LCG07` · 5 s · no text

| Time | Picture |
|---|---|
| 0–2 | The M dissolves into four streams that run to the edge of the board. The router sends out one expanding wave |
| 2–3 | Follow the wave out through the router's body. The workstation comes back into focus |
| 3–5 | Cross the desk to the left monitor. Its pixels light in sequence |

- **End:** exactly the last picture of the site's left monitor zoom (`phase00/v011/zoom/monitor-left`, frame 30). LCG07 already starts there and makes the move into the pixels itself, so S05 stops at the screen.
- **The screen** must show the same city picture LCG07 uses.
- "Exit router" does not play S05. It returns straight to the desk.

## 7. On-screen text

From the guide. Use word for word.

| Scene | Text |
|---|---|
| S01 | Small line: Clients & operating environments *(from the picture on page 1)* |
| | Trusted across complex operating environments. |
| | MindPROS works with organizations across government, healthcare, financial services, and enterprise — bringing the people, delivery discipline, and systems expertise each engagement requires. |
| | Scroll to explore *(from the picture on page 1)* |
| S02.1 | 14+ / Years Industry Experience |
| S02.2 | 100+ / Active Enterprise Clients |
| S02.3 | 100+ / Organizations Supported |
| S03 | Built for the environment around the work. |
| S03.1 | **Public-sector missions.** Technology staffing, delivery coordination, infrastructure, and contract support for federal, state, and local environments. |
| S03.2 | **Regulated operations.** Engineering and data capabilities for organizations where security, reliability, and careful execution matter. |
| S03.3 | **Scaled technology teams.** Specialized talent and delivery support for financial services, technology, manufacturing, and other complex enterprises. |
| S04 | **Industries We Support.** Different operating environments require different capabilities. We align people, engineering, and program delivery with the work. |
| S04.1 | **Government.** Supporting federal, state, and local public-sector organizations, and the contractors who serve them, with technology staffing, infrastructure, delivery coordination, and contract support. |
| S04.2 | **Healthcare.** Engineering, integration, and data capabilities for regulated environments where security, reliability, and careful execution matter. |
| S04.3 | **Financial Services.** Specialized engineering, technology teams, and data-platform support for complex financial operations and enterprise requirements. |
| S04.4 | **Enterprise.** Cloud infrastructure, modern software, and cross-functional delivery support for technology, manufacturing, and other enterprises. |
| Controls | View All Clients · Exit router |

S03.4 and S04.5 have no public text in the guide. Their explanatory lines are notes for us, not copy.

## 8. Client logos

**Stored in** `07_LCG_Production/LCG06_Clients/P06-C04_Client_Logo_Showcase/03_Local_Assets/Client_Logos/`

- `Originals/`: the owner's 44 PNG files, unchanged. That is 43 clients; Thermo Fisher Scientific has two versions.
- `logos.json`: the **only** list of clients. Name, file, sector, group, order and size of each. React reads its data from here; never type the list a second time. The groups A to D below only give the order now; the map shows a whole sector at once.

| Group | Clients, in order |
|---|---|
| S04.1-A | City of Baltimore, Baltimore City Department of Public Works, Army & Air Force Exchange Service, Orange County Public Schools, Maryland State Highway Administration, CGI Federal |
| S04.1-B | ActioNet, eSimplicity, Leidos, Northrop Grumman, Softrams, TAYS • Technology At Your Service |
| S04.2-A | CareMetx, Catalent Cell & Gene Therapy, MacroGenics, Thermo Fisher Scientific |
| S04.3-A | BBVA, FINRA, American Express |
| S04.4-A | Atos Syntel, Alliance Sourcing Network, BayOne, Camelot, Deloitte, Daimler |
| S04.4-B | DK Consulting, eBay, Infolabs, Kforce, NewWave Telecom & Technologies, Qualitest |
| S04.4-C | Polar IT Services, Peloton Systems, Paradigm Infotech, Pyramid Consulting, PredictEffect, Rezult Group |
| S04.4-D | The Consortium, TEKsystems, The ACI Group, UPS, Verizon, Western Digital |

**What the files showed** (picture: `08_Previews/client_logos_dark_and_light.png`)

- **Always on a pale surface,** also in "View All Clients" and the enlarged view. On dark, many names disappear (ActioNet, BayOne, Verizon, TEKsystems, Leidos, Softrams and others) and rough cut-out edges show.
- **Thermo Fisher:** use the version on red. The white one is invisible on the pale tile; it is kept as the alternate.
- **Most files are small.** In a 200 x 80 px reading space, eleven are smaller than that space: TAYS, BBVA, American Express, Daimler, DK Consulting, eBay, NewWave, Peloton Systems, Pyramid Consulting, Rezult Group and Verizon. Peloton Systems is the worst, at 54 x 24 px. Only four are sharp on high-resolution screens: Orange County Public Schools, Catalent, Thermo Fisher and TEKsystems.
- **Never enlarge a logo beyond its own pixel size.** A small file is shown small, also in the enlarged view, until a better one arrives. SVG is best; otherwise PNG at least 800 px wide. Replacing a file means changing only its file and its entry in `logos.json`.

## 9. Parts to build

Search the libraries first; make each shape once and place linked copies. New Sculta sets go in `_Group/03_Assembly/Sculta/{Scripts,Exports}` in millimetres, one named part per material, all watertight.

| Set | Contents | Tool | Moves by |
|---|---|---|---|
| NET-01 | port close-up from v002, clear network plug, cable end | Sculta; clear plastic in Blender | light only |
| NET-02 | board in close-up quality: traces, vias, small parts, chips with leads | v002 parts, Sculta; traces in Blender | light only |
| NET-03 | processor: brushed lid, gold leads, base | Sculta | none |
| NET-04 | four fibers, M shape, particles | Blender curves and Geometry Nodes | curve keys, seeded paths |
| NET-05 | radio circuitry, rings, communication nodes, number shapes | v002 parts, Sculta; numbers in Blender | rings expand; particles |
| NET-06 | switch with three routes; shield with sliding half and three rings; module and array; junction | Sculta | slide, turn, light |
| NET-07 | *(antenna structures: dropped, replaced by the map)* | | |
| NET-08 | client tile, gold foot, wiring of the four districts | `set06.py`, `film06.py` | light |

## 10. Files

| What | Where |
|---|---|
| Set, parts, light, shared scripts | `07_LCG_Production/LCG06_Clients/_Group/03_Assembly/` |
| Film scripts and finished pictures | `_Group/03_Assembly/Film/{Scripts,Stills,Frames}`, laid out like the LCG03 film |
| Times, cameras, holds, clips | `_Group/03_Assembly/Film/story.json`: one source for Blender and React |
| Places of tiles, cameras | `Film/map_v001.json`, written by `film06.py`. Never place a logo or click area by eye |
| Logos and client list | `P06-C04_Client_Logo_Showcase/03_Local_Assets/Client_Logos/` |
| Scene checkpoints | each component's own folder |
| Transitions | `08_Transitions/01_Sequential/LCG05_to_LCG06` and `LCG06_to_LCG07` |
| Draft film | `Film/Draft/v001/` (1280 x 720, 40 samples), rendered by `Film/Scripts/film06.py`; running it again only makes missing pictures |
| Packing for the site | `Film/Scripts/pack06.py`: pictures to WebP, logos, `story/map.json` and `story/story.json`. Never edit those two by hand |
| React | `app/src/experiences/LCG06-Clients/`, built on branch `phase00` |
| Pictures for the site | draft: `app/public/cinematic/LCG06/_group/draft_v001/`, WebP |
| Logos for the site | `app/public/cinematic/LCG06/P06-C04/v001/logos/`, copied from `Originals/` by `pack06.py` |

The local branch `lcg06` holds no LCG06 work and is behind `phase00`.

## 11. React

- **Place on the site:** the Clients section (`section-5`, `/clients`).
- **Order on the page:** Clients stand before Government (owner, 2026-12-25; done in `App.jsx`). The menu keeps its own order (**proposal**), so `siteRoutes.js` is unchanged.
- **From the desk:** the router opens the Clients section (`router` entry in `DeskZoom.jsx`, a direct cut until S00 exists).
- One pinned stage like LCG08, pictures loaded like LCG03. Scroll chooses the picture. Holds are extra scroll distance on one picture, never a locked page.
- Pictures load when the section comes near and are released when it is far away.
- **Not in the draft yet:** the enlarged single logo, "Exit router", phone pictures with their own camera.

| Action | Result |
|---|---|
| Scroll forward | The signal lights the next district; the ones before it stay lit |
| Scroll backward | The same pictures backwards |
| Select an industry | The page moves to its stop and its description opens |
| Select a client logo | The logo is shown on its own with name and sector. Close or Escape returns to the same place |
| View All Clients | All 43 logos, grouped by industry |
| Exit router, always visible | Back to the Phase 00 desk |

- After a click, the scroll position moves to that place in the story, so scrolling continues from there.
- Headings are real buttons with `aria-expanded`; every logo has the client's name as its text. Keyboard focus stays visible, and Escape goes back one level.
- Reduced motion: one still per hold, all text, and the logos as a plain grid.
- Phones: headings and text below the picture, logos two per row, no sideways scrolling at 390 px, touch areas at least 44 px. The pointer effect is off.
- Unfinished scenes stay `PENDING` and are not shown to visitors.

## 12. Owner decisions

**Needed before rendering starts**

1. **Go-ahead to render.** *(Owner, 2026-12-25: test pictures, then the network map on the homepage, made as a draft film. The full-quality render waits until the whole site is approved.)*
2. **The three figures:** 14+, 100+ active enterprise clients, 100+ organizations supported. They are part of the pictures. *(Confirmed correct by the owner, 2026-12-25.)*

**Needed before the page goes public**

3. **Sector of each client.** *(Confirmed by the owner, 2026-12-25: all 43 stay where they are, no fifth sector. "Enterprise Technology" is now called "Enterprise", and the Government text also names the contractors.)*
4. **Permission to show each logo.** Several clients are government bodies or large brands with their own rules for logo use.
5. **Better logo files,** at least for the eleven named in section 8.

**Can wait; the assumption is used until the owner says otherwise**

6. **Router as the LCG06 device.** The registry and `LCG05.md` still name the Keychron keyboard, the Phase 00 notes call the router model unverified. Assumed: the router, as in this guide; the keyboard belongs to LCG09.
6a. **Client network map and spiral** *(owner, 2026-12-25: map approved first; then "keep the living network and the spiral and make the animation")*. Version 2, on the homepage as a draft and waiting for the owner's review: the tiles leave their places on the board, climb a rail of light around the M sector by sector so that every client passes the front, the camera pulls back to the whole spiral, and it unwinds into the approved map with all 43 connected. Film: `Film/Draft/v002_spiral/` (357 pictures, 23.8 s), `Film/Scripts/film06_spiral.py`, times in `Film/story_spiral.json`, logo places in `Film/map_v002_spiral.json`. `pack06.py` and `check06.py` now work for this version. Where sections 3, 6 and 10 describe the camera gliding from district to district, `story.json` or `map_v001.json`, they mean version 1, kept complete in `Film/Map_version_v001/` and `Film/Draft/v001/`; rewrite them once version 2 is approved.
6b. **Version 3** *(owner, 2026-12-25: the MindPROS logo instead of the fiber M, and the missing components P02-C03 and P06-C03; then "stop the render and keep the test pictures")*. Only the tie of the approved wall sign (AST-014: white tie, two blue wings, no letters; owner, 2026-12-26) stands over the processor. Its light forms 14+, 100+, 100+ and all three; three stations behind the clients show the delivery context; then the spiral and the map of 6a. The homepage shows 17 still pictures (`Stills.jsx`, files in `story/stills/` beside the code, so they show without restarting the dev server), not the film. The full draft film (606 pictures, 40.4 s) is stopped; `Film/Scripts/film06_v003.py` continues it in `Film/Draft/v003/` and makes only what is missing (the pictures with the whole logo are set aside in `Film/Draft/v003_whole_logo/`). **Do not restart it before the owner says so.** Afterwards run `pack06.py` and use `Film.jsx` instead of `Stills.jsx` in `ClientsStage.jsx`. Times: `Film/story_v003.json`; logo places: `Film/map_v003.json`. Look and stills wait for the owner's review.
6c. **Version 4, "the way down"** *(owner, 2026-12-26: "try to show my LCG06 like this" about activetheory.net; stays a Blender film played by scroll, no live 3D; Claude may check the local LCG06 page in a hidden browser)*. One continuous way down: the tie symbol with polished ribbons, the figures in particles, three small boards for the delivery context, then the 43 clients on large glass cards around a metal column of rings and the four sector fibers, and at the end the network map on the board. Look: near-black, soft teal light from one side (it takes the sector's colour) and violet from the lower left, one card in front at about 40% of the picture width, thousands of coloured particles in swarms. Only the feeling is taken from the reference; no art, code or text. Files: `Film/Scripts/film07.py`, `pack07.py`, `check07.py`, `story_v004.json` (39.4 s, 20 pictures per second, 788 pictures), `stills_v004.json`. Shown first as stills on the homepage; look approval and the full draft render are open. Version 3 is kept in `Film/Site_version_v003`. Where 6a and 6b differ from this, 6c counts.
7. **Pale logo area on the tiles** instead of the dark glass in the guide's pictures *(part of the approved look).*
8. **Clients before Government on the page.** *(Decided by the owner, 2026-12-25: yes, section 11.)*
9. **Client details** for the enlarged logo. Assumed: name and sector only.
10. **Phase.** It is still set to LCG05. Only the owner changes it.

## 13. Build order

0. **Records:** give the router its registry ID (PER-007 was proposed) and make it the LCG06 device. Set the component order C01, P02-C03, C03, C02, C04. The exit transition starts from P06-C04, not P02-C03. Then create the scenes with `create_scene.py`.
1. **Done as a draft:** the board, processor, M, tiles, and the film of S01, S04 and S04.5 on the homepage. The owner reviews it there.
2. **Look of the other scenes:** the owner's answer to the pictures between the gold contacts, 100+ and the open shield in `review_v001/`.
3. **S00,** which settles the size change, joined to S01.
4. **S02,** then **S03.**
5. **S05,** and phone pictures.
6. For each scene: parts, movement check in Blender, draft pictures on the React page, owner review, checkpoint.
7. **Whole flow** reviewed by the owner on the site.
8. **Final pictures** at the settings of section 5, in batches that can resume, overnight.

**Draft pictures:** 1280 x 720, 40 samples, every second picture. Time one picture of each scene first and tell the owner the total before starting. Glass fibers and particles are the slow part.

**Checks for every scene**
- First and last pictures match the neighboring scene.
- Every logo sits on its own tile in every picture, forwards and backwards.
- Sectors opened first, last and alone show the right color, text and logos. The counts are 12, 4, 3 and 24.
- Both 100+ figures always show their own caption.
- Copy matches section 7, names match `logos.json`.
- Browser checks and tests only when the owner asks. Otherwise report "not run".

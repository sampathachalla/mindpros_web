# LCG06: The World of Connectivity

MindPROS / LCG06 Clients / production guide, rewritten on 2026-12-26 from the owner's scene script.

A signal enters the desk router. Inside, at microscopic scale, it wakes a landscape of copper and antennas, shows the company figures, runs through three operating environments and reaches four industry structures with their clients. Then it leaves as a wave towards the government monitor.

**Source.** `LCG06_source_2026-12-26/MindPROS_LCG06_Scene_Script.pdf` (4 pages, text only). Scenes, order, mechanisms and colors come from there. The script holds almost no public copy, so the text still comes from the first guide, `LCG06_source_2026-12-25/MindPROS_LCG06_Scene_Guide.pdf`.

**Replaces** "The Living Network" (`LCG06_Living_Network_superseded_2026-12-26.md`): floating M, particle numbers, client map, spiral, and the way down along a metal column. Owner decisions that still count are copied into section 12.

**Precedence.** Where this file and `F:\mindpros\CLAUDE.md` disagree, `CLAUDE.md` wins. Lines marked **proposal** are not from the owner.

**Status, 2026-12-26.** The inside of the router (scenes 00 from 3.4 s, to 07 at 3.4 s) is built and animated, and was checked in grey Workbench previews only. **On the homepage since 2026-12-26** *(owner: keep the animation, no 3D models)*: these grey pictures, 1080 at 15 per second, played by scroll with live texts and logos. **The way in is built too** *(owner, 2026-12-26: open the router like the webcam)*: 3.6 s before these, 108 pictures at 30 per second, rendered in the real desk scene and one camera move with the click (section 9, row "The router opens"). The desk part of 07 and the film light are not built. No film picture is rendered. **Owner: do not start any LCG06 render until told to.** No checkpoint is approved.

## 1. How it is made

A film rendered in Blender and played by scroll, with live web text and logos on top *(owner, 2026-12-26: "Keep the Blender film")*. No live 3D and no reaction to the pointer in the picture.

| Job | Tool |
|---|---|
| Hard parts: rings, receivers, switches, gates, chamber, modules, relays, antenna structures | **Sculta** (Rust) |
| Mesh repair or lighter meshes, only when needed | **Hullyeah** (Rust) |
| Quick look at a part, no render | **Jolteon** (Rust, CPU) |
| Rebuilding only what changed | **Goal Planner** (Rust) |
| Jointed mechanisms | Blender keyframes; **BoneDry** (Rust) only if a mechanism turns out to need a real linkage |
| Board, signals, waves, materials, light, cameras, all movement, pictures | **Blender** (`bpy` scripts, Geometry Nodes) |
| Headlines, figures, captions, industry names, logos, client names, buttons | **React HTML** |
| Scroll | GSAP ScrollTrigger, Lenis and the shared engines in `app/src/core/` |

- No new packages. No Nano Banana or Flow reference is needed to start. Ask for one only if a test picture fails.
- The approved desk master is linked, never edited or saved over.

## 2. Rules that must not break

1. **The signal leads.** The camera always follows a signal or shows what it has just switched on. Nothing lights up before the signal reaches it.
2. **Real mechanisms.** Parts turn, slide, rise, extend and lock. Each movement has a cause and an end position, and no part passes through another.
3. **One landscape.** Every scene stands on the same circuit board, and the camera travels between them without a cut.
4. **One color per industry, everywhere:** Government blue, Healthcare green, Financial Services gold, Enterprise Technology violet. Before scene 04 the signal is blue.
5. **One hub picture.** Scene 04 ends on the elevated view of all four structures. Every industry scene starts and ends on exactly that picture (section 6, "Hub").
6. **The picture stands still while visitors read.** Every text has a stop with extra scroll distance.
7. **Receivers are rendered blank; logos are live images on top.** Changing a logo never needs a new render. Logo places come from exported cameras, never by eye.
8. **Logos keep their own colors and proportions.** Never recolor, redraw, stretch, crop or bend one.
9. **Numbers stay honest.** Fourteen rings stand for 14+ years. The receivers in scene 02 are symbols. The 43 displayed clients are a selection and never explain a 100+ figure. Each 100+ always shows its own caption.
10. **No invented client facts.** Name and sector only, until the owner supplies more.
11. **The inside is an interpretation.** Never present it as the real inside of the product, and show no manufacturer's logo.
12. **Every picture can be rendered alone.** Movement depends only on the frame number and a fixed seed, with no simulation. Scrolling back looks exactly like scrolling forward.

## 3. Scene map

The script gives no times. All lengths are **proposals**, at 30 pictures per second.

| Script | Title | Project ID | Seconds | Pictures |
|---|---|---|---|---|
| 00 | Entering the Router | `TR_LCG05_to_LCG06` | 6 | 180 |
| 01 | The Connected World | `LCG06_P06-C01_S01` | 7 | 210 |
| 02 | The Scale of Connectivity | `LCG06_P02-C03_S01` to `S04` | 12 | 360 |
| 03 | Delivery Context, the signal divides | `LCG06_P06-C03_S01` | 2 | 60 |
| 03A | Public-Sector Missions | `LCG06_P06-C03_S02` | 4 | 120 |
| 03B | Regulated Operations | `LCG06_P06-C03_S03` | 4 | 120 |
| 03C | Scaled Technology Teams, then all three | `LCG06_P06-C03_S04` | 6 | 180 |
| 04 | Industries We Support | `LCG06_P06-C02_S01` | 4 | 120 |
| 05A | Government | `LCG06_P06-C02_S02` + `P06-C04_S01` | 6 | 180 |
| 05B | Healthcare | `LCG06_P06-C02_S03` + `P06-C04_S02` | 5 | 150 |
| 05C | Financial Services | `LCG06_P06-C02_S04` + `P06-C04_S03` | 5 | 150 |
| 05D | Enterprise Technology | `LCG06_P06-C02_S05` + `P06-C04_S04` | 6 | 180 |
| 06 | One Connected Network | `LCG06_P06-C04_S05` | 5 | 150 |
| 07 | Exiting the Router | `TR_LCG06_to_LCG07` | 6 | 180 |
| | **Total** | | **78** | **2340** |

- **Two components share 04 to 06.** P06-C02 owns the structures, names and descriptions. P06-C04 owns the receivers, the logos, "View All Clients" and scene 06. They share one stage and one camera.
- **Way through:** 00, 01, 02, 03, 03A, 03B, 03C, 04, then Government, Healthcare, Financial Services, Enterprise Technology, 06, 07. From scene 04 on, visitors can also choose any industry directly.
- **A draft** at 15 pictures per second has 1170 pictures.

### Layout of the set as built (`world06.py`)

Millimetres at set size, z = 0 on top of the board, the way runs towards +y.

| Place | Position (x, y) |
|---|---|
| Landing, capacitor towers | (0, -1900) to (0, -150) |
| Processor with the tie symbol | (0, 0) |
| Fourteen rings | (0, 900) |
| Receiver fields | (0, 1720) and (±1350, 1950) |
| Routing mechanism, the signal divides | (0, 2650) |
| Public-sector / Regulated / Scaled | (-900, 3350) / (0, 3450) / (900, 3350) |
| Pathways join | (0, 4250) |
| Central core | (0, 5300) |
| Government / Healthcare / Financial Services / Enterprise Technology | (-1250, 5300) / (-470, 6000) / (470, 6000) / (1250, 5300) |

**Improvements over the script, built 2026-12-26 (proposal, to be judged by the owner)**
- The rings stand calm behind the tie symbol, swing open at the start of scene 02, then lock into one plane one by one, from the center outwards.
- The way in goes down through the round opening of the shield. The way out rises through the same kind of opening, with the core and its antennas in the middle.
- Government: the rotors of 03A turn below the copper institution. Healthcare: two shield layers slide away from the cross. Financial Services: relay arms switch and copper bars grow into the graph. Enterprise Technology: eight blades rise into one rack and a copper bridge locks them.
- Every client has a folded panel on its own foot. The post rises and the panel swings up; at rest all panels are folded.

## 4. The router

The script calls it the "Starlink Gen 3 router". In this project it is the approved desk router, asset **AST-009**, at the far left of the desk in `MW_P00_Master_v051.blend`. It carries the MindPROS face. **Assumed:** it stays as approved, with no Starlink name or logo in a picture or in public text (section 12).

Measured in the master on 2026-12-25, in millimetres in the desk's own axes (-y towards the viewer, z up):

| Item | Object | Measure |
|---|---|---|
| Body | `AST_009_router_body` | x -834 to -699, y -83 to -11, z 753 to 972 |
| Port | `AST_009_router_port` | one simple block about 30 wide and 7 high, on the **back** |
| Markers | `ROUTER_IN`, `GLOBAL_EXIT` | (-799, -44, 773) and (-772, -31, 979) |

**Two sizes, one move (proposal).** The real board is only 108 x 143 mm. The landscape is a separate set, much larger, lying flat, so capacitors tower above the lens like buildings.
- **Way in:** the camera goes through the casing. The join hides while the casing wall fills the picture, never behind a blackout.
- **Way out:** the join hides between the antenna elements and the inner shielding, on the way up.
- Shallow focus and fine surface marks keep it looking microscopic.

**The inside that already exists:** `03_Asset_Library/06_Peripherals/_Proposed/AST-009_Router/`, version `internals_v002`, 69 Sculta parts at real scale with an invented layout. Check it before building anything. Useful here: board, processor, memory, antenna boards with copper traces, shield frames and lids, LAN port and contacts.

## 5. Quality: the LCG0102 level

| Item | Setting |
|---|---|
| Final pictures | Cycles OptiX, 1920 x 1080, 128 samples, denoised, 30 fps, only after the owner approves the whole site |
| Draft pictures | 1280 x 720, 40 samples, 15 fps |
| Phone pictures | own camera, subject in the upper part, 720 x 1080 |
| Website files | WebP, quality 84 |
| Color | AgX, "Medium High Contrast". Strong blue light turns pale in AgX: use a deeper blue at lower strength |
| Industry colors (**proposal**) | blue #429BFF, green #3EE08F, gold #FFC24D, violet #A879FF; one list for Blender and CSS |
| Metal | copper traces, warm gold contacts, dark brushed lids, polished rings |
| Focus | shallow, the described part always sharp |
| Movement | one main move at a time, slow start and stop, no shake |
| Text area | dark and calm behind the text, 4.5:1 contrast |

**Mood.** Dark and quiet at first; light comes only from the signal and what it wakes. **Proposal:** keep what version 4 did well in the direction of the owner's reference, activetheory.net: near-black space, large soft colored glow, clear glass, fine particles in the waves, one unbroken camera journey. Take the feeling only; copy no art, code or text.

**Electromagnetic waves** must look the same everywhere: thin, clear, expanding shells with fine particles on the front edge. No cartoon Wi-Fi arcs.

**A shot is good enough when**
- it stands beside an approved LCG0102 picture without looking plainer;
- a visitor can say what the mechanism does without reading the text;
- each symbol (institution, cross, graph, server) is recognized at once, and is made of lit copper or real parts, not a flat icon;
- edges, gaps, leads and contact shadows are visible at full size;
- nothing flickers, and no join jumps.

## 6. Scenes

Times are seconds inside each scene. **Hold** means the story waits for the visitor.

### 00 Entering the Router · `TR_LCG05_to_LCG06` · 6 s · no text

| Time | Picture |
|---|---|
| 0–2 | Pull away from the Products monitor and cross the desk to the router. A bright blue signal runs through the network cable and enters the router |
| 2–3 | The status light comes on. Subtle waves spread across the router's surface |
| 3–4 | Closer, through the outer casing, after the signal, onto the circuit board |
| 4–6 | The scale changes: copper traces become huge pathways, capacitors rise like metal towers, antenna structures stretch across a vast landscape |

- **Second start:** a click on the desk router runs on into scene `LCG06-ENTER` as one camera move, without a stop.
- **The port is on the back.** The signal is seen running along the cable and behind the router; the camera itself goes in through the casing at the front.
- **Depends on LCG05:** the first two seconds need the final last view of the Products monitor.

### 01 The Connected World · P06-C01 · 7 s

| Time | Picture |
|---|---|
| 0–2 | Follow the signal along one copper pathway to a massive central processor, on which the MindPROS tie symbol stands. Everything around is dark and inactive |
| 2–4.5 | The signal arrives. Energy spreads through thousands of pathways. Communication structures switch on one after another and send waves between distant receivers |
| 4.5–7 | The camera rises and shows the whole network at work. Heading, then paragraph. **Hold,** with the network still communicating |

- **The tie symbol:** white tie, two blue wings, no letters (from the approved wall sign, AST-014; `Film/Art/mindpros_sign.glb`). It is dark at first and lights up when the signal reaches the processor.

### 02 The Scale of Connectivity · P02-C03 · 12 s

| Scene | Picture |
|---|---|
| **S01** 14+, 4 s | A large round transmission assembly with **exactly fourteen** concentric metal rings. A pulse switches them on one by one, from the center outwards. When all fourteen run together: "14+ Years Industry Experience". **Hold** |
| **S02** 100+, 3.5 s | Through the last ring into a vast field of small receivers. A wave crosses them and wakes each one; each sends a signal back to the rings. "100+ Active Enterprise Clients". **Hold** |
| **S03** 100+, 2.5 s | Keep rising: several connected receiver fields across the board. Signals branch into distant regions until the whole network is lit. "100+ Organizations Supported". **Hold** |
| **S04** all three, 2 s | A wide view with rings, first field and distant fields, and all three figures. **Hold** |

- **The figures are live text (proposal).** In this script rings and receivers carry the meaning, so a figure can change without a new render. Only the count of fourteen rings is in the picture.
- In S04 each figure stands beside its own part of the picture, placed from the exported camera.

### 03 Delivery Context · P06-C03 · 16 s

**The signal divides, 2 s.** Follow a data packet to a large routing mechanism. There the signal splits into three pathways. The section heading appears and stays.

**03A Public-Sector Missions, 4 s**

| Time | Picture |
|---|---|
| 0–2 | Into an arrangement of connected routing switches. Signals arrive from different directions at different moments |
| 2–4 | Switches turn, copper contacts align, gates fall into step. The separate signals become coordinated and leave for their destinations at the same moment. Text. **Hold** |

**03B Regulated Operations, 4 s**

| Time | Picture |
|---|---|
| 0–1.5 | Into a protected chamber with metal shielding and clear protective layers. A packet enters and the entrance closes behind it |
| 1.5–3 | A scanning wave crosses its surface. Verification layers light one after another |
| 3–4 | Only when all are lit do the gates open and the signal goes on through a secured pathway. Text. **Hold** |

**03C Scaled Technology Teams, 6 s**

| Time | Picture |
|---|---|
| 0–1.5 | One processing module receives more and more data |
| 1.5–4 | More modules rise from beneath the board. Connectors extend, contacts lock, parallel pathways connect. The work spreads across all of them. Text. **Hold** |
| 4–6 | Pull back: all three environments work at the same time. Their outgoing signals join into one pathway |

- The three stations lie side by side on the board, so the pull-back shows the real sets, not copies.

### 04 Industries We Support · P06-C02 · 4 s

Follow the joined pathway to the router's central antenna assembly. Four massive communication structures rise from the board around a central transmission core. Each connects to the core and gets its own signal pattern.

| Industry | Color | Structure | Signal pattern |
|---|---|---|---|
| Government | blue | synchronized routing assembly | even, in step |
| Healthcare | green | heartbeat transmission chamber | heartbeat |
| Financial Services | gold | precision relay mechanism | short, exact, both ways |
| Enterprise Technology | violet | modular processing network | dense and parallel |

The camera settles at an elevated angle with all four in view. "Industries We Support" appears, then the four names. **Hold.** Visitors scroll on or choose an industry.

#### Hub: one picture that everything returns to

- Scenes 05A to 05D and 06 start on the last picture of scene 04, and 05A to 05D also end on it: same camera, same light, all four structures at rest with their quiet signal.
- **At rest means the same every time (proposal).** A structure closes again as the camera returns. Then every industry can follow every other, and choosing one from the menu is a real camera move, not a jump. "Already visited" is shown by the live text, not by the film.
- The receivers of an industry sink back or go dark on the way home.

### 05A Government · 6 s · 12 clients

| Time | Picture |
|---|---|
| 0–2.5 | A blue pulse from the core. Routing mechanisms turn and align. Lit copper pathways form the symbol of a government institution: steps, columns, pediment |
| 2.5–4.5 | Closer, as the structure sends out a growing wave. Receivers rise from the board and connect. Description, then logos. **Hold;** more client connections light up while scrolling |
| 4.5–6 | Back to the hub |

### 05B Healthcare · 5 s · 4 clients

| Time | Picture |
|---|---|
| 0–2 | A green pulse runs through clear channels and draws a continuous heartbeat line. Protective metal layers open around the chamber and show a lit medical cross |
| 2–3.5 | Each heartbeat sends a small wave that wakes the receivers around it. Description, then logos. **Hold** |
| 3.5–5 | Back to the hub |

- **The heartbeat goes on gently during the hold.** The film stands still there, so this is a short loop of pictures (about 1 s, **proposal**) that starts and ends on the held picture. With reduced motion it stands still.

### 05C Financial Services · 5 s · 3 clients

| Time | Picture |
|---|---|
| 0–2.5 | A gold signal starts several precision relays in step. Small gold packets run in opposite directions through parallel clear channels. Each passes a verification mechanism first |
| 2.5–3.5 | With every successful transmission the lit copper grows into a rising graph. Receivers wake. Description, then logos. **Hold** |
| 3.5–5 | Back to the hub |

- The graph has no numbers, axes or labels. It must not look like a real result.

### 05D Enterprise Technology · 6 s · 24 clients

| Time | Picture |
|---|---|
| 0–2.5 | A violet signal. Processor modules rise from the board and arrange themselves into a modular server. Pins extend, bridges align, more units join |
| 2.5–4.5 | Large amounts of data run through all modules at once and spread to the receivers. Description, then logos. **Hold;** more connections light up while scrolling |
| 4.5–6 | Back to the hub |

- Must differ clearly from 03C: there, more modules share one job; here, they assemble into one server.

### 06 One Connected Network · P06-C04 · 5 s

All four structures work at once. Blue, green, gold and violet signals run between the client receivers and the core. The camera rises above everything until hundreds of connected pathways are visible. **Hold.** The four names stay available, and "View All Clients" shows all 43. Scrolling on: all four structures send one synchronized pulse to the core.

### 07 Exiting the Router · `TR_LCG06_to_LCG07` · 6 s · no text

| Time | Picture |
|---|---|
| 0–1.5 | The four colors meet inside the central processor and become one bright blue transmission. It runs to the antenna assembly and makes one large wave |
| 1.5–3.5 | Follow the wave upwards through antenna elements, inner shielding and casing. The scale returns to normal: the complete router on the desk |
| 3.5–6 | The wave crosses the desk to the Government monitor. The camera follows. The wave lights the monitor's pixels |

- **End:** exactly the last picture of the site's left monitor zoom (`phase00/v011/zoom/monitor-left`, frame 30). LCG07 starts there and goes into the pixels itself. The screen must show the same picture LCG07 uses.
- "Exit router" does not play this scene. It returns straight to the desk.

## 7. On-screen text

The script names only the headings and the three figures. The rest is the approved copy of the first guide. Use word for word.

| Scene | Text |
|---|---|
| 01 | Small line: Clients & operating environments |
| | Trusted across complex operating environments. |
| | MindPROS works with organizations across government, healthcare, financial services, and enterprise technology — bringing the people, delivery discipline, and systems expertise each engagement requires. |
| 02 S01 | 14+ / Years Industry Experience |
| 02 S02 | 100+ / Active Enterprise Clients |
| 02 S03 | 100+ / Organizations Supported |
| 03 | Built for the environment around the work. |
| 03A | **Public-sector missions.** Technology staffing, delivery coordination, infrastructure, and contract support for federal, state, and local environments. |
| 03B | **Regulated operations.** Engineering and data capabilities for organizations where security, reliability, and careful execution matter. |
| 03C | **Scaled technology teams.** Specialized talent and delivery support for financial services, technology, manufacturing, and other complex enterprises. |
| 04 | **Industries We Support.** Different operating environments require different capabilities. We align people, engineering, and program delivery with the work. |
| 05A | **Government.** Supporting federal, state, and local public-sector organizations, and the contractors who serve them, with technology staffing, infrastructure, delivery coordination, and contract support. |
| 05B | **Healthcare.** Engineering, integration, and data capabilities for regulated environments where security, reliability, and careful execution matter. |
| 05C | **Financial Services.** Specialized engineering, technology teams, and data-platform support for complex financial operations and enterprise requirements. |
| 05D | **Enterprise Technology.** Cloud infrastructure, modern software, and cross-functional delivery support for technology, manufacturing, and other enterprises. |
| Controls | View All Clients · Exit router |

Scene titles such as "The Connected World" or "One Connected Network" are working titles, not public text.

## 8. Client logos

**Stored in** `07_LCG_Production/LCG06_Clients/P06-C04_Client_Logo_Showcase/03_Local_Assets/Client_Logos/`

- `Originals/`: the owner's 44 PNG files, unchanged. That is 43 clients; Thermo Fisher Scientific has two versions.
- `logos.json`: the **only** list of clients, with name, file, sector, order and size. React reads it; never type the list a second time.

| Sector | Clients |
|---|---|
| Government, 12 | City of Baltimore, Baltimore City Department of Public Works, Army & Air Force Exchange Service, Orange County Public Schools, Maryland State Highway Administration, CGI Federal, ActioNet, eSimplicity, Leidos, Northrop Grumman, Softrams, TAYS • Technology At Your Service |
| Healthcare, 4 | CareMetx, Catalent Cell & Gene Therapy, MacroGenics, Thermo Fisher Scientific |
| Financial Services, 3 | BBVA, FINRA, American Express |
| Enterprise Technology, 24 | Atos Syntel, Alliance Sourcing Network, BayOne, Camelot, Deloitte, Daimler, DK Consulting, eBay, Infolabs, Kforce, NewWave Telecom & Technologies, Qualitest, Polar IT Services, Peloton Systems, Paradigm Infotech, Pyramid Consulting, PredictEffect, Rezult Group, The Consortium, TEKsystems, The ACI Group, UPS, Verizon, Western Digital |

**How they appear (proposal)**
- **On the receivers:** every client has one fixed receiver with a blank pale panel. It rises and connects, then the live logo appears on it. Six at a time: Government in two steps, Enterprise Technology in four.
- **In the text:** the script's "expandable list of associated client logos" is a list under the description, closed at first, with every logo and name of that industry at readable size.

**What the files showed**
- **Always on a pale surface,** also in lists. On dark, many names disappear (ActioNet, BayOne, Verizon, TEKsystems, Leidos, Softrams and others) and rough cut-out edges show.
- **Thermo Fisher:** use the version on red.
- **Eleven files are small:** TAYS, BBVA, American Express, Daimler, DK Consulting, eBay, NewWave, Peloton Systems (the worst, 54 x 24 px), Pyramid Consulting, Rezult Group and Verizon.
- **Never enlarge a logo beyond its own pixel size.** SVG is best; otherwise PNG at least 800 px wide.

## 9. Parts to build

Search the libraries first; make each shape once and place linked copies. New Sculta sets go in `_Group/03_Assembly/Sculta/{Scripts,Exports}` in millimetres, one named part per material, all watertight. **Built:** `WC_v001` (85 parts; source `Scripts/make_WC.py`), used together with `NET_v002`. From WC-01 only the inner shielding exists; casing wall, status light and cable end are still missing.

| Set | Contents | Start from | Moves by |
|---|---|---|---|
| WC-01 | router close-up: casing wall, status light, cable end, inner shielding | AST-009, `internals_v002` | light, waves |
| WC-02 | landscape: board, copper pathways, capacitor towers, small parts | `set06.py`, small parts of NET (`n2_*`) | light only |
| WC-03 | central processor with the tie symbol, and distant communication structures | NET (`n3_*`), `mindpros_sign.glb` | light, waves |
| WC-04 | transmission assembly with 14 rings | new; ring detail of NET (`n6_ring_*`) | rings turn |
| WC-05 | receiver: foot, small antenna, blank pale panel | new, one shape, many copies | rises, lights |
| WC-06 | routing mechanism and switches: rotors, contacts, gates | new | turn, slide |
| WC-07 | protected chamber: shield, clear layers, entrance, gates | NET (`n6_*`) | slide, light |
| WC-08 | processing module with connectors and contacts | NET (`n2_chip`, `n3_*`) | rises, extends, locks |
| WC-09 | central core and antenna assembly | `internals_v002` antenna boards | light, waves |
| WC-10 | Government structure and institution symbol in copper | WC-06 | turn, light along the path |
| WC-11 | Healthcare chamber, clear channels, medical cross | WC-07 | layers open, heartbeat |
| WC-12 | Financial relays, parallel channels, verification, rising graph | new | relays switch, light along the path |
| WC-13 | Enterprise Technology: server from modules, bridges, pins | WC-08 | rises, assembles |

**The heavy ones** are 02 (receiver fields) and 06 (everything at once). Use instances, and switch off what the camera does not see.

## 10. Files

| What | Where |
|---|---|
| Set, parts, light, shared scripts | `07_LCG_Production/LCG06_Clients/_Group/03_Assembly/` |
| Film scripts and pictures | `_Group/03_Assembly/Film/`; new files for this script start with `world06` and use `Draft/v005` (**proposal**), so nothing old is overwritten |
| The animated set | `Film/Scripts/world06.py`; modes `land`, `look`, `movie`, `save` are explained at its top. `land` must run again after a change of the board or of a pathway |
| Made by the script | `Film/World/land_v001.blend` (board), `parts_v001.blend` (cleaned parts, renewed by itself), `world_v001.blend` (everything with keyframes, to look at; changes belong in the script) |
| Grey pictures on the homepage | `Film/Draft/v005/` (`world06.py film`), places in `Film/map_v005.json` (`world06.py map`); `python Film/Scripts/pack08.py` puts pictures, times and places into the site. Then restart `npm run dev` once |
| The router opens (`LCG06-ENTER`, 3.6 s) | `PHASE00/scripts/router_open.py`, then `router_open_pack.py` (website repository, `3d website module`); pictures in the site's `LCG06/_group/enter_v002`. Run both again when the first picture of the inside (T = 3.4 in `world06.py`) changes. Parts, distances and times come from `Film/Scripts/enter06.py`, whose grey first version (`Film/Draft/enter_v001`) the site no longer uses |
| Grey moving preview | `Film/Preview/LCG06_v005_grey.mp4` |
| Times, holds, scenes | `Film/story_v005.json`, for Blender and React |
| Places of receivers and figures | `Film/map_v005.json` |
| Logos and client list | `P06-C04_Client_Logo_Showcase/03_Local_Assets/Client_Logos/` |
| Scene checkpoints | each component's own folder |
| Transitions | `08_Transitions/01_Sequential/LCG05_to_LCG06` and `LCG06_to_LCG07` |
| React | `app/src/experiences/LCG06-Clients/`, branch `phase00` |
| Pictures for the site | stills in `story/stills/` beside the code (shown without a restart); film in `app/public/cinematic/LCG06/` (needs one restart of `npm run dev`) |

**Older versions, kept:** `Film/Map_version_v001`, `Film/Spiral_version_v002`, `Film/Site_version_v003`. Version 4 of the page: `Film/Site_version_v004`; its film: `Film/Scripts/film07.py`, `pack07.py`, `check07.py`, `Film/story_v004.json`, `map_v004.json`, `stills_v004.json`, `Film/Draft/v004` (32 pictures).

**Render lessons from version 4**
- About 7 s per draft picture with the graphics card free. Another Blender render at the same time makes it many times slower: check for running `blender.exe` first, and never stop another session's render.
- Do not add hidden second copies of moving meshes. It was tried as a speed-up and appears to have raised the time to about 12 minutes per picture.

## 11. React

- **Place on the site:** the Clients section (`section-5`, `/clients`), before Government. The menu keeps its own order.
- One pinned stage. Scroll chooses the picture. Holds are extra scroll distance on one picture, never a locked page.
- **From the desk:** the router opens the Clients section (`DeskZoom.jsx`), through `LCG06-ENTER`: the parts slide apart, the camera goes through the gold ring onto the board. The first text comes once the camera is inside.

| Action | Result |
|---|---|
| Scroll forward | The next scene; after each industry back to the hub, then the next industry |
| Scroll backward | The same pictures backwards |
| Select an industry, from scene 04 on | From another industry the picture first returns to the hub, then moves to the chosen one. Its description opens and the scroll position moves there too |
| Open the client list | Logos and names of that industry; the picture stands still |
| Names in scene 06 | Go back to any industry |
| View All Clients | All 43, grouped by industry |
| Exit router, always visible | Back to the Phase 00 desk |

- Industry names are real buttons with `aria-expanded`; every logo has the client's name as its text. Keyboard focus stays visible, and Escape goes back one level.
- Reduced motion: one still per hold, all text, and the logos as a plain grid.
- Phones: picture above, text below, logos two per row, no sideways scrolling at 390 px, touch areas at least 44 px.
- Unfinished scenes stay `PENDING` and are not shown to visitors.

## 12. Owner decisions

**Decided, still valid**

1. Blender film played by scroll, no live 3D *(2026-12-26)*.
2. No LCG06 render, neither test nor film, until the owner says so *(2026-12-26)*.
3. The figures 14+, 100+ and 100+ are correct *(2026-12-25)*.
4. All 43 clients stay in their sectors, no fifth sector *(2026-12-25)*.
5. Clients stand before Government on the page *(2026-12-25)*.
6. Claude may check the local LCG06 page in a hidden browser *(2026-12-26)*.
7. The fourth industry is called **Enterprise Technology** *(2026-12-26, replaces the rename to "Enterprise" of 2026-12-25)*. `logos.json`, the story file and the code keep the short key `Enterprise`; only the visible name is long.
8. The spiral and the large glass cards are dropped. The tie symbol stays, on the central processor in scene 01 *(2026-12-26)*.

**Open: the new script differs from the project**

9. **Router name.** The script says Starlink Gen 3. Assumed: the approved desk router with the MindPROS face, no Starlink name or logo.

**Open: needed later**

10. Lengths of the scenes (section 3) and the go-ahead for test pictures.
11. *(Answered 2026-12-26: the homepage plays the new animation, as pictures only, no 3D models in the browser.)*
12. Permission to show each logo, and better files for the eleven small ones, before the page goes public.
13. **Records:** the registry, `device_mapping.json` and `LCG05.md` still name the Keychron keyboard as the LCG06 device. The keyboard belongs to LCG09.
14. The phase. Only the owner changes it.

## 13. Build order

1. **Answer** to point 9 (router name).
2. **Parts and layout** without renders: landscape, stations, hub, camera path, checked in Workbench or Jolteon. *Built 2026-12-26, waiting for the owner's opinion.*
3. **Go-ahead, then test pictures:** one each of 01, 02 S01, 03B, the hub and 05A. The owner judges the look.
4. **Scenes 04 to 06** first, because the hub fixes the layout. Then 01 to 03.
5. **Stills on the homepage** for each finished scene, owner review, then the draft film.
6. **Scenes 00 and 07,** once the last view of LCG05 is final; phone pictures.
7. **Whole flow** reviewed by the owner on the site.
8. **Final pictures** at the settings of section 5, in batches that can resume.

Time one picture of each scene first and tell the owner the total before any long render.

**Checks for every scene**
- First and last pictures match the neighboring scene; all industry scenes start and end on the hub picture.
- Exactly fourteen rings.
- The signal arrives before anything lights up. In 03B the gates open only after all layers are lit.
- Every logo sits on its own receiver, forwards and backwards. The counts are 12, 4, 3 and 24.
- Both 100+ figures always show their own caption.
- Copy matches section 7, names match `logos.json`.
- Say "not run" for every check that did not run.

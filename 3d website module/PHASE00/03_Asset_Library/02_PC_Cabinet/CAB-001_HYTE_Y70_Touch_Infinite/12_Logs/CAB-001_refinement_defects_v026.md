# CAB-001 refinement: defect list and acceptance checklist (base: MW_P00_Master_v026)

Compared with `01_pc.png` (close-up) and `00_master.webp` (full desk). The reference photo is taken from about 0.13 m above the case bottom, about 12 degrees off the side glass, so comparisons use a camera at that viewpoint.
Size: 320 x 470 x 470 mm, confirmed on the HYTE page. No mismatch.

| # | Issue in v026 | Cause | Fix | Tool | Cost |
|---|---|---|---|---|---|
| 1 | Cooler is a plain disc; tubes leave sideways and are hidden | simple shapes in HW-001 | layered pump, bezel, arms, top fittings (HW-008 v001) | Sculta + Blender | +20k tris |
| 2 | Cooler sits against the roof fans | fans hang at z 0.3825 | fans up 22 mm, radiator into the roof space; CPU anchors stay | Blender | none |
| 3 | GPU too tall for its fans, flat front, plain hubs, no heat pipes | v024 proportions | 320 x 128 mm shroud with sloped top, larger fans, medallion hubs, pipes, bracket (HW-003 v001) | Sculta + Blender | +30k tris |
| 4 | Board lacks MOSFETs, battery, markings, M.2 screws | not built | add them | Blender | +15k tris |
| 5 | Strips look flat and near white; filled blue pill between them | one emissive layer, too strong | housing, diffuser, bright core; pill removed | Blender | small |
| 6 | Grey haze inside, weak contrast | neutral fill light, lit black plastics | less fill, blue roof light, deeper blacks | Blender | none |
| 7 | Metals, plastics and board look alike | similar roughness and colour | separate materials at real scale | Blender | small |
| 8 | Glass reflections cover the parts | reflections of lamps and desk | 4 mm glass, IOR 1.5, controlled reflections | Blender | none |
| 9 | Weak contact shadows | broad lights | smaller sources near the parts | Blender | none |

Constraint kept: CPU_DIE, CPU_ENTRY, PCB_EXIT and CASE_EXIT do not move. In the reference the board sits about 65 mm lower.

## Acceptance checklist (judged by eye against the references)
Case shape and size; thick roof band and plinth; three roof fan units with double light lines; roof fan undersides visible; rear grille; layered pump with light ring; pump arms; two braided tubes rising; armour plate with mark; two lit RAM; ATX cable arc; M.2 plates; GPU proportions; large GPU fans; metal hubs; white panel lines; front hexagon strips; front double bar; clear glass; deep blacks; saturated cyan-blue light.

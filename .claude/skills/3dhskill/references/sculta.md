# Sculta notes

Run (find the installed tool first; on this PC it is `F:\3d-stack\sculta\target\release\sculta.exe`):

```
sculta eval --scene --unit mm --smooth 32 -o part.glb --render check.png --view quad --size 900 part.sculta
```

## Pattern (example: a memory module)

```
units("mm")
# asset, version, what the axes mean
_core = box(32.2,7.0,133) | move(12.1,0,0)                      # names starting with _ are helpers, not exported
ram_module = _core | cut(box(30,1.1,3.0), at=[(14,3.5,-57+6*i) for i in range(4)]) | mat("RAM_SPREADER") | group("SRC_HW004/ram")
_panel = extrude2d([(5,-44),(26,-44),(26,40),(12,40),(5,30)],-0.35,0.35) | rot(90,0,0)
ram_panel = [_panel | move(0,-3.75,0), _panel | move(0,3.75,0)] | mat("RAM_PANEL") | group("SRC_HW004/ram")
```

For repeated parts, model one part well and repeat it with a list or as Blender instances.

Useful pieces: `box`, `cyl(r,h,segs=,axis=)`, `extrude2d(points,z0,z1)`, `tube(points,r=)`, `bevel(all,r)`, `bevel(vertical,r,segs=)`, `cut(shape, at=[...])`, `move`, `rot`, `mat`, `group`.

## Lessons

- After `extrude2d(...) | rot(90,0,0)` the drawn (x, y) becomes (x, z): handy for side profiles.
- Loops with two `for` in one list fail. Use one index and `i%7`, `i//7`, or list the pairs.
- Tubes fail on tight bends. Add points and make the bend gentle.
- `--allow-import-dir` needs a path; leave it out if nothing is imported.
- One part name per material, so Blender can assign materials by name.
- Model the real joint: the thin part goes into the slot or hole, the wide body stops above it. That avoids overlaps later.
- Text replacement in a script can hit a longer name (`_panel` inside `ram_panel`). Check the part list Sculta prints.
- Read the output: every part `WT=ok`, and the bounding box is what you planned.
- Keep the `.sculta` source beside the `.glb`; a change is a new version of both.

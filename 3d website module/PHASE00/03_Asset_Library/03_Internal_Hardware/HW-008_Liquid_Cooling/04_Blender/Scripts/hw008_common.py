"""Shared by the HW-008 build scripts: the cooler hose route and the sleeved-hose material, so the radiator close-up
and the bendable tubes always match.

Frames: radiator frame (mm) = approved PC tower frame (mm) - (-45, 20, 445). The tower frame is the local frame of
AST_002_PC_Tower in the master. The route follows the approved PC tubes (phase00_tower_detail.py, cooler_tubes); differences:
- at the radiator it leaves the fitting along +x (the close-up fittings point +x, as the approved PC collars do);
- the run along the radiator is at tower x 27 (approved 20), which keeps the 5.6 mm hose clear of the radiator rails;
- the pump side bends are 5-12 mm further out, clear of the preview fans.
"""
import math

RAD_TO_TOWER = (-45.0, 20.0, 445.0)
HOSE_R = 5.6
RUN_X = 72.0                                           # radiator frame (tower x 27)
HOSES = ((2.0, 78.0), (-11.5, 112.0))                  # (fitting height in the radiator frame, tower y of the pump fitting)


def route(z_fit, y_pump, run_x=RUN_X):
    """Hose centreline in the radiator frame (mm), from the pump fitting to the radiator fitting."""
    yr = y_pump - 20.0
    radiator_end = [(63.0, 185, z_fit), (68.0, 185, z_fit), (run_x - 1.5, 182, z_fit), (run_x, 176, z_fit), (run_x, 168, z_fit),
                    (run_x, yr + 30, z_fit), (run_x, yr - 6, z_fit), (run_x - 2, yr - 19, z_fit - 10), (70.0, yr - 20, -42.0),
                    (60.0, yr - 14, -69.0), (52.4, yr - 6, -97.0), (55.8, yr - 0.5, -117.0), (57.9, yr, -127.0)]
    return radiator_end[::-1]


def to_tower(p):
    return tuple(a + b for a, b in zip(p, RAD_TO_TOWER))


def hose_material(bpy, name="MP_Rad_Hose"):
    """Satin black sleeve with a fine crossing weave (bump, object space, about 1.6 mm), as the approved PC tubes."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"].inputs
    bs["Base Color"].default_value, bs["Roughness"].default_value, bs["Specular IOR Level"].default_value = (0.016, 0.016, 0.018, 1), 0.5, 0.45
    tc, bp, mx = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeBump"), nt.nodes.new("ShaderNodeMath")
    mx.operation = "MULTIPLY"
    waves = []
    for ang in (40, -40):
        mp, wv = nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeTexWave")
        mp.inputs["Rotation"].default_value = (0, math.radians(ang), 0)
        wv.wave_type, wv.bands_direction = "BANDS", "Z"
        wv.inputs["Scale"].default_value = 196.0       # bands repeat every 0.314 / scale m = 1.6 mm
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs[0], wv.inputs["Vector"])
        waves.append(wv)
    nt.links.new(waves[0].outputs["Fac"], mx.inputs[0])
    nt.links.new(waves[1].outputs["Fac"], mx.inputs[1])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.35, 0.0002
    nt.links.new(mx.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], bs["Normal"])
    return m

"""Icons for the keys of the Codex Micro in LCG03. Each says what its key stands for.
Drawn in a square from -1 to 1 (the large key: -2.6 to 2.6 wide) and laid on the top of the key."""
import math

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

W = .15                                                     # thickness of a line


def disc(x, y, r, n=40):
    return [[(x + r * math.cos(i * math.tau / n), y + r * math.sin(i * math.tau / n)) for i in range(n)]]


def band(outer, inner):
    n = len(outer)
    return [[outer[i], outer[(i + 1) % n], inner[(i + 1) % n], inner[i]] for i in range(n)]


def ring(x, y, r, w=W, n=40):
    return band(disc(x, y, r, n)[0], disc(x, y, r - w, n)[0])


def round_box(x, y, w, h, r, n=6):
    out = []
    for cx, cy, a in ((x + w / 2 - r, y + h / 2 - r, 0), (x - w / 2 + r, y + h / 2 - r, 90), (x - w / 2 + r, y - h / 2 + r, 180), (x + w / 2 - r, y - h / 2 + r, 270)):
        out += [(cx + r * math.cos(math.radians(a + 90 * i / n)), cy + r * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    return out


def bar(x, y, w, h, r=.05):
    return [round_box(x, y, w, h, r)]


def frame(x, y, w, h, r=.14, t=W):
    return band(round_box(x, y, w, h, r), round_box(x, y, w - 2 * t, h - 2 * t, max(.02, r - t)))


def line(*pts, w=W):
    out = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        k = math.atan2(by - ay, bx - ax)
        out.append([(bx + w / 2 * math.cos(k + math.radians(a)), by + w / 2 * math.sin(k + math.radians(a))) for a in range(-90, 91, 15)]
                   + [(ax + w / 2 * math.cos(k + math.radians(a)), ay + w / 2 * math.sin(k + math.radians(a))) for a in range(90, 271, 15)])
    return out


def person(x, y, s):
    body = [(x + .52 * s * math.cos(math.radians(a)), y - .50 * s + .58 * s * math.sin(math.radians(a))) for a in range(0, 181, 10)]
    return disc(x, y + .46 * s, .28 * s) + [body]


def star(x, y, r):
    p = [(x + (r if i % 2 == 0 else r * .42) * math.sin(i * math.pi / 5), y + (r if i % 2 == 0 else r * .42) * math.cos(i * math.pi / 5)) for i in range(10)]
    return [[(x, y), p[i], p[(i + 1) % 10]] for i in range(10)]


def arrow(x0, x1, y):
    return line((x0, y), (x1, y), w=.13) + line((x1 - .15, y + .15), (x1, y), (x1 - .15, y - .15), w=.13)


def gear():
    out = ring(0, 0, .68, .24, 48) + ring(0, 0, .22, .10, 30)
    for i in range(8):
        a = i * math.tau / 8
        turn = lambda u, v: (u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a))
        out.append([turn(.62, -.17), turn(.96, -.12), turn(.96, .12), turn(.62, .17)])
    return out


def links():
    out = disc(0, 0, .27)
    for i in range(3):
        a = math.radians(90 + 120 * i)
        c, s = math.cos(a), math.sin(a)
        out += ring(.72 * c, .72 * s - .06, .25, .12) + line((.27 * c, .27 * s), (.48 * c, .48 * s - .04), w=.13)
    return out


def checklist():
    out = []
    for y in (.58, 0, -.58):
        out += line((-.88, y + .02), (-.70, y - .15), (-.40, y + .19), w=.13) + bar(.34, y, 1.05, .15, .06)
    return out


def rack():
    out = []
    for y in (.63, 0, -.63):
        out += frame(0, y, 1.7, .52, .12, .12) + disc(-.55, y, .085) + disc(-.30, y, .085) + bar(.38, y, .56, .10, .04)
    return out


def steps():
    out = []
    for i in range(4):
        x = -2.1 + 1.4 * i
        out += ring(x, 0, .42, .13) if i < 3 else disc(x, 0, .42)
        if i < 3:
            out += disc(x, 0, .13) + arrow(x + .52, x + .88, 0)
    return out


ICONS = {   # key: (what it shows, what it stands for, half width in mm, shapes)
    "K_R1C2": ("a person and a plus", "IT Staff Augmentation", person(-.26, -.02, 1.45) + line((.68, .22), (.68, .82), w=.17) + line((.38, .52), (.98, .52), w=.17)),
    "K_R1C3": ("a laptop with code", "Product Development", frame(0, .18, 1.56, 1.12, .14) + bar(0, -.62, 1.96, .17, .08) + line((-.26, .42), (-.48, .18), (-.26, -.06), w=.12) + line((.26, .42), (.48, .18), (.26, -.06), w=.12) + line((.09, .44), (-.09, -.08), w=.12)),
    "K_R2C1": ("a robot", "AI Bots and Enabled Systems", frame(0, -.16, 1.42, 1.12, .26) + disc(-.32, -.04, .14) + disc(.32, -.04, .14) + line((-.26, -.42), (.26, -.42), w=.12) + line((0, .42), (0, .70)) + disc(0, .82, .15) + line((-.90, -.32), (-.90, .02)) + line((.90, -.32), (.90, .02))),
    "K_R2C2": ("a project plan with a milestone", "Project and Program Management", line((-.86, .84), (-.86, -.80), (.90, -.80), w=.14) + bar(-.26, .55, .82, .25, .08) + bar(.06, .10, .86, .25, .08) + bar(.22, -.35, .62, .25, .08) + [[(.76, -.13), (.98, -.35), (.76, -.57), (.54 + .06, -.35)]] ),
    "K_R2C3": ("a server rack", "Data-Center Management", rack()),
    "K_R2C4": ("a government building with columns", "State and Federal Government Contracting", [[(-.98, .36), (.98, .36), (0, .94)]] + [q for x in (-.66, -.22, .22, .66) for q in bar(x, -.12, .20, .66, .03)] + bar(0, -.60, 1.70, .15, .03) + bar(0, -.82, 1.96, .17, .03)),
    "K_R3C1": ("one person with a star", "Specialized consultants", person(-.18, -.06, 1.50) + star(.66, .56, .38)),
    "K_R3C2": ("a gear", "Project delivery pods: engineering and delivery skills", gear()),
    "K_R3C3": ("a checklist", "Project delivery pods: clear backlog and ownership", checklist()),
    "K_R3C4": ("linked points", "Project delivery pods: coordination across workstreams", links()),
    "K_R4C4": ("a group of people", "Scaled workforce support", person(0, -.18, 1.20) + person(-.76, .16, .74) + person(.76, .16, .74)),
    "K_R4C23": ("four linked steps", "Staffing delivery process, the way into the next scene", steps()),
}


def make(n, cap, holder, insert, half):
    """The icon as an object under the cap; insert = height of a flat top (mm), or None to follow the top of the cap."""
    to = holder.matrix_world.inverted() @ cap.matrix_world
    tree = BVHTree.FromPolygons([(to @ v.co) * 1000 for v in cap.data.vertices], [p.vertices for p in cap.data.polygons])
    bm = bmesh.new()
    for pts in ICONS[n][2]:
        bm.faces.new([bm.verts.new((x * half, y * half, 0)) for x, y in pts])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    for f in bm.faces:
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
    if insert is None:                                      # small faces, so it bends with the key
        reach = max(abs(c) for v in bm.verts for c in v.co)
        k = -math.ceil(reach / .7) * .7
        while k < reach:
            for way in ((1, 0, 0), (0, 1, 0)):
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector(way) * k, plane_no=way)
            k += .7
    for v in bm.verts:
        if insert is None:
            hit = tree.ray_cast(Vector((v.co.x, v.co.y, 50)), Vector((0, 0, -1)))[0]
            v.co.z = hit.z + .07
        else:
            v.co.z = insert + .05
    for v in bm.verts:
        v.co /= 1000
    me = bpy.data.meshes.new("LCG03_icon_" + n)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("LCG03_icon_" + n, me)
    ob["shows"], ob["means"] = ICONS[n][:2]
    ob.visible_shadow = False
    ob.parent = holder
    return ob

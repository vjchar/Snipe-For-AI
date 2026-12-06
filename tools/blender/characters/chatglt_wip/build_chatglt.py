"""Build ChatGLT: realistic body (MakeHuman CC0 base), outfit, hair, accessories,
R15-named rig, animations.  Saves ChatGLT.blend."""
import sys, math, random
sys.path.insert(0, "/tmp/claude-0/s/461182126635/scratchpad/blender")
import numpy as np
import bpy, bmesh
from mathutils import Vector, Quaternion, Matrix
from common import build_body, reset

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/claude-0/s/461182126635/scratchpad/blender/out"
random.seed(7)
rng = np.random.default_rng(7)
reset()

TARGETS = [("caucasian-male-young", .4), ("african-male-young", .3), ("asian-male-young", .3),
           ("universal-male-young-maxmuscle-averageweight", .35),
           ("male-young-averagemuscle-averageweight-idealproportions", .6),
           ("male-young-averagemuscle-averageweight-maxheight", .1)]
body, J = build_body(TARGETS)
V = lambda k: J[k].copy()

# ---------------------------------------------------------------- materials
def mat(name, color, rough=0.5, **kw):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    for k, v in kw.items():
        b.inputs[k].default_value = v
    return m

def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def add_bump(m, scale, strength, detail=8.0):
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])

M = {}
M["skin"] = mat("Skin", srgb("B98262"), 0.5, **{"Subsurface Weight": 0.25, "Subsurface Scale": 0.01})
M["skin"].node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
add_bump(M["skin"], 900, 0.04)
M["hoodie"] = mat("Hoodie", srgb("1E9E7A"), 0.9, **{"Sheen Weight": 0.35})
add_bump(M["hoodie"], 1600, 0.12, 2.0)
M["hoodie_rib"] = mat("HoodieRib", srgb("187F62"), 0.9)
M["pants"] = mat("Pants", srgb("2B3440"), 0.8)
add_bump(M["pants"], 1200, 0.1, 3.0)
add_bump(M["hair"], 2500, 0.35, 4.0)
M["shoe"] = mat("Shoe", srgb("F0F3F6"), 0.55)
M["sole"] = mat("Sole", srgb("C9D1D9"), 0.7)
M["accent"] = mat("TealAccent", srgb("1E9E7A"), 0.4)
M["hair"] = mat("Hair", srgb("16110E"), 0.45, **{"Coat Weight": 0.15})
M["brow"] = mat("Brow", srgb("1A1512"), 0.7)
M["plastic"] = mat("Headphones", srgb("23262B"), 0.35)
M["cushion"] = mat("Cushion", srgb("15171A"), 0.8)
M["white"] = mat("Emblem", srgb("E8FFF7"), 0.5)
M["phone"] = mat("PhoneBody", srgb("16181C"), 0.25, **{"Metallic": 0.6})
M["screen"] = mat("PhoneScreen", srgb("0B2A22"), 0.05, **{"Emission Color": (*srgb("3CE0AE"), 1), "Emission Strength": 1.2})
M["sclera"] = mat("Sclera", srgb("EEE9E4"), 0.15, **{"Coat Weight": 1.0})

# Eye material: pupil / iris / sclera from distance to the front of the eyeball
def eye_material():
    m = bpy.data.materials.new("Eye"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.05
    b.inputs["Coat Weight"].default_value = 1.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    d = nt.nodes.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"
    d.inputs[1].default_value = (0, -1, 0)  # front of a unit eyeball (scaled object)
    nt.links.new(tc.outputs["Object"], d.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); r = cr.color_ramp
    r.interpolation = "EASE"
    stops = [(0.0, "050403"), (0.2, "050403"), (0.25, "7A4E2A"), (0.5, "4A2C17"), (0.62, "1E1008"), (0.68, "D8D0C8")]
    r.elements[0].position = stops[0][0]; r.elements[0].color = (*srgb(stops[0][1]), 1)
    r.elements[1].position = stops[-1][0]; r.elements[1].color = (*srgb(stops[-1][1]), 1)
    for pos, col in stops[1:-1]:
        e = r.elements.new(pos); e.color = (*srgb(col), 1)
    nt.links.new(d.outputs["Value"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    return m
M["eye"] = eye_material()

body.data.materials.append(M["skin"])
def paint_face():
    P = coords(body)
    front = P[:, 1]
    lip = np.exp(-((P[:, 0] / 0.022) ** 2) - (((P[:, 2] - 1.623) / 0.011) ** 2)) * (front < -0.13)
    cheek = sum(np.exp(-(((P[:, 0] - sx) / 0.03) ** 2) - (((P[:, 2] - 1.655) / 0.025) ** 2)) for sx in (0.045, -0.045)) * (front < -0.09)
    att = body.data.color_attributes.new("face", "FLOAT_COLOR", "POINT")
    cols = np.zeros((len(P), 4)); cols[:, 0] = np.clip(lip, 0, 1); cols[:, 1] = np.clip(cheek, 0, 1); cols[:, 3] = 1
    att.data.foreach_set("color", cols.ravel())
    nt = M["skin"].node_tree; b = nt.nodes["Principled BSDF"]
    an = nt.nodes.new("ShaderNodeAttribute"); an.attribute_name = "face"
    sep = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(an.outputs["Color"], sep.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = "RGBA"
    m1.inputs["A"].default_value = (*srgb("B98262"), 1); m1.inputs["B"].default_value = (*srgb("B0705F"), 1)
    nt.links.new(sep.outputs[1], m1.inputs["Factor"])
    m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"
    nt.links.new(m1.outputs["Result"], m2.inputs["A"]); m2.inputs["B"].default_value = (*srgb("9A5548"), 1)
    nt.links.new(sep.outputs[0], m2.inputs["Factor"])
    nt.links.new(m2.outputs["Result"], b.inputs["Base Color"])


# ---------------------------------------------------------------- segments / labels
FT = lambda s: (V(f"{s}-finger-3-4") if f"{s}-finger-3-4" in J else V(f"{s}-hand") + (V(f"{s}-hand") - V(f"{s}-elbow")).normalized() * 0.17)
SEG = {
    "LowerTorso": [(V("pelvis"), V("spine-2")), (V("pelvis"), V("l-upper-leg")), (V("pelvis"), V("r-upper-leg"))],
    "UpperTorso": [(V("spine-2"), V("neck")), (V("l-clavicle"), V("l-shoulder")), (V("r-clavicle"), V("r-shoulder"))],
    "Head": [(V("neck"), V("head-2"))],
}
for s, S in (("l", "Left"), ("r", "Right")):
    SEG[f"{S}UpperArm"] = [(V(f"{s}-shoulder"), V(f"{s}-elbow"))]
    SEG[f"{S}LowerArm"] = [(V(f"{s}-elbow"), V(f"{s}-hand"))]
    SEG[f"{S}Hand"] = [(V(f"{s}-hand"), FT(s))]
    SEG[f"{S}UpperLeg"] = [(V(f"{s}-upper-leg"), V(f"{s}-knee"))]
    SEG[f"{S}LowerLeg"] = [(V(f"{s}-knee"), V(f"{s}-ankle"))]
    SEG[f"{S}Foot"] = [(V(f"{s}-ankle"), V(f"{s}-foot-2"))]
NAMES = list(SEG)

def seg_dist(P, a, b):
    a, b = np.array(a), np.array(b)
    ab = b - a
    t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1), t

def dist_matrix(P):
    D = np.full((len(P), len(NAMES)), 1e9)
    T = np.zeros((len(P), len(NAMES)))
    for j, n in enumerate(NAMES):
        for a, b in SEG[n]:
            d, t = seg_dist(P, a, b)
            better = d < D[:, j]
            D[better, j] = d[better]; T[better, j] = t[better]
    return D, T

def coords(ob):
    a = np.zeros(len(ob.data.vertices) * 3)
    ob.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)

def set_coords(ob, P):
    ob.data.vertices.foreach_set("co", P.ravel()); ob.data.update()

def normals(ob):
    a = np.zeros(len(ob.data.vertices) * 3)
    ob.data.vertices.foreach_get("normal", a)
    return a.reshape(-1, 3)

def edges(ob):
    e = np.zeros(len(ob.data.edges) * 2, dtype=int)
    ob.data.edges.foreach_get("vertices", e)
    return e.reshape(-1, 2)

def smooth(ob, iters, factor=0.5, mask=None):
    P = coords(ob); E = edges(ob)
    for _ in range(iters):
        acc = np.zeros_like(P); cnt = np.zeros(len(P))
        np.add.at(acc, E[:, 0], P[E[:, 1]]); np.add.at(acc, E[:, 1], P[E[:, 0]])
        np.add.at(cnt, E[:, 0], 1); np.add.at(cnt, E[:, 1], 1)
        avg = acc / np.maximum(cnt, 1)[:, None]
        f = factor if mask is None else factor * mask
        P = P + (avg - P) * (f[:, None] if mask is not None else f)
    set_coords(ob, P)

BP = coords(body)
paint_face()
BD, BT = dist_matrix(BP)
BL = np.array(NAMES)[BD.argmin(1)]

def submesh(name, keep):
    me = body.data.copy(); me.name = name
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep[v.index]], context="VERTS")
    bm.to_mesh(me); bm.free(); me.materials.clear()
    return ob

z = BP[:, 2]
isin = lambda *ns: np.isin(BL, ns)
arms = isin("LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm")
torso = isin("LowerTorso", "UpperTorso")
HEM, COLLAR = 0.83, 1.50
ank = V("l-ankle").z
legs = isin("LeftUpperLeg", "RightUpperLeg", "LeftLowerLeg", "RightLowerLeg")
NECK = V("neck")
rad = np.hypot(BP[:, 0], BP[:, 1] - NECK.y)
neckhole = (z > 1.43) & (rad < 0.068 + np.clip(z - 1.43, 0, None) * 0.25)
hoodie_keep = ((torso | legs) & (z > HEM) & ~neckhole & (z < 1.56)) | arms
pants_keep = (isin("LowerTorso") & (z < 1.02)) | (legs & (z > ank + 0.045))
shoe_keep = isin("LeftFoot", "RightFoot") | (legs & (z < ank + 0.07))

# ---------------------------------------------------------------- clothing shells
def shell(name, keep, offset_fn, material, smooth_iters, thick):
    ob = submesh(name, keep)
    smooth(ob, smooth_iters, 0.5)
    ob.data.update()
    P = coords(ob); N = normals(ob)
    D, _ = dist_matrix(P); L = np.array(NAMES)[D.argmin(1)]
    set_coords(ob, P + N * offset_fn(P, L)[:, None])
    smooth(ob, 2, 0.3)
    ob.data.materials.append(material)
    for p in ob.data.polygons: p.use_smooth = True
    s = ob.modifiers.new("Thickness", "SOLIDIFY"); s.thickness = thick; s.offset = 1
    return ob

def hoodie_off(P, L):
    zz = P[:, 2]
    base = np.where(np.isin(L, ["LowerTorso", "UpperTorso"]), 0.024, 0.02)
    belly = np.clip((1.25 - zz) / 0.35, 0, 1) * 0.014        # looser at the bottom
    back = np.clip(P[:, 1] / 0.12, 0, 1) * 0.006
    return base + belly + back
hoodie = shell("ChatGLT_Hoodie", hoodie_keep, hoodie_off, M["hoodie"], 6, 0.006)
pants = shell("ChatGLT_Pants", pants_keep, lambda P, L: 0.015 + np.clip((0.6 - P[:, 2]) / 0.5, 0, 1) * 0.008,
              M["pants"], 5, 0.005)
shoes = shell("ChatGLT_Shoes", shoe_keep, lambda P, L: np.full(len(P), 0.017), M["shoe"], 12, 0.004)
# chunky sneaker sole: flatten the bottom and give it its own material
P = coords(shoes); low = P[:, 2] < 0.04
P[low, 2] = np.maximum(P[low, 2] - 0.012, 0.0); set_coords(shoes, P)
shoes.data.materials.append(M["sole"])
shoes.data.materials.append(M["accent"])
for p in shoes.data.polygons:
    if p.center.z < 0.032: p.material_index = 1
    elif p.center.z < 0.048 and abs(p.normal.z) < 0.6: p.material_index = 2

# --- body: hide skin that is fully under clothes (saves triangles, no poke-through)
lowarm_t = np.where(isin("LeftLowerArm"), BT[:, NAMES.index("LeftLowerArm")],
                    np.where(isin("RightLowerArm"), BT[:, NAMES.index("RightLowerArm")], 0))
deep = (((torso | legs) & (z > HEM + 0.04) & ~neckhole & (rad > 0.1)) | (arms & (lowarm_t < 0.85))
        | (legs & (z > ank + 0.09)) | (isin("LowerTorso") & (z < 1.0))
        | (isin("LeftFoot", "RightFoot") & (z < ank - 0.02)))
bm = bmesh.new(); bm.from_mesh(body.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(deep[v.index] for v in f.verts)], context="FACES_ONLY")
bm.to_mesh(body.data); bm.free()

# rib cuffs + hem band: assign rib material to faces near the open edges
hoodie.data.materials.append(M["hoodie_rib"])
for p in hoodie.data.polygons:
    c = p.center
    D, T = dist_matrix(np.array([c]))
    lab = NAMES[D.argmin()]
    if c.z < HEM + 0.05 or ("LowerArm" in lab and T[0, D.argmin()] > 0.82):
        p.material_index = 1

def add_object(name, me_or_curve, material=None):
    ob = bpy.data.objects.new(name, me_or_curve); bpy.context.scene.collection.objects.link(ob)
    if material: ob.data.materials.append(material)
    return ob

def to_mesh(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    new = bpy.data.objects.new(ob.name, me); bpy.context.scene.collection.objects.link(new)
    new.matrix_world = ob.matrix_world
    bpy.data.objects.remove(ob)
    return new

def tube(name, pts, radius, material, radii=None, res=6):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = radius; cu.bevel_resolution = 2; cu.use_fill_caps = True
    sp = cu.splines.new("POLY" if len(pts) < 3 else "NURBS"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
        if radii: sp.points[i].radius = radii[i]
    if len(pts) >= 3:
        sp.use_endpoint_u = True; sp.order_u = 3; sp.resolution_u = res
    ob = add_object(name, cu, material)
    return to_mesh(ob)

# hood bunched around the neck
bpy.ops.mesh.primitive_torus_add(major_radius=0.09, minor_radius=0.02, major_segments=40, minor_segments=14,
                                 location=(0, V("neck").y + 0.02, 1.47), rotation=(math.radians(-18), 0, 0))
hood = bpy.context.active_object; hood.name = "ChatGLT_Hood"
hood.scale = (1.15, 1.0, 0.75)
bpy.ops.object.transform_apply(scale=True, rotation=True, location=False)
mw = hood.matrix_world
for v in hood.data.vertices:             # fold of the hood hangs lower + bulkier at the back
    w = mw @ v.co
    back = max(0.0, (w.y - hood.location.y) / 0.1)
    v.co.z -= back * 0.035; v.co.y += back * 0.02
bm = bmesh.new(); bm.from_mesh(hood.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if (mw @ v.co).y < hood.location.y - 0.03], context="VERTS")
bm.to_mesh(hood.data); bm.free()
for p in hood.data.polygons: p.use_smooth = True
hood.data.materials.append(M["hoodie"])

# raycast helper against the hoodie (for pocket, strings, emblem)
bpy.context.view_layer.update()
from mathutils.bvhtree import BVHTree
def hit(obj, origin, direction=(0, 1, 0)):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    tree = BVHTree.FromObject(obj, dg)
    loc, nor, _, _ = tree.ray_cast(Vector(origin), Vector(direction).normalized())
    if loc is None:
        print("raycast miss", obj.name, origin)
    return (loc, nor)

# kangaroo pocket: a grid conformed onto the hoodie front
bpy.ops.mesh.primitive_grid_add(x_subdivisions=16, y_subdivisions=8, size=1, location=(0, -0.4, 0.93),
                                rotation=(math.radians(90), 0, 0))
pocket = bpy.context.active_object; pocket.name = "ChatGLT_Pocket"
pocket.scale = (0.27, 0.14, 1); bpy.ops.object.transform_apply(scale=True, rotation=True)
for v in pocket.data.vertices:           # trapezoid shape, narrower at the top
    k = (v.co.z - 0.93) / 0.07
    v.co.x *= 1 - 0.12 * max(k, 0)
sw = pocket.modifiers.new("wrap", "SHRINKWRAP"); sw.target = hoodie; sw.wrap_method = "PROJECT"
sw.use_project_y = True; sw.use_negative_direction = True; sw.use_positive_direction = True; sw.offset = 0.004
so = pocket.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.004
pocket.data.materials.append(M["hoodie"])
pocket = to_mesh(pocket)
for p in pocket.data.polygons: p.use_smooth = True

# drawstrings
for sx in (-0.035, 0.035):
    top, _ = hit(hoodie, (sx, -0.5, COLLAR - 0.04))
    if top is None: continue
    pts = [top + Vector((0, -0.006, 0)), top + Vector((sx * 0.1, -0.012, -0.07)), top + Vector((sx * 0.15, -0.018, -0.14))]
    tube("ChatGLT_String", [tuple(p) for p in pts], 0.0028, M["white"])

# knot emblem (trefoil) on the chest
emb_c, emb_n = hit(hoodie, (0, -0.5, 1.30))
pts = []
for i in range(64):
    t = 2 * math.pi * i / 64
    x = math.sin(t) + 2 * math.sin(2 * t); y = math.cos(t) - 2 * math.cos(2 * t); zz = -math.sin(3 * t)
    pts.append(Vector((x * 0.012, -0.008 + zz * 0.0025, y * 0.012)) + emb_c)
cu = bpy.data.curves.new("knot", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0032; cu.bevel_resolution = 2
sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1)
for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
sp.use_cyclic_u = True; sp.order_u = 4; sp.resolution_u = 4
emblem = to_mesh(add_object("ChatGLT_Emblem", cu, M["white"]))

# ---------------------------------------------------------------- head: eyes, brows, hair
eye_objs = []
for s in ("l", "r"):
    lid = (V(f"{s}-upperlid") + V(f"{s}-lowerlid")) / 2
    c = lid + Vector((0, 0.0215, -0.001))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1, location=c)
    e = bpy.context.active_object; e.name = f"ChatGLT_Eye_{s.upper()}"; e.scale = (0.0122,) * 3
    for p in e.data.polygons: p.use_smooth = True
    e.data.materials.append(M["eye"]); eye_objs.append(e)
    r0 = 0.0122 * 1.06
    lash = []
    for a in np.linspace(-62, 62, 11):
        ar, el = math.radians(a), math.radians(30 - 6 * (abs(a) / 62) ** 2)
        lash.append(tuple(c + Vector((math.sin(ar) * math.cos(el), -math.cos(ar) * math.cos(el), math.sin(el))) * r0))
    eye_objs.append(tube(f"ChatGLT_Lash_{s.upper()}", lash, 0.0011, M["brow"],
                         [0.6 + 0.6 * math.sin(math.pi * i / 10) for i in range(11)]))
    low = []
    for a in np.linspace(-55, 55, 9):
        ar, el = math.radians(a), math.radians(-24)
        low.append(tuple(c + Vector((math.sin(ar) * math.cos(el), -math.cos(ar) * math.cos(el), math.sin(el))) * r0))
    eye_objs.append(tube(f"ChatGLT_LowLid_{s.upper()}", low, 0.0009, M["skin"]))

for s, sign in (("l", 1), ("r", -1)):
    ex = V(f"{s}-eye").x
    pts, radii = [], []
    for i in range(8):
        u = i / 7
        x = sign * (abs(ex) - 0.019 + u * 0.044)
        zz = V(f"{s}-upperlid").z + 0.017 + 0.006 * math.sin(math.pi * min(u * 1.3, 1)) - 0.004 * u
        p, _ = hit(body, (x, -0.5, zz))
        if p is not None:
            pts.append(tuple(p + Vector((0, -0.0015, 0)))); radii.append(1.25 - 0.75 * u)
    tube(f"ChatGLT_Brow_{s.upper()}", pts, 0.0028, M["brow"], radii)

# hair cap
hz, hy, hx = BP[:, 2], BP[:, 1], np.abs(BP[:, 0])
head = isin("Head")
ear = (hx > 0.062) & (hz > 1.60) & (hz < 1.725) & (hy > -0.075) & (hy < 0.012)
scalp = head & ~ear & (((hy < -0.085) & (hz > 1.752)) | ((hy >= -0.085) & (hy < -0.035) & (hz > 1.715))
                       | ((hy >= -0.035) & (hz > 1.64)))
cap = submesh("ChatGLT_Hair", scalp)
smooth(cap, 3, 0.4)
P = coords(cap); N = normals(cap)
top = np.clip((P[:, 2] - 1.70) / 0.10, 0, 1)
set_coords(cap, P + N * (0.005 + 0.03 * top)[:, None])
tex = bpy.data.textures.new("hairnoise", "CLOUDS"); tex.noise_scale = 0.012; tex.noise_depth = 2
dm = cap.modifiers.new("Texture", "DISPLACE"); dm.texture = tex; dm.strength = 0.007; dm.mid_level = 0.5
cap = to_mesh(cap)
smooth(cap, 1, 0.3)
for p in cap.data.polygons: p.use_smooth = True
cap.data.materials.append(M["hair"])
bpy.context.view_layer.update()

# hair tufts: tapered 4-sided clumps scattered over the top, swept forward/up
bm = bmesh.new()
polys = [p for p in cap.data.polygons]
areas = np.array([p.area for p in polys]); areas /= areas.sum()
for idx in rng.choice(len(polys), 1800, p=areas):
    p = polys[idx]
    n = Vector(p.normal); c = Vector(p.center)
    topness = min(max((c.z - 1.70) / 0.09, 0.0), 1.0)
    if c.y < -0.03 and c.z > 1.72:
        sweep = Vector((0.15 * (1 if c.x > 0 else -1), -0.7, 0.55))      # front: up and forward
    else:
        sweep = Vector((0.4 * (1 if c.x > 0 else -1), 0.35, -0.6))       # sides/back: down and back
    tang = (sweep - n * sweep.dot(n)).normalized()
    d = (tang * 0.95 + n * (0.03 + 0.08 * topness)).normalized()
    length = random.uniform(0.026, 0.05) * (0.3 + 0.7 * topness)
    r = random.uniform(0.0026, 0.004)
    base = c - n * 0.002
    u = d.cross(n).normalized(); w = d.cross(u)
    ring = [bm.verts.new(base + u * math.cos(a) * r + w * math.sin(a) * r * 0.45)
            for a in np.linspace(0, 2 * math.pi, 5)[:-1]]
    tip = bm.verts.new(base + d * length + n * random.uniform(-0.002, 0.003))
    for i in range(4):
        bm.faces.new((ring[i], ring[(i + 1) % 4], tip))
tme = bpy.data.meshes.new("ChatGLT_HairTufts"); bm.to_mesh(tme); bm.free()
tufts = add_object("ChatGLT_HairTufts", tme, M["hair"])
for p in tme.polygons: p.use_smooth = True

# headphones: find the sides of the head, then band + cups
ear_z, ear_y = V("l-eye").z - 0.012, V("head").y + 0.005
cups = []
side_x = {}
for s, sign in (("l", 1), ("r", -1)):
    p, _ = hit(body, (sign * 0.5, ear_y, ear_z), (-sign, 0, 0))
    sx = abs(p.x) if p is not None else 0.075
    side_x[s] = sx
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.043, depth=0.03,
                                        location=(sign * (sx + 0.022), ear_y, ear_z), rotation=(0, math.radians(90), 0))
    cup = bpy.context.active_object; cup.name = f"ChatGLT_Cup_{s.upper()}"
    bv = cup.modifiers.new("b", "BEVEL"); bv.width = 0.008; bv.segments = 4
    cup.data.materials.append(M["plastic"]); cup = to_mesh(cup)
    for f in cup.data.polygons: f.use_smooth = True
    bpy.ops.mesh.primitive_torus_add(major_radius=0.034, minor_radius=0.011, major_segments=32, minor_segments=10,
                                     location=(sign * (sx + 0.006), ear_y, ear_z), rotation=(0, math.radians(90), 0))
    cush = bpy.context.active_object; cush.name = f"ChatGLT_Cushion_{s.upper()}"
    cush.data.materials.append(M["cushion"])
    for f in cush.data.polygons: f.use_smooth = True
    bpy.ops.mesh.primitive_torus_add(major_radius=0.043, minor_radius=0.0035, major_segments=32, minor_segments=8,
                                     location=(sign * (sx + 0.038), ear_y, ear_z), rotation=(0, math.radians(90), 0))
    ring = bpy.context.active_object; ring.name = f"ChatGLT_CupRing_{s.upper()}"
    ring.data.materials.append(M["accent"])
    cups += [cup, cush, ring]
hair_top = max(v.co.z for v in cap.data.vertices) + 0.022
lx, rx = side_x["l"] + 0.03, side_x["r"] + 0.03
band_pts = [(-rx, ear_y, ear_z + 0.03), (-rx - 0.004, ear_y, ear_z + 0.09), (-0.07, ear_y, hair_top - 0.012),
            (0, ear_y, hair_top + 0.004), (0.07, ear_y, hair_top - 0.012), (lx + 0.004, ear_y, ear_z + 0.09), (lx, ear_y, ear_z + 0.03)]
band = tube("ChatGLT_Headband", band_pts, 0.0085, M["plastic"], res=10)

# phone (parented to the right hand later)
bpy.ops.mesh.primitive_cube_add(size=1)
phone = bpy.context.active_object; phone.name = "ChatGLT_Phone"
phone.scale = (0.072, 0.0085, 0.15); bpy.ops.object.transform_apply(scale=True)
bv = phone.modifiers.new("b", "BEVEL"); bv.width = 0.004; bv.segments = 3
phone.data.materials.append(M["phone"]); phone.data.materials.append(M["screen"])
phone = to_mesh(phone)
for p in phone.data.polygons:
    if p.normal.y < -0.9: p.material_index = 1

# ---------------------------------------------------------------- rig (Roblox R15 bone names)
arm_data = bpy.data.armatures.new("ChatGLT_Rig")
rig = bpy.data.objects.new("ChatGLT_Rig", arm_data); bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_data.edit_bones
def bone(name, head, tail, parent=None, roll=0.0):
    b = eb.new(name); b.head = head; b.tail = tail; b.roll = roll
    if parent: b.parent = eb[parent]
    return b
pel = V("pelvis")
bone("HumanoidRootPart", Vector((0, 0, pel.z)), Vector((0, 0, pel.z + 0.12)))
bone("LowerTorso", Vector((0, pel.y, pel.z)), V("spine-2"), "HumanoidRootPart")
bone("UpperTorso", V("spine-2"), V("neck"), "LowerTorso")
bone("Head", V("neck"), V("head-2"), "UpperTorso")
for s, S in (("l", "Left"), ("r", "Right")):
    bone(f"{S}UpperArm", V(f"{s}-shoulder"), V(f"{s}-elbow"), "UpperTorso")
    bone(f"{S}LowerArm", V(f"{s}-elbow"), V(f"{s}-hand"), f"{S}UpperArm")
    bone(f"{S}Hand", V(f"{s}-hand"), FT(s), f"{S}LowerArm")
    bone(f"{S}UpperLeg", V(f"{s}-upper-leg"), V(f"{s}-knee"), "LowerTorso")
    bone(f"{S}LowerLeg", V(f"{s}-knee"), V(f"{s}-ankle"), f"{S}UpperLeg")
    bone(f"{S}Foot", V(f"{s}-ankle"), V(f"{s}-foot-2"), f"{S}LowerLeg")
bpy.ops.object.mode_set(mode="OBJECT")

# ---------------------------------------------------------------- skinning
def skin(ob, rigid=None, sharp=8):
    ob.parent = rig
    mod = ob.modifiers.new("Armature", "ARMATURE"); mod.object = rig
    for n in NAMES: ob.vertex_groups.new(name=n)
    if rigid:
        ob.vertex_groups[rigid].add(range(len(ob.data.vertices)), 1.0, "REPLACE"); return
    P = coords(ob) @ np.array(ob.matrix_world.to_3x3()).T + np.array(ob.matrix_world.translation)
    D, _ = dist_matrix(P)
    W = 1.0 / np.maximum(D, 1e-4) ** sharp
    top = np.argsort(-W, axis=1)[:, :3]
    for i in range(len(P)):
        w = W[i, top[i]]; w = w / w.sum()
        for j, ww in zip(top[i], w):
            if ww > 0.01: ob.vertex_groups[NAMES[j]].add([i], float(ww), "REPLACE")

for ob in (body, hoodie, pants, shoes, hood, pocket, emblem):
    skin(ob)
for ob in [o for o in bpy.data.objects if o.name.startswith("ChatGLT_String")]:
    skin(ob, "UpperTorso")
for ob in eye_objs + cups + [cap, tufts, band] + [o for o in bpy.data.objects if o.name.startswith("ChatGLT_Brow")]:
    skin(ob, "Head")

# phone in the right hand: palm side, along the fingers
rh, rf = V("r-hand"), FT("r")
along = (rf - rh).normalized()
phone.matrix_world = Matrix.Translation(rh + along * 0.07 + Vector((0.012, -0.01, 0.0))) @ \
    along.to_track_quat("Z", "Y").to_matrix().to_4x4()
skin(phone, "RightHand")

# subdivision for renders (export turns it off)
for ob in (body, hoodie, pants, shoes, hood, pocket, cap):
    sd = ob.modifiers.new("Subdiv", "SUBSURF"); sd.levels = 1; sd.render_levels = 1
    # keep armature first so the smooth surface follows the pose
    bpy.context.view_layer.objects.active = ob

# ---------------------------------------------------------------- animation helpers
pb = rig.pose.bones
REST = {b.name: b.bone.matrix_local.to_quaternion() for b in pb}
DIR = {b.name: (b.bone.tail_local - b.bone.head_local).normalized() for b in pb}
ORDER = ["HumanoidRootPart", "LowerTorso", "UpperTorso", "Head",
         "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm", "RightLowerArm", "RightHand",
         "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "RightUpperLeg", "RightLowerLeg", "RightFoot"]
PARENT = {b.name: (b.parent.name if b.parent else None) for b in pb}
Q = lambda axis, deg: Quaternion(Vector(axis), math.radians(deg))
I = Quaternion()

def apply_pose(spec, frame, root_z=0.0):
    """spec[bone] = ('rot', quat) world-delta on top of the parent, or ('aim', world_dir)."""
    world = {}
    for n in ORDER:
        par = world.get(PARENT[n], I)
        kind, val = spec.get(n, ("rot", I))
        if kind == "aim":
            cur = par @ DIR[n]
            Wq = cur.rotation_difference(Vector(val).normalized()) @ par
        elif kind == "abs":
            Wq = val
        else:
            Wq = val @ par
        world[n] = Wq
        local = REST[n].inverted() @ par.inverted() @ Wq @ REST[n]
        pb[n].rotation_mode = "QUATERNION"
        pb[n].rotation_quaternion = local
        pb[n].keyframe_insert("rotation_quaternion", frame=frame)
    pb["HumanoidRootPart"].location = (0, root_z, 0)
    pb["HumanoidRootPart"].keyframe_insert("location", frame=frame)

def new_action(name):
    rig.animation_data_create()
    rig.animation_data.action = None
    return name

def finish_action(name, cyclic=True):
    act = rig.animation_data.action; act.name = name; act.use_fake_user = True
    if cyclic:
        for fc in getattr(act, "fcurves", []) or []:
            fc.modifiers.new("CYCLES")
    return act

sh, el = V("r-shoulder"), None
def talk_arm(t=0.0):
    # elbow out and down, hand at the right ear holding the phone
    elbow = Vector((-0.30, -0.12, 1.24 + 0.01 * math.sin(t)))
    hand = Vector((-0.115, -0.07, 1.62))
    return {"RightUpperArm": ("aim", elbow - V("r-shoulder")),
            "RightLowerArm": ("aim", hand - elbow),
            "RightHand": ("aim", Vector((0.25, -0.1, 1.0)))}

def relaxed_left(swing=0.0):
    return {"LeftUpperArm": ("rot", Q((1, 0, 0), swing) @ Q((0, 1, 0), 33)),
            "LeftLowerArm": ("rot", Q((1, 0, 0), -15 + min(swing, 0) * 0.8)),
            "LeftHand": ("rot", I)}

def legs_neutral():
    out = {}
    for s, S, sign in (("l", "Left", 1), ("r", "Right", -1)):
        knee = Vector((sign * 0.13, -0.03, V("l-knee").z)); ankle = Vector((sign * 0.14, 0.0, V("l-ankle").z))
        out[f"{S}UpperLeg"] = ("aim", knee - V(f"{s}-upper-leg"))
        out[f"{S}LowerLeg"] = ("aim", ankle - knee)
        out[f"{S}Foot"] = ("abs", I)
    return out

bpy.context.scene.render.fps = 30

# 1) TalkIdle: phone at ear, nodding, breathing, weight shift (2 s loop)
new_action("TalkIdle")
for f in range(0, 61, 5):
    t = 2 * math.pi * f / 60
    spec = legs_neutral()
    spec.update(talk_arm(t)); spec.update(relaxed_left())
    spec["LowerTorso"] = ("rot", Q((0, 1, 0), 2.0 * math.sin(t)))
    spec["UpperTorso"] = ("rot", Q((1, 0, 0), -1.5 * math.sin(2 * t)) @ Q((0, 1, 0), -2.5 * math.sin(t)))
    spec["Head"] = ("rot", Q((1, 0, 0), 5 * math.sin(3 * t)) @ Q((0, 1, 0), -8) @ Q((0, 0, 1), 6 * math.sin(t)))
    apply_pose(spec, f, 0.004 * math.sin(2 * t))
finish_action("TalkIdle")

# 2) Walk: still talking on the phone, left arm swinging (1 s loop, 30 frames)
new_action("Walk")
for f in range(0, 31, 2):
    ph = 2 * math.pi * f / 30
    spec = {}
    for S, sgn in (("Left", 1), ("Right", -1)):
        thigh = -24 * math.cos(ph) * sgn
        knee = 8 + 42 * max(0.0, -math.sin(ph) * sgn)
        spec[f"{S}UpperLeg"] = ("rot", Q((1, 0, 0), thigh) @ Q((0, 1, 0), 3 * sgn))
        spec[f"{S}LowerLeg"] = ("rot", Q((1, 0, 0), knee))
        spec[f"{S}Foot"] = ("abs", Q((1, 0, 0), min(0.0, thigh * 0.4) if thigh < 0 else thigh * 0.25))
    spec.update(talk_arm(ph)); spec.update(relaxed_left(20 * math.cos(ph)))
    spec["LowerTorso"] = ("rot", Q((0, 0, 1), -5 * math.cos(ph)) @ Q((1, 0, 0), -4))
    spec["UpperTorso"] = ("rot", Q((0, 0, 1), 8 * math.cos(ph)))
    spec["Head"] = ("rot", Q((0, 0, 1), -4 * math.cos(ph)) @ Q((0, 1, 0), -6))
    apply_pose(spec, f, -0.018 * math.cos(2 * ph))
finish_action("Walk")

# 3) Hit: knocked back, phone flies up, drops to his knees (45 frames, no loop)
new_action("Hit")
keys = {
    0: dict(back=0, head=0, arms=0, knees=0, drop=0.0),
    5: dict(back=-22, head=-25, arms=60, knees=10, drop=-0.02),
    14: dict(back=-10, head=-10, arms=40, knees=40, drop=-0.15),
    26: dict(back=15, head=20, arms=10, knees=88, drop=-0.46),
    45: dict(back=30, head=35, arms=-5, knees=92, drop=-0.48),
}
for f, k in keys.items():
    spec = {}
    for s, S, sgn in (("l", "Left", 1), ("r", "Right", -1)):
        spec[f"{S}UpperLeg"] = ("rot", Q((1, 0, 0), -k["knees"] * 0.15) @ Q((0, 1, 0), 4 * sgn))
        spec[f"{S}LowerLeg"] = ("rot", Q((1, 0, 0), k["knees"]))
        spec[f"{S}Foot"] = ("abs", Q((1, 0, 0), k["knees"] * 0.9))
        spec[f"{S}UpperArm"] = ("rot", Q((1, 0, 0), -k["arms"]) @ Q((0, 1, 0), 33 * sgn))
        spec[f"{S}LowerArm"] = ("rot", Q((1, 0, 0), -20 - k["arms"] * 0.5))
    spec["LowerTorso"] = ("rot", Q((1, 0, 0), k["back"] * 0.3))
    spec["UpperTorso"] = ("rot", Q((1, 0, 0), k["back"]))
    spec["Head"] = ("rot", Q((1, 0, 0), k["head"]))
    apply_pose(spec, f, k["drop"])
finish_action("Hit", cyclic=False)

rig.animation_data.action = bpy.data.actions["TalkIdle"]
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/ChatGLT.blend")
tris = 0
for o in bpy.data.objects:
    if o.type == "MESH":
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
print("BUILD OK objects:", len(bpy.data.objects), "base triangles:", tris)

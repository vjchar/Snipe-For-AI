"""Core helpers for the Snipe For AI environment pipeline.

Conventions
-----------
* 1 Blender unit = 1 Roblox stud.  Blender is Z-up; FBX export converts to Roblox Y-up.
* Every build script starts from an empty scene (``reset``), so reruns never duplicate
  objects or materials.  Generation is deterministic (fixed random seeds).
* Repeated kit pieces share one mesh datablock (``kit_mesh`` cache) -> linked duplicates.
* Name prefixes:  SM_ static mesh, ANIM_ animated assembly part, COL_ collision proxy,
  MK_ gameplay/cinematic marker (empty), CAM_ camera, LGT_ light.
"""
import math
import random
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

TAU = math.tau


def reset(seed=1):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(seed)
    _KIT.clear()


# ------------------------------------------------------------------ collections
def coll(path):
    """Get or create a nested collection, e.g. coll('NexusPrime/Plaza')."""
    parent = bpy.context.scene.collection
    for name in path.split("/"):
        c = bpy.data.collections.get(name)
        if c is None:
            c = bpy.data.collections.new(name)
            parent.children.link(c)
        parent = c
    return parent


_ACTIVE = ["Scene"]


class In:
    """Context manager: objects created inside go to the given collection path."""

    def __init__(self, path):
        self.path = path

    def __enter__(self):
        _ACTIVE.append(self.path)
        return coll(self.path)

    def __exit__(self, *a):
        _ACTIVE.pop()


def _link(ob):
    target = coll(_ACTIVE[-1]) if _ACTIVE[-1] != "Scene" else bpy.context.scene.collection
    target.objects.link(ob)
    return ob


# ------------------------------------------------------------------ mesh building
def mesh_from_bm(name, bm):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    return me


def obj(name, data, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), mat=None, smooth=False):
    ob = bpy.data.objects.new(name, data)
    ob.location = loc
    ob.rotation_euler = rot
    ob.scale = scale
    if mat is not None and data is not None and hasattr(data, "materials") and len(data.materials) == 0:
        data.materials.append(mat)
    if smooth and data is not None and hasattr(data, "polygons"):
        for p in data.polygons:
            p.use_smooth = True
    return _link(ob)


def empty(name, loc=(0, 0, 0), rot=(0, 0, 0), kind="PLAIN_AXES", size=2.0, props=None):
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_type = kind
    ob.empty_display_size = size
    ob.location = loc
    ob.rotation_euler = rot
    for k, v in (props or {}).items():
        ob[k] = v
    return _link(ob)


def bm_box(sx, sy, sz, bevel=0.0, segs=2, z0=False):
    """Box of size sx,sy,sz centred at origin (or sitting on z=0 when z0)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
        if z0:
            v.co.z += sz / 2
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=segs, profile=0.5, affect="EDGES",
                        clamp_overlap=True)
    return bm


def box(name, size, loc=(0, 0, 0), mat=None, bevel=0.0, segs=2, rot=(0, 0, 0), z0=False):
    me = mesh_from_bm(name, bm_box(*size, bevel=bevel, segs=segs, z0=z0))
    return obj(name, me, loc, rot, mat=mat, smooth=bevel > 0)


def bm_cyl(r1, r2, h, n=32, cap=True, z0=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=n, radius1=r1, radius2=r2, depth=h)
    if z0:
        for v in bm.verts:
            v.co.z += h / 2
    return bm


def cyl(name, r, h, loc=(0, 0, 0), mat=None, n=32, r2=None, rot=(0, 0, 0), bevel=0.0, z0=True):
    bm = bm_cyl(r, r if r2 is None else r2, h, n, z0=z0)
    if bevel > 0:
        edges = [e for e in bm.edges if not e.is_manifold or abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6]
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)
    return obj(name, mesh_from_bm(name, bm), loc, rot, mat=mat, smooth=True)


def bm_ring(r_in, r_out, h, n=64, a0=0.0, a1=TAU, z0=True):
    """Flat annulus (optionally an arc segment) extruded by h."""
    bm = bmesh.new()
    full = abs((a1 - a0) - TAU) < 1e-6
    steps = n if full else max(2, int(n * (a1 - a0) / TAU))
    rows = []
    for i in range(steps + (0 if full else 1)):
        a = a0 + (a1 - a0) * i / steps
        c, s = math.cos(a), math.sin(a)
        zb = 0 if z0 else -h / 2
        rows.append([bm.verts.new((c * r_in, s * r_in, zb)), bm.verts.new((c * r_out, s * r_out, zb)),
                     bm.verts.new((c * r_out, s * r_out, zb + h)), bm.verts.new((c * r_in, s * r_in, zb + h))])
    count = len(rows)
    for i in range(count if full else count - 1):
        a, b = rows[i], rows[(i + 1) % count]
        for k in range(4):
            bm.faces.new((a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4]))
    if not full:
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def ring(name, r_in, r_out, h, loc=(0, 0, 0), mat=None, n=64, a0=0.0, a1=TAU, rot=(0, 0, 0), z0=True):
    return obj(name, mesh_from_bm(name, bm_ring(r_in, r_out, h, n, a0, a1, z0)), loc, rot, mat=mat)


def torus(name, R, r, loc=(0, 0, 0), mat=None, rot=(0, 0, 0), n=64, m=12):
    bm = bmesh.new()
    grid = []
    for i in range(n):
        a = TAU * i / n
        row = []
        for j in range(m):
            b = TAU * j / m
            row.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a),
                                     r * math.sin(b))))
        grid.append(row)
    for i in range(n):
        for j in range(m):
            bm.faces.new((grid[i][j], grid[(i + 1) % n][j], grid[(i + 1) % n][(j + 1) % m], grid[i][(j + 1) % m]))
    return obj(name, mesh_from_bm(name, bm), loc, rot, mat=mat, smooth=True)


def prism(name, pts2d, h, loc=(0, 0, 0), mat=None, rot=(0, 0, 0), bevel=0.0):
    """Extrude an arbitrary 2D polygon (XY, counter-clockwise) up by h. Custom silhouettes."""
    bm = bmesh.new()
    bot = [bm.verts.new((x, y, 0)) for x, y in pts2d]
    top = [bm.verts.new((x, y, h)) for x, y in pts2d]
    bm.faces.new(bot[::-1]); bm.faces.new(top)
    n = len(pts2d)
    for i in range(n):
        bm.faces.new((bot[i], bot[(i + 1) % n], top[(i + 1) % n], top[i]))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)
    return obj(name, mesh_from_bm(name, bm), loc, rot, mat=mat, smooth=bevel > 0)


def loft_profile(name, profile, n=48, loc=(0, 0, 0), mat=None, a0=0.0, a1=TAU, rot=(0, 0, 0)):
    """Revolve a (radius, z) profile around Z -> domes, towers, reactor housings."""
    bm = bmesh.new()
    full = abs((a1 - a0) - TAU) < 1e-6
    steps = n
    cols = []
    for i in range(steps + (0 if full else 1)):
        a = a0 + (a1 - a0) * i / steps
        cols.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in profile])
    for i in range(len(cols) if full else len(cols) - 1):
        A, B = cols[i], cols[(i + 1) % len(cols)]
        for k in range(len(profile) - 1):
            try:
                bm.faces.new((A[k], B[k], B[k + 1], A[k + 1]))
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, mesh_from_bm(name, bm), loc, rot, mat=mat, smooth=True)


# ------------------------------------------------------------------ kit cache / instancing
_KIT = {}


def kit_mesh(key, builder):
    """Build a mesh once and share it between every placed copy (linked duplicates)."""
    if key not in _KIT:
        _KIT[key] = builder()
    return _KIT[key]


def place(name, mesh, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    return obj(name, mesh, loc, rot, scale)


def join_mesh(name, parts, mat_from_parts=True):
    """Merge several temporary objects into one mesh (one draw call / one Roblox MeshPart)."""
    bpy.context.view_layer.update()
    bm = bmesh.new()
    mats = []
    for p in parts:
        me = p.data
        for m in me.materials:
            if m not in mats:
                mats.append(m)
        tmp = bmesh.new()
        tmp.from_mesh(me)
        tmp.transform(p.matrix_world if p.parent is None else p.matrix_world)
        for f in tmp.faces:
            if me.materials:
                f.material_index = mats.index(me.materials[f.material_index])
        me2 = bpy.data.meshes.new("_tmp")
        tmp.to_mesh(me2); tmp.free()
        bm.from_mesh(me2)
        bpy.data.meshes.remove(me2)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out); bm.free()
    for m in mats:
        out.materials.append(m)
    for p in parts:
        old = p.data
        bpy.data.objects.remove(p)
        if old.users == 0:
            bpy.data.meshes.remove(old)
    return out


def polar(r, a, z=0.0, c=(0, 0)):
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z)


def look_rot(src, dst):
    return (Vector(dst) - Vector(src)).to_track_quat("-Z", "Y").to_euler()


def facing(a):
    """Z rotation so an object's -Y axis faces outward along angle a."""
    return (0, 0, a + math.pi / 2)


# ------------------------------------------------------------------ animation helpers
def key(ob, path, frame, value=None, interp="BEZIER"):
    if value is not None:
        setattr(ob, path, value)
    ob.keyframe_insert(path, frame=frame)
    ad = ob.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            if fc.data_path == path:
                for kp in fc.keyframe_points:
                    if int(kp.co.x) == frame:
                        kp.interpolation = interp


def _fcurves(action):
    """Blender 5 'layered' actions keep F-curves in channelbags; older ones on .fcurves."""
    out = []
    if hasattr(action, "layers") and action.layers:
        for layer in action.layers:
            for strip in layer.strips:
                for cb in getattr(strip, "channelbags", []):
                    out.extend(cb.fcurves)
    elif hasattr(action, "fcurves"):
        out.extend(action.fcurves)
    return out


def spin(ob, axis, turns_per_sec, start, end, fps=24):
    """Linear continuous rotation (cyclic) about local axis 'X'|'Y'|'Z'."""
    i = "XYZ".index(axis)
    r = list(ob.rotation_euler)
    key(ob, "rotation_euler", start, tuple(r), "LINEAR")
    r[i] += TAU * turns_per_sec * (end - start) / fps
    key(ob, "rotation_euler", end, tuple(r), "LINEAR")
    for fc in _fcurves(ob.animation_data.action):
        if fc.data_path == "rotation_euler":
            fc.modifiers.new("CYCLES")

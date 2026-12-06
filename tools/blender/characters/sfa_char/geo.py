"""Hard-surface character geometry primitives (bpy/bmesh).

The core idea: characters are built from *lofts* - superellipse cross-sections swept along a path - and
*shells* - partial lofts with real thickness that act as armour plates over an inner mechanical body.
Superellipse exponent p controls the language of a shape:  p<2 faceted/angular (Rogue Network),
p=2 round, p~2.5-3 sculpted ceramic (Neural Order), p>=4 industrial boxy (Code Collective).

All primitives take world-space points so a builder can construct one side with s=-1 and mirror it with
s=+1 simply by negating X; no object-level negative scale is ever used (keeps normals and FBX clean).
"""
import math
import bmesh
import bpy
from mathutils import Vector, Matrix

from sfa.core import obj, mesh_from_bm, TAU

V = Vector


def frame(d, ref=(0, 1, 0)):
    """Orthonormal (x, y) basis perpendicular to direction d. x follows `ref` as closely as possible."""
    d = V(d).normalized()
    r = V(ref)
    if abs(r.normalized().dot(d)) > 0.97:
        r = V((0, 0, 1)) if abs(d.z) < 0.9 else V((1, 0, 0))
    x = (r - d * r.dot(d)).normalized()
    return x, d.cross(x)


def se(a, rx, ry, p):
    c, s = math.cos(a), math.sin(a)
    e = 2.0 / p
    return math.copysign(abs(c) ** e, c) * rx, math.copysign(abs(s) ** e, s) * ry


def angle_of(d, ref, world_dir):
    """Ring angle at which a loft along d (basis from ref) faces world_dir."""
    x, y = frame(d, ref)
    w = V(world_dir)
    return math.atan2(w.dot(y), w.dot(x))


def _tangents(pts):
    out = []
    for i in range(len(pts)):
        a = pts[max(0, i - 1)]
        b = pts[min(len(pts) - 1, i + 1)]
        out.append((b - a).normalized())
    return out


def _rings(path, n, ref, a0, a1, grow=0.0):
    """path: [(pos, rx, ry, p[, ox, oy])]. Returns list of rings (lists of Vectors)."""
    pts = [V(k[0]) for k in path]
    tans = _tangents(pts)
    rings = []
    full = a0 is None
    for k, c, d in zip(path, pts, tans):
        rx, ry, p = k[1] + grow, k[2] + grow, k[3]
        ox, oy = (k[4], k[5]) if len(k) > 5 else (0.0, 0.0)
        x, y = frame(d, ref)
        ring = []
        cnt = n if full else n + 1
        for i in range(cnt):
            a = (TAU * i / n) if full else a0 + (a1 - a0) * i / n
            u, v = se(a, rx, ry, p)
            ring.append(c + x * (u + ox) + y * (v + oy))
        rings.append(ring)
    return rings


def loft(name, path, n=16, mat=None, ref=(0, 1, 0), caps=True, smooth=True):
    """Closed tube with optional flat caps."""
    rings = _rings(path, n, ref, None, None)
    bm = bmesh.new()
    vr = [[bm.verts.new(p) for p in r] for r in rings]
    for A, B in zip(vr, vr[1:]):
        for i in range(n):
            bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    if caps:
        for r, flip in ((vr[0], True), (vr[-1], False)):
            c = bm.verts.new(sum((v.co for v in r), V()) / len(r))
            for i in range(n):
                f = (r[i], r[(i + 1) % n], c)
                bm.faces.new(tuple(reversed(f)) if flip else f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, mesh_from_bm(name, bm), mat=mat, smooth=smooth)


def shell(name, path, a0, a1, thick, n=10, mat=None, ref=(0, 1, 0), smooth=True):
    """Armour plate: partial loft from angle a0..a1 with real thickness (inner surface = radii - thick)."""
    outer = _rings(path, n, ref, a0, a1)
    inner = _rings(path, n, ref, a0, a1, grow=-thick)
    bm = bmesh.new()
    O = [[bm.verts.new(p) for p in r] for r in outer]
    I = [[bm.verts.new(p) for p in r] for r in inner]
    m = n + 1
    for j in range(len(O) - 1):
        for i in range(n):
            bm.faces.new((O[j][i], O[j][i + 1], O[j + 1][i + 1], O[j + 1][i]))
            bm.faces.new((I[j][i], I[j + 1][i], I[j + 1][i + 1], I[j][i + 1]))
        for i in (0, m - 1):
            bm.faces.new((O[j][i], O[j + 1][i], I[j + 1][i], I[j][i]))
    for j in (0, len(O) - 1):
        for i in range(n):
            bm.faces.new((O[j][i], I[j][i], I[j][i + 1], O[j][i + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, mesh_from_bm(name, bm), mat=mat, smooth=smooth)


def shell_dir(name, path, world_dir, width_deg, thick, n=10, mat=None, ref=(0, 1, 0)):
    """Shell centred on a world direction (e.g. the front of a thigh) with angular width in degrees."""
    a, b = V(path[0][0]), V(path[-1][0])
    c = angle_of(b - a, ref, world_dir)
    w = math.radians(width_deg) / 2
    return shell(name, path, c - w, c + w, thick, n, mat, ref)


def seg_path(a, b, prof, p=2.0):
    """Path along a->b from profile [(t, rx, ry)] or [(t, rx, ry, ox, oy)]."""
    a, b = V(a), V(b)
    out = []
    for k in prof:
        pos = a.lerp(b, k[0])
        out.append((pos, k[1], k[2], p) + tuple(k[3:5]))
    return out


def obox(name, center, xa, ya, size, mat=None, bevel=0.0, segs=1):
    """Oriented box. xa/ya world axes (orthonormalised); size = (sx, sy, sz) full extents."""
    x = V(xa).normalized()
    z = x.cross(V(ya)).normalized()
    y = z.cross(x)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = V((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=segs, affect="EDGES",
                        profile=0.5, clamp_overlap=True)
    M = Matrix((x, y, z)).transposed().to_4x4()
    M.translation = V(center)
    bm.transform(M)
    return obj(name, mesh_from_bm(name, bm), mat=mat)


def cyl_ax(name, a, b, r, n=12, mat=None, r2=None, ref=(0, 1, 0), p=2.0):
    """Cylinder / cone between two points (piston rods, joint axles)."""
    r2 = r if r2 is None else r2
    return loft(name, [(V(a), r, r, p), (V(b), r2, r2, p)], n=n, mat=mat, ref=ref, smooth=True)


def ball(name, c, r, mat=None, seg=12, rings=8):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    bm.transform(Matrix.Translation(V(c)))
    return obj(name, mesh_from_bm(name, bm), mat=mat, smooth=True)


def octa(name, c, rx, ry, rz, mat=None, axes=None):
    """Elongated octahedron (crystal / reactor core). axes = (x, y, z) world vectors."""
    ax = axes or (V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)))
    c = V(c)
    bm = bmesh.new()
    pts = [c + ax[0] * rx, c - ax[0] * rx, c + ax[1] * ry, c - ax[1] * ry, c + ax[2] * rz, c - ax[2] * rz]
    v = [bm.verts.new(p) for p in pts]
    for a in (0, 1):
        for b in (2, 3):
            for t in (4, 5):
                try:
                    bm.faces.new((v[a], v[b], v[t]))
                except ValueError:
                    pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, mesh_from_bm(name, bm), mat=mat)


def arc_ring(name, c, normal, r_in, r_out, depth, a0, a1, n=16, mat=None, up=(0, 0, 1), p=2.0):
    """Flat ring segment (arc) lying in the plane with `normal`, extruded by depth along the normal."""
    nrm = V(normal).normalized()
    x, y = frame(nrm, up)
    c = V(c)
    bm = bmesh.new()
    rows = []
    for dz in (-depth / 2, depth / 2):
        row = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            for r in (r_in, r_out):
                u, v = se(a, r, r, p)
                row.append(bm.verts.new(c + x * u + y * v + nrm * dz))
        rows.append(row)
    full = abs((a1 - a0) - TAU) < 1e-6
    for i in range(n if not full else n):
        j = i + 1
        if full and j == n:
            j = 0
        A0, A1 = rows[0][2 * i], rows[0][2 * i + 1]
        B0, B1 = rows[0][2 * j], rows[0][2 * j + 1]
        C0, C1 = rows[1][2 * i], rows[1][2 * i + 1]
        D0, D1 = rows[1][2 * j], rows[1][2 * j + 1]
        for f in ((A0, B0, B1, A1), (C0, C1, D1, D0), (A1, B1, D1, C1), (A0, C0, D0, B0)):
            try:
                bm.faces.new(f)
            except ValueError:
                pass
    if not full:
        for i in (0, n):
            try:
                bm.faces.new((rows[0][2 * i], rows[0][2 * i + 1], rows[1][2 * i + 1], rows[1][2 * i]))
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, mesh_from_bm(name, bm), mat=mat)


def blade(name, pts, thick, mat=None, bevel=0.0):
    """Flat plate from a 3D polygon outline (fins, crests, blades) extruded along its plane normal."""
    P = [V(p) for p in pts]
    nrm = (P[1] - P[0]).cross(P[2] - P[0]).normalized()
    bm = bmesh.new()
    top = [bm.verts.new(p + nrm * thick / 2) for p in P]
    bot = [bm.verts.new(p - nrm * thick / 2) for p in P]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    k = len(P)
    for i in range(k):
        bm.faces.new((top[i], bot[i], bot[(i + 1) % k], top[(i + 1) % k]))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, mesh_from_bm(name, bm), mat=mat)


def tube(name, pts, r, n=8, mat=None, ref=(0, 0, 1)):
    """Conduit / cable along a polyline (Catmull-Rom smoothed)."""
    P = [V(p) for p in pts]
    sm = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(4):
            t = k / 4
            t2, t3 = t * t, t * t * t
            sm.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    sm.append(P[-1])
    return loft(name, [(p, r, r, 2.0) for p in sm], n=n, mat=mat, ref=ref)


def bevel_mod(ob, width, segs=2, angle=35, harden=True):
    """Non-destructive edge bevel (applied at export). Gives the ceramic/metal edge highlight."""
    m = ob.modifiers.new("Bevel", "BEVEL")
    m.width = width
    m.segments = segs
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(angle)
    m.harden_normals = harden
    m.use_clamp_overlap = True
    return m


def boolean_cut(ob, cutter, solver="EXACT"):
    m = ob.modifiers.new("Cut_" + cutter.name, "BOOLEAN")
    m.operation = "DIFFERENCE"
    m.object = cutter
    m.solver = solver
    cutter.display_type = "WIRE"
    cutter.hide_render = True
    return m


def tri_count(ob, evaluated=True):
    if ob.type != "MESH":
        return 0
    if evaluated:
        dg = bpy.context.evaluated_depsgraph_get()
        me = ob.evaluated_get(dg).to_mesh()
        n = sum(len(p.vertices) - 2 for p in me.polygons)
        ob.evaluated_get(dg).to_mesh_clear()
        return n
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)

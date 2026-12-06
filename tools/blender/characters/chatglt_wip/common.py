"""Shared helpers: load the MakeHuman base mesh (CC0) with targets applied."""
import numpy as np
import bpy
from mathutils import Vector

DL = "/tmp/claude-0/s/461182126635/scratchpad/dl"
SCALE = 0.1  # MakeHuman units are decimetres -> metres


def mh_to_blender(a):
    # MakeHuman is Y-up, facing +Z.  Blender is Z-up; character faces -Y.
    return np.stack([a[:, 0], -a[:, 2], a[:, 1]], axis=1) * SCALE


def load_target(name):
    idx, d = [], []
    for line in open(f"{DL}/{name}.target"):
        if not line.strip() or line.startswith("#"):
            continue
        p = line.split()
        idx.append(int(p[0]))
        d.append([float(p[1]), float(p[2]), float(p[3])])
    return np.array(idx, dtype=int), np.array(d)


def parse_obj(targets):
    verts, uvs, faces, groups = [], [], [], {}
    cur = None
    for line in open(f"{DL}/base.obj"):
        if line.startswith("v "):
            verts.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("vt "):
            uvs.append([float(x) for x in line.split()[1:3]])
        elif line.startswith("g "):
            cur = line.split()[1]
            groups.setdefault(cur, [])
        elif line.startswith("f "):
            vi, ti = [], []
            for tok in line.split()[1:]:
                parts = tok.split("/")
                vi.append(int(parts[0]) - 1)
                ti.append(int(parts[1]) - 1 if len(parts) > 1 and parts[1] else -1)
            groups[cur].append(len(faces))
            faces.append((vi, ti))
    v = np.array(verts)
    for name, w in targets:
        idx, d = load_target(name)
        v[idx] += d * w
    return v, np.array(uvs), faces, groups


def joint_centers(v, faces, groups):
    """World-space centre of every joint-* helper cube (used to place bones)."""
    out = {}
    for g, fids in groups.items():
        if g.startswith("joint-"):
            ids = sorted({i for f in fids for i in faces[f][0]})
            out[g[6:]] = Vector(mh_to_blender(v[ids]).mean(axis=0))
    return out


def build_body(targets):
    v, uvs, faces, groups = parse_obj(targets)
    body_f = [faces[i] for i in groups["body"]]
    used = sorted({i for f in body_f for i in f[0]})
    remap = {o: n for n, o in enumerate(used)}
    co = mh_to_blender(v[used])
    zmin = co[:, 2].min()
    co[:, 2] -= zmin
    me = bpy.data.meshes.new("ChatGLT_Body")
    me.from_pydata([tuple(c) for c in co], [], [[remap[i] for i in f[0]] for f in body_f])
    uv = me.uv_layers.new(name="UVMap")
    li = 0
    for f in body_f:
        for t in f[1]:
            uv.data[li].uv = uvs[t] if t >= 0 else (0, 0)
            li += 1
    me.update()
    ob = bpy.data.objects.new("ChatGLT_Body", me)
    bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    J = joint_centers(v, faces, groups)
    for k in J:
        J[k].z -= zmin
    return ob, J


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

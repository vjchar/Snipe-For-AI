"""Game-ready character export for Roblox.

Per R15 bone the source parts are baked (modifiers applied), merged and split into:
  * <CID>_<Bone>        - SurfaceAppearance mesh, UVs collapsed onto the role swatch of a 4x4 palette atlas
  * <CID>_<Bone>_Glow   - emissive roles (energy / visor / holo) -> Neon / ForceField MeshPart
Then decimated to the class budget, LOD1/LOD2 generated, and collision boxes + joints + attachments written
to a manifest. Coordinates in the manifest are Roblox space (x, z, -y), 1 unit = 1 stud.

Nothing here uploads or imports anything; Roblox asset IDs are left null until a human uploads.
"""
import json
import math
import os
import bmesh
import bpy
from mathutils import Vector as V

from sfa.markers import to_roblox
from . import mats, skeleton

BUDGET = {"starter": 5000, "standard": 8000, "hero": 15000, "mythic": 20000}
LOD_RATIOS = (1.0, 0.5, 0.22)
CELL = 64


def _role_of(mat_name, cid):
    p = f"{cid}_"
    return mat_name[len(p):] if mat_name and mat_name.startswith(p) else "body"


def _baked(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
    me.transform(ob.matrix_world)
    return me


def _collect(c, stage_max=1):
    """bone -> {'body': [(mesh, roles)], 'glow': [...]}"""
    out = {}
    for ob in bpy.data.objects:
        if ob.type != "MESH" or not ob.name.startswith(f"CH_{c.cid}_") or ob.hide_render:
            continue
        if ob.get("layer") in ("Collision", "Rig", "Presentation") or ob.get("stage", 1) > stage_max:
            continue
        bone = ob.get("bone") or "UpperTorso"
        if bone == "HumanoidRootPart":
            bone = "LowerTorso"
        me = _baked(ob)
        out.setdefault(bone, []).append((ob, me))
    return out


def _uv_swatch(bm, cid, mats_list):
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        mname = mats_list[f.material_index].name if f.material_index < len(mats_list) and mats_list[f.material_index] else ""
        role = _role_of(mname, cid)
        idx = mats.ROLES.index(role) if role in mats.ROLES else mats.ROLES.index("body")
        cx, cy = idx % mats.ATLAS_GRID, idx // mats.ATLAS_GRID
        u = (cx + 0.5) / mats.ATLAS_GRID
        v = 1.0 - (cy + 0.5) / mats.ATLAS_GRID
        for l in f.loops:
            l[uv].uv = (u, v)


def _merge(name, items, cid, glow):
    """items: [(src_ob, baked_mesh)]; keep faces whose role is (not) glow. Returns object or None."""
    bm = bmesh.new()
    allm = []
    for src, me in items:
        tmp = bmesh.new()
        tmp.from_mesh(me)
        ml = list(me.materials)
        keep = []
        for f in tmp.faces:
            m = ml[f.material_index] if f.material_index < len(ml) else None
            role = _role_of(m.name if m else "", cid)
            if (role in mats.GLOW_ROLES) == glow:
                keep.append(f)
        drop = [f for f in tmp.faces if f not in set(keep)]
        bmesh.ops.delete(tmp, geom=drop, context="FACES")
        if not tmp.faces:
            tmp.free()
            continue
        # remap material indices into the merged list
        remap = {}
        for i, m in enumerate(ml):
            if m not in allm:
                allm.append(m)
            remap[i] = allm.index(m)
        for f in tmp.faces:
            f.material_index = remap.get(f.material_index, 0)
        m2 = bpy.data.meshes.new("_m")
        tmp.to_mesh(m2)
        bm.from_mesh(m2)
        bpy.data.meshes.remove(m2)
        tmp.free()
    if not bm.faces:
        bm.free()
        return None
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    _uv_swatch(bm, cid, allm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in allm:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    coll = bpy.data.collections.get("EXPORT") or bpy.data.collections.new("EXPORT")
    if coll.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(coll)
    coll.objects.link(ob)
    return ob


def _tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def _decimate(ob, ratio):
    if ratio >= 0.999:
        return ob
    m = ob.modifiers.new("Dec", "DECIMATE")
    m.decimate_type = "COLLAPSE"
    m.ratio = max(0.05, ratio)
    m.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = ob
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.modifier_apply(modifier=m.name)
    return ob


def _center_origin(ob):
    me = ob.data
    if not me.vertices:
        return V((0, 0, 0))
    lo = V((min(v.co.x for v in me.vertices), min(v.co.y for v in me.vertices), min(v.co.z for v in me.vertices)))
    hi = V((max(v.co.x for v in me.vertices), max(v.co.y for v in me.vertices), max(v.co.z for v in me.vertices)))
    ctr = (lo + hi) / 2
    me.transform(__import__("mathutils").Matrix.Translation(-ctr))
    ob.location = ctr
    return ctr, hi - lo


def _fbx(path, obs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={"MESH"},
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", global_scale=1.0,
        axis_forward="-Z", axis_up="Y", use_mesh_modifiers=True, mesh_smooth_type="FACE",
        use_triangles=True, add_leaf_bones=False, bake_anim=False, path_mode="STRIP", use_custom_props=False)


def atlas(c, palette, out_dir, mutation="standard"):
    """Writes <cid>_<mutation>_{color,metal,rough}.png (256 px, 4x4 swatches)."""
    from PIL import Image
    spec = mats.runtime_spec(palette, mutation)
    n = mats.ATLAS_GRID * CELL
    col, met, rou = (Image.new(m, (n, n), z) for m, z in (("RGB", (20, 22, 26)), ("L", 0), ("L", 128)))
    for r, s in spec.items():
        cx, cy = s["atlas_cell"]
        hx = s["hex"].lstrip("#")
        rgb = tuple(int(hx[i:i + 2], 16) for i in (0, 2, 4))
        box = (cx * CELL, cy * CELL, (cx + 1) * CELL, (cy + 1) * CELL)
        col.paste(rgb, box)
        met.paste(int(s["metalness"] * 255), box)
        rou.paste(int(s["roughness"] * 255), box)
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.join(out_dir, f"{c.cid}_{mutation}")
    col.save(base + "_color.png")
    met.save(base + "_metal.png")
    rou.save(base + "_rough.png")
    return {"color": os.path.basename(base + "_color.png"), "metalness": os.path.basename(base + "_metal.png"),
            "roughness": os.path.basename(base + "_rough.png"), "spec": spec}


def collision_boxes(c):
    """One oriented box per R15 bone (Roblox CanCollide proxies); computed from the bone segment."""
    J, H = c.J, c.H
    rad = {"LowerTorso": .11, "UpperTorso": .14, "Head": .075, "UpperArm": .05, "LowerArm": .045, "Hand": .035,
           "UpperLeg": .06, "LowerLeg": .05, "Foot": .045}
    out = []
    for nm, head, tail, parent in skeleton.bones(J):
        if nm == "HumanoidRootPart":
            continue
        key = next(k for k in rad if nm.endswith(k))
        r = rad[key] * H
        L = (tail - head).length
        ctr = (head + tail) / 2
        out.append({"name": f"COL_{c.cid}_{nm}", "bone": nm, "center": to_roblox(ctr),
                    "axis": to_roblox((tail - head).normalized()), "size": [round(2 * r, 3), round(L + r * 0.5, 3), round(2 * r, 3)]})
    return out


def export(c, palette, root, tier="hero", stage_max=1, mutations=("standard",), lods=True):
    """Returns the manifest dict; writes FBX + textures + manifest JSON under root (repo root)."""
    cid = c.cid
    mesh_dir = os.path.join(root, "assets/exports/characters", cid)
    tex_dir = os.path.join(root, "assets/exports/textures/characters", cid)
    os.makedirs(mesh_dir, exist_ok=True)
    groups = _collect(c, stage_max)
    parts = []
    for bone, items in sorted(groups.items()):
        for glow in (False, True):
            ob = _merge(f"{cid}_{bone}{'_Glow' if glow else ''}", items, cid, glow)
            if ob:
                parts.append((bone, glow, ob))
    for _, items in groups.items():
        for _, me in items:
            bpy.data.meshes.remove(me)
    src_tris = sum(_tris(o) for _, _, o in parts)
    budget = BUDGET[tier]
    body_tris = sum(_tris(o) for _, g, o in parts if not g)
    glow_tris = src_tris - body_tris
    ratio = min(1.0, max(0.1, (budget - glow_tris) / max(1, body_tris)))
    out_parts = []
    for bone, glow, ob in parts:
        if not glow:
            _decimate(ob, ratio)
        ctr, size = _center_origin(ob)
        lod_files = []
        base_tris = _tris(ob)
        _fbx(os.path.join(mesh_dir, f"{ob.name}.fbx"), [ob])
        lod_files.append(f"{ob.name}.fbx")
        if lods and not glow:
            for li, r in enumerate(LOD_RATIOS[1:], start=1):
                d = ob.copy()
                d.data = ob.data.copy()
                d.name = f"{ob.name}_LOD{li}"
                bpy.data.collections["EXPORT"].objects.link(d)
                _decimate(d, r)
                _fbx(os.path.join(mesh_dir, f"{d.name}.fbx"), [d])
                lod_files.append({"lod": li, "file": f"{d.name}.fbx", "tris": _tris(d)})
        roles = sorted({_role_of(m.name, cid) for m in ob.data.materials if m})
        out_parts.append({"name": ob.name, "bone": bone, "glow": glow, "file": lod_files[0], "lods": lod_files[1:],
                          "tris": base_tris, "center": to_roblox(ctr), "size": [round(size.x, 3), round(size.z, 3), round(size.y, 3)],
                          "roles": roles, "roblox_material": ("Neon" if glow else "SurfaceAppearance"), "asset_id": None})
    textures = {m: atlas(c, palette, tex_dir, m) for m in mutations}
    for m in textures.values():
        m.pop("spec", None)
    J = c.J
    joints = [{"bone": nm, "parent": parent, "joint": to_roblox(head), "tail": to_roblox(tail)}
              for nm, head, tail, parent in skeleton.bones(J)]
    atts = []
    for ob in bpy.data.objects:
        if ob.name.startswith(f"ATT_{cid}_"):
            p = ob.matrix_world.translation
            props = {k: ob[k] for k in ob.keys() if k not in ("bone", "purpose", "layer") and isinstance(ob[k], (int, float, str))}
            atts.append({"name": ob.name[len(f"ATT_{cid}_"):], "bone": ob.get("bone"), "purpose": ob.get("purpose"),
                         "position": to_roblox(p), **props})
    total = sum(p["tris"] for p in out_parts)
    man = {
        "id": cid, "tier": tier, "budget_tris": budget, "source_tris": src_tris, "export_tris": total,
        "decimate_ratio": round(ratio, 3), "height_studs": c.H, "rig_family": c.rig, "stage": stage_max,
        "units": "1 Blender unit = 1 stud; positions in Roblox space (x, z, -y); character faces -Z",
        "parts": out_parts, "joints": joints, "attachments": sorted(atts, key=lambda a: a["name"]),
        "collision": collision_boxes(c), "textures": textures,
        "materials": {m: mats.runtime_spec(palette, m) for m in mutations},
        "status": {"modeled": True, "exported_fbx": True, "uploaded": False, "imported_in_studio": False, "asset_ids": None},
    }
    mdir = os.path.join(root, "assets/manifests/characters")
    os.makedirs(mdir, exist_ok=True)
    with open(os.path.join(mdir, f"{cid}.json"), "w") as f:
        json.dump(man, f, indent=1)
    return man

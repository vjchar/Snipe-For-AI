"""Roblox export pass for a built world.

python3 tools/blender/export_roblox.py nexus|forgotten [--no-fbx]

1. Opens the world .blend (built by build_nexus_prime.py / build_forgotten_network.py)
2. Runs tools/validation/validate_world.py -> assets/manifests/<World>_validation.json
3. Builds collision proxies (COL_*) for walkable surfaces (convex hulls, <= 256 tris)
4. Exports one FBX per module collection (Y-up, -Z forward, 1 Blender unit = 1 stud, no animation)
   -> assets/exports/worlds/<World>/<Module>.fbx and <Module>_COL.fbx
5. Writes manifests -> assets/manifests/
     <World>_assets.json      every exported mesh: module, fbx, tris, size, CFrame position, material,
                              Roblox material, collision fidelity, CanCollide, render fidelity, streaming zone
     <World>_markers.json     every MK_ empty in Roblox coordinates
     <World>_pivots.json      every PIVOT_ / ANIM_ object (animated parts, rotation pivots)
     <World>_streaming.json   streaming zones (ModelStreamingMode / priority suggestions)
     materials.json           shared palette -> Roblox material mapping
   Nexus only: gate_animation_spec.json, hq_placement.json; cinematics are written by the build script
   (cinematics REGISTRY lives in the build process) -> re-derived here from CAM_Cine_* custom props.

Nothing here talks to Roblox. Import into Studio is a manual step (see documentation/ASSET_PIPELINE.md).
"""
import json
import math
import os
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "blender"))
sys.path.insert(0, os.path.join(ROOT, "tools", "validation"))
import bpy
import bmesh
from mathutils import Vector

from sfa import materials
from sfa.markers import to_roblox, export as export_markers
import validate_world

WORLDS = {
    "nexus": ("NexusPrime", "assets/blender/worlds/nexus_prime/NexusPrime.blend"),
    "forgotten": ("ForgottenNetwork", "assets/blender/worlds/forgotten_network/ForgottenNetwork.blend"),
}
WALKABLE = ("Floor", "Platform", "Plat", "Bridge", "Stair", "Deck", "Pad", "Disc", "Ground", "Plate",
            "Boulevard", "Walk", "Ramp", "Skyway", "Landing", "Lane", "Arena")
NOT_EXPORTED = validate_world.BACKDROPS


def out(*p):
    path = os.path.join(ROOT, *p)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


def module_collections(world):
    """Top-level module collections. HQ_Template_A and the gate Static/Animated split are modules of their own."""
    root = bpy.data.collections[world]
    mods = []
    for c in root.children:
        if c.name == "03_HQDistrict":
            for sub in c.children:
                mods.append((f"03_HQDistrict_{sub.name}", sub))
        elif c.name == "08_DimensionGate":
            for sub in c.children:
                mods.append((f"08_DimensionGate_{sub.name}", sub))
        else:
            mods.append((c.name, c))
    return mods


def zone_of(module):
    return module.split("_")[0] + "_" + module.split("_")[1] if "_" in module else module


def collision_policy(ob):
    d = ob.dimensions
    walk = any(w in ob.name for w in WALKABLE)
    if ob.name.startswith("ANIM_"):
        moving_solid = any(k in ob.name for k in ("Elevator", "Door", "Shutter", "Lift", "Segment"))
        return ("Box" if moving_solid else "Box"), moving_solid, walk
    if walk:
        return "PreciseConvexDecomposition", True, True
    if max(d) < 6:
        return "Box", False, False                 # small props: visual only, saves physics
    if max(d) > 300:
        return "Hull", True, False
    return "Hull", True, False


def render_fidelity(module, ob):
    if "Skyline" in module or "Tower" in ob.name or "Vehicle" in ob.name:
        return "Performance"
    if "Gate" in module or "Reactor" in ob.name or "Monument" in ob.name:
        return "Precise"
    return "Automatic"


def make_collision(ob, coll):
    """Convex hull proxy; for very flat walkables a box is enough. Returns COL_ object."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    hull = bmesh.ops.convex_hull(bm, input=bm.verts[:], use_existing_faces=False)
    interior = [v for v in hull.get("geom_interior", []) if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.delete(bm, geom=interior, context="VERTS")
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    if len(bm.faces) > 256:
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(8), verts=bm.verts[:], edges=bm.edges[:])
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("COL_" + ob.name)
    bm.to_mesh(me)
    bm.free()
    col = bpy.data.objects.new("COL_" + ob.name[3:] if ob.name.startswith("SM_") else "COL_" + ob.name, me)
    coll.objects.link(col)
    col.display_type = "WIRE"
    col["collision_for"] = ob.name
    return col


def export_fbx(path, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.hide_set(False)
        o.select_set(True)
    if not objs:
        return False
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={"MESH"},
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", global_scale=1.0,
        axis_forward="-Z", axis_up="Y", use_mesh_modifiers=True, mesh_smooth_type="FACE",
        use_triangles=True, add_leaf_bones=False, bake_anim=False, path_mode="STRIP",
        use_custom_props=False)
    return True


def cinematics_from_scene(world):
    """Rebuild the cinematic registry from CAM_Cine_* cameras (keys read from their F-curves)."""
    from sfa.core import _fcurves
    fps = bpy.context.scene.render.fps
    out_l = []
    for cam in sorted((o for o in bpy.data.objects if o.name.startswith("CAM_Cine_") and o.type == "CAMERA"),
                      key=lambda o: o.name):
        meta = json.loads(cam.get("cine", "{}"))
        tgt = bpy.data.objects.get(cam.name + "_Target")
        frames = sorted({int(kp.co.x) for fc in _fcurves(cam.animation_data.action) if fc.data_path == "location"
                         for kp in fc.keyframe_points})
        keys = []
        sc = bpy.context.scene
        for f in frames:
            sc.frame_set(f)
            keys.append({"t": round((f - meta["start"]) / fps, 3),
                         "position": to_roblox(cam.matrix_world.translation),
                         "look_at": to_roblox(tgt.matrix_world.translation) if tgt else None,
                         "fov_hint_mm": round(cam.data.lens, 1)})
        events = [{"marker": m.name, "t": round((m.frame - meta["start"]) / fps, 3)}
                  for m in sc.timeline_markers
                  if meta["start"] <= m.frame <= meta["end"] and not m.name.startswith("CINE_")]
        meta.setdefault("events", [])
        meta.setdefault("storyboard", [])
        out_l.append({**meta, "world": world, "fps": fps, "duration_s": round((meta["end"] - meta["start"]) / fps, 2),
                      "keys": keys, "timeline_events": events,
                      "accessibility": {"skippable": True, "reduced_motion": "hard cuts between first/middle/last key, no shake",
                                        "reduced_flashing": "flashes become 0.4 s fades", "shortened": "first and last 30%",
                                        "restore_controls": "CameraType Custom + controls re-enabled on end/skip/death"}})
    sc.frame_set(0)
    return out_l


def main():
    key = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else sys.argv[1]
    world, rel = WORLDS[key]
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, rel))
    bpy.context.scene.frame_set(0)

    # 1. validation
    rep = validate_world.validate(world)
    with open(out("assets/manifests", f"{world}_validation.json"), "w") as f:
        json.dump(rep, f, indent=1)
    print(f"VALIDATION {world}: passed={rep['passed']} errors={len(rep['errors'])} warnings={len(rep['warnings'])}")
    for e in rep["errors"]:
        print("  ERROR", e)

    # 2/3. per-module export + collision
    col_coll = bpy.data.collections.new(f"{world}_Collision")
    bpy.context.scene.collection.children.link(col_coll)
    assets, pivots, modules = [], [], []
    do_fbx = "--no-fbx" not in sys.argv
    for mod_name, coll in module_collections(world):
        objs = [o for o in coll.all_objects if o.type == "MESH" and o.name not in NOT_EXPORTED
                and o.name.startswith(("SM_", "ANIM_", "FX_"))]
        cols = []
        fbx = f"assets/exports/worlds/{world}/{mod_name}.fbx"
        col_fbx = f"assets/exports/worlds/{world}/{mod_name}_COL.fbx"
        mod_tris = 0
        for o in objs:
            fid, can_collide, walk = collision_policy(o)
            tris = validate_world.tri_count(o.data)
            mod_tris += tris
            proxy = None
            if walk and not o.name.startswith("ANIM_") and "Skyline" not in mod_name:
                proxy = make_collision(o, col_coll)
                cols.append(proxy)
            d = o.dimensions
            mat = o.active_material.name if o.active_material else None
            pal = materials.PALETTE.get(mat)
            assets.append({
                "name": o.name, "module": mod_name, "fbx": fbx, "mesh_data": o.data.name, "tris": tris,
                "size_studs": [round(d.x, 2), round(d.z, 2), round(d.y, 2)],
                "position": to_roblox(o.matrix_world.translation),
                "rotation_deg_blender": [round(math.degrees(a), 2) for a in o.matrix_world.to_euler()],
                "material": mat, "roblox_material": pal[4] if pal else "SmoothPlastic",
                "anchored": True, "can_collide": can_collide and proxy is None,
                "collision_fidelity": fid, "collision_proxy": proxy.name if proxy else None,
                "render_fidelity": render_fidelity(mod_name, o), "animated": o.name.startswith("ANIM_"),
            })
            if o.name.startswith("ANIM_"):
                pivots.append({"name": o.name, "parent": o.parent.name if o.parent else None,
                               "pivot_position": to_roblox((o.parent or o).matrix_world.translation),
                               "has_keyframes": bool(o.animation_data and o.animation_data.action)})
        if do_fbx and objs:
            export_fbx(out(fbx), objs)
            if cols:
                export_fbx(out(col_fbx), cols)
        modules.append({"module": mod_name, "fbx": fbx if objs else None, "collision_fbx": col_fbx if cols else None,
                        "meshes": len(objs), "collision_proxies": len(cols), "tris": mod_tris})
        print(f"  module {mod_name:40s} meshes={len(objs):4d} tris={mod_tris:7d} col={len(cols)}")
    for o in bpy.data.objects:
        if o.name.startswith("PIVOT_"):
            pivots.append({"name": o.name, "pivot_position": to_roblox(o.matrix_world.translation),
                           "rotation_deg_blender": [round(math.degrees(a), 2) for a in o.matrix_world.to_euler()],
                           "children": [c.name for c in o.children]})

    with open(out("assets/manifests", f"{world}_assets.json"), "w") as f:
        json.dump({"world": world, "units": "1 Blender unit = 1 stud", "axis": "Roblox Y-up (x, z, -y)",
                   "not_exported_backdrops": sorted(NOT_EXPORTED), "modules": modules, "assets": assets}, f, indent=1)
    with open(out("assets/manifests", f"{world}_pivots.json"), "w") as f:
        json.dump({"world": world, "pivots": pivots}, f, indent=1)
    n_mk = export_markers(out("assets/manifests", f"{world}_markers.json"), world)
    with open(out("assets/manifests", "materials.json"), "w") as f:
        json.dump(materials.manifest(), f, indent=1)
    cines = cinematics_from_scene(world)
    with open(out("assets/manifests", f"{world}_cinematics.json"), "w") as f:
        json.dump({"world": world, "cinematics": cines}, f, indent=1)

    # streaming zones from BOUNDARY markers + module bounds
    zones = []
    for mod in modules:
        coll = dict(module_collections(world))[mod["module"]]
        pts = [o.matrix_world @ Vector(c) for o in coll.all_objects if o.type == "MESH" and o.name not in NOT_EXPORTED
               for c in o.bound_box]
        if not pts:
            continue
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c, s = (lo + hi) / 2, hi - lo
        persistent = any(k in mod["module"] for k in ("Plaza", "Layout", "Terrain", "ArrivalZone", "DimensionGate_Static"))
        zones.append({"zone": mod["module"], "center": to_roblox(c), "size": [round(s.x, 1), round(s.z, 1), round(s.y, 1)],
                      "model_streaming_mode": "Persistent" if persistent else ("Atomic" if "Animated" in mod["module"] else "Default"),
                      "tris": mod["tris"]})
    with open(out("assets/manifests", f"{world}_streaming.json"), "w") as f:
        json.dump({"world": world, "workspace": {"StreamingEnabled": True, "StreamingMinRadius": 256,
                                                 "StreamingTargetRadius": 1024, "StreamOutBehavior": "Opportunistic"},
                   "zones": zones}, f, indent=1)

    if world == "NexusPrime":
        from sfa import gate, nexus
        with open(out("assets/manifests", "gate_animation_spec.json"), "w") as f:
            json.dump(gate.spec_json(), f, indent=1)
        plots = []
        for i, (x, y) in enumerate(nexus.hq_plot_origins()):
            rot = 0.0 if y < 0 else math.pi
            plots.append({"plot": i + 1, "origin": to_roblox((x, y, 0)), "yaw_deg": round(math.degrees(rot), 1),
                          "size_studs": [140, 140], "template": "HQ_Template_A",
                          "detailed_in_blend": i == 0, "marker": f"MK_HQPLOT_HQDistrict_{i+1:02d}"})
        tmpl_origin = nexus.hq_plot_origins()[0]
        with open(out("assets/manifests", "hq_placement.json"), "w") as f:
            json.dump({"template": "HQ_Template_A",
                       "template_fbx": "assets/exports/worlds/NexusPrime/03_HQDistrict_HQ_Template_A.fbx",
                       "template_authored_at": to_roblox((tmpl_origin[0], tmpl_origin[1], 0)),
                       "placement_rule": "Clone the HQ_Template_A model, PivotTo(plot.origin * CFrame.Angles(0, rad(yaw - 180), 0)) relative to the authored plot-1 pivot",
                       "modules": {k: {"local_xy": [v[0], v[1]], "footprint": [v[2], v[3]], "height": v[4], "description": v[5]}
                                   for k, v in nexus.HQ_MODULES.items()},
                       "expansion_slots_local_xy": nexus.HQ_EXPANSIONS, "plots": plots}, f, indent=1)
    print(f"EXPORTED {world}: modules={len(modules)} assets={len(assets)} markers={n_mk} cinematics={len(cines)} "
          f"in {time.time()-t0:.1f}s")


main()

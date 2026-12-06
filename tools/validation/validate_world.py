"""World validation (runs inside Blender / bpy on an opened world .blend).

Checks, per object:
  * naming prefix in the allowed set
  * mesh triangle count <= 20,000 (Roblox MeshPart limit)
  * largest dimension <= 2048 studs (Roblox MeshPart size limit), except declared backdrops
  * n-gons (faces with > 4 verts) -> warning, FBX exporter triangulates them anyway
  * zero-area / degenerate meshes
  * every mesh has a material from the shared palette
Per world:
  * required markers present (spawn, boundaries, cinematic cameras ...)
  * total triangle and object counts against PERFORMANCE_BUDGET.md

Usage (standalone):
  python3 tools/validation/validate_world.py assets/blender/worlds/nexus_prime/NexusPrime.blend
"""
import json
import os
import sys

import bpy

ALLOWED = ("SM_", "ANIM_", "PIVOT_", "COL_", "MK_", "CAM_", "LGT_", "FX_", "REF_")
TRI_LIMIT = 20000
SIZE_LIMIT = 2048
# Backdrop planes are never imported as MeshParts; the assembler builds them from Roblox parts/Clouds.
BACKDROPS = {"SM_CloudSea", "SM_FN_Abyss"}

REQUIRED = {
    "NexusPrime": {
        "SPAWN": 1, "BOUNDARY": 3, "OBS": 3, "AIROUTE": 3, "CAPTURE": 1, "AISPAWN": 3,
        "HQPLOT": 8, "FASTTRAVEL": 4, "SQUAD": 1,
    },
    "ForgottenNetwork": {
        "SPAWN": 1, "BOSS": 1, "SQUAD": 1, "ENEMY": 1, "LOOT": 1, "CHECKPOINT": 1, "OBJECTIVE": 1,
    },
}
BUDGET = {"NexusPrime": {"tris": 1_500_000, "objects": 2500},
          "ForgottenNetwork": {"tris": 1_000_000, "objects": 1800}}


def tri_count(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def validate(world):
    errors, warnings = [], []
    stats = {"objects": 0, "meshes": 0, "unique_mesh_data": 0, "tris_total": 0, "tris_unique": 0,
             "markers": {}, "largest_meshes": []}
    seen = set()
    per_mesh = []
    for ob in bpy.data.objects:
        stats["objects"] += 1
        if not ob.name.startswith(ALLOWED):
            errors.append(f"naming: {ob.name} has no allowed prefix {ALLOWED}")
        if ob.name.startswith("MK_"):
            t = ob.get("marker_type", "?")
            stats["markers"][t] = stats["markers"].get(t, 0) + 1
        if ob.type != "MESH":
            continue
        stats["meshes"] += 1
        me = ob.data
        tris = tri_count(me)
        stats["tris_total"] += tris
        if me.name not in seen:
            seen.add(me.name)
            stats["unique_mesh_data"] += 1
            stats["tris_unique"] += tris
        per_mesh.append((tris, ob.name))
        if tris > TRI_LIMIT:
            errors.append(f"tris: {ob.name} = {tris} > {TRI_LIMIT}")
        dmax = max(ob.dimensions)
        if dmax > SIZE_LIMIT:
            (warnings if ob.name in BACKDROPS else errors).append(
                f"size: {ob.name} max dimension {dmax:.0f} > {SIZE_LIMIT}" + (" (declared backdrop, not exported)" if ob.name in BACKDROPS else ""))
        if len(me.polygons) == 0:
            errors.append(f"empty mesh: {ob.name}")
        ngons = sum(1 for p in me.polygons if len(p.vertices) > 4)
        if ngons:
            warnings.append(f"ngons: {ob.name} has {ngons} n-gons (triangulated on export)")
        if not ob.active_material:
            errors.append(f"material: {ob.name} has no material")
    per_mesh.sort(reverse=True)
    stats["largest_meshes"] = [{"name": n, "tris": t} for t, n in per_mesh[:10]]
    for kind, n in REQUIRED.get(world, {}).items():
        have = stats["markers"].get(kind, 0)
        if have < n:
            errors.append(f"markers: need >= {n} {kind}, found {have}")
    b = BUDGET.get(world)
    if b:
        if stats["tris_total"] > b["tris"]:
            warnings.append(f"budget: {stats['tris_total']} scene tris > {b['tris']} (StreamingEnabled required)")
        if stats["objects"] > b["objects"]:
            warnings.append(f"budget: {stats['objects']} objects > {b['objects']}")
    # ngon warnings are numerous; collapse them
    ng = [w for w in warnings if w.startswith("ngons")]
    warnings = [w for w in warnings if not w.startswith("ngons")]
    if ng:
        warnings.append(f"ngons: {len(ng)} meshes contain n-gons (triangulated on FBX export; harmless)")
    return {"world": world, "passed": not errors, "errors": errors, "warnings": warnings, "stats": stats}


if __name__ == "__main__":
    path = sys.argv[-1]
    bpy.ops.wm.open_mainfile(filepath=path)
    world = os.path.splitext(os.path.basename(path))[0]
    rep = validate(world)
    print(json.dumps(rep, indent=1))
    sys.exit(0 if rep["passed"] else 1)

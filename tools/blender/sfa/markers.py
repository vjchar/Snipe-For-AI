"""Gameplay / cinematic markers and their JSON export (Roblox coordinates).

Blender (x, y, z) Z-up  ->  Roblox (X, Y, Z) Y-up  =  (x, z, -y)
Marker naming:  MK_<TYPE>_<Zone>_<Id>
  TYPE = SPAWN | OBS (sniping observation) | AIROUTE | CAPTURE | AISPAWN | BOUNDARY | CAM | FASTTRAVEL
         | HQPLOT | HQSLOT | ATTACH | ENEMY | ENCOUNTER | LOOT | DOOR | PUZZLE | CHECKPOINT | BOSS | SQUAD
         | OBJECTIVE | DISPLAY | WEAPON | EVENT
"""
import json
import math
import bpy
from .core import empty


def mk(kind, zone, ident, loc, rot_z=0.0, size=3.0, **props):
    name = f"MK_{kind}_{zone}_{ident}"
    shape = {"SPAWN": "SINGLE_ARROW", "BOUNDARY": "CUBE", "CAM": "CONE", "OBS": "CIRCLE"}.get(kind, "PLAIN_AXES")
    ob = empty(name, loc, (0, 0, rot_z), shape, size, props={"marker_type": kind, "zone": zone, **props})
    return ob


def boundary(zone, ident, center, size, **props):
    ob = mk("BOUNDARY", zone, ident, center, 0.0, 1.0, **props)
    ob.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    return ob


def to_roblox(v):
    return [round(v[0], 3), round(v[2], 3), round(-v[1], 3)]


def export(path, world):
    out = []
    for ob in bpy.data.objects:
        if not ob.name.startswith("MK_"):
            continue
        rec = {"name": ob.name, "type": ob.get("marker_type"), "zone": ob.get("zone"),
               "position": to_roblox(ob.matrix_world.translation),
               "yaw_deg": round(math.degrees(ob.matrix_world.to_euler().z), 2)}
        if rec["type"] == "BOUNDARY":
            s = ob.matrix_world.to_scale()
            rec["size"] = [round(s.x * 2, 2), round(s.z * 2, 2), round(s.y * 2, 2)]
        extra = {k: ob[k] for k in ob.keys() if k not in ("marker_type", "zone") and not k.startswith("_")}
        if extra:
            rec["props"] = {k: (list(v) if hasattr(v, "__len__") and not isinstance(v, str) else v) for k, v in extra.items()}
        out.append(rec)
    out.sort(key=lambda r: r["name"])
    with open(path, "w") as f:
        json.dump({"world": world, "coordinate_system": "Roblox studs, Y-up (converted from Blender Z-up)",
                   "count": len(out), "markers": out}, f, indent=1)
    return len(out)

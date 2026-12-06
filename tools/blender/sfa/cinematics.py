"""Cinematic camera timelines.

Each cinematic = a camera (CAM_Cine_XX) + a look-at empty (CAM_Cine_XX_Target, Track-To),
keyed with Bezier easing inside its own frame range of the scene timeline.  The same keys
are exported to JSON for the Roblox runtime CinematicPlayer (src/client), which tweens
Camera.CFrame between them and supports skip / reduced motion / shortened playback.
"""
import json
import math
import bpy
from mathutils import Vector
from .core import key, empty, _fcurves
from .markers import to_roblox

FPS = 24


def make(cid, title, start, keys, lens=28, events=None, world="NexusPrime", storyboard=None):
    """keys: list of (frame_offset, cam_pos, target_pos[, lens])."""
    name = f"CAM_Cine_{cid}"
    cam = bpy.data.objects.get(name) or bpy.data.objects.new(name, bpy.data.cameras.new(name))
    if cam.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(cam)
    cam.data.lens = lens
    cam.data.clip_end = 12000
    cam.data.clip_start = 0.5
    tgt = empty(f"{name}_Target", keys[0][2], kind="SPHERE", size=2)
    con = cam.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    for k in keys:
        f = start + k[0]
        key(cam, "location", f, k[1])
        key(tgt, "location", f, k[2])
        if len(k) > 3:
            cam.data.lens = k[3]
            cam.data.keyframe_insert("lens", frame=f)
    end = start + keys[-1][0]
    bpy.context.scene.timeline_markers.new(f"CINE_{cid}_start", frame=start).camera = cam
    bpy.context.scene.timeline_markers.new(f"CINE_{cid}_end", frame=end)
    cam["cine"] = json.dumps({"id": cid, "title": title, "start": start, "end": end,
                              "events": events or [], "storyboard": storyboard or []})
    REGISTRY.append({
        "id": cid, "title": title, "world": world, "fps": FPS, "blender_frames": [start, end],
        "duration_s": round((end - start) / FPS, 2),
        "keys": [{"t": round(k[0] / FPS, 3), "position": to_roblox(k[1]), "look_at": to_roblox(k[2]),
                  "fov_hint_mm": (k[3] if len(k) > 3 else lens)} for k in keys],
        "easing": "Sine InOut between keys (Blender Bezier)",
        "events": events or [],
        "storyboard": storyboard or [],
        "accessibility": {"skippable": True, "reduced_motion": "cut between first, middle and last key; no shake",
                          "reduced_flashing": "replace flashes with 0.4 s fades", "shortened": "play first and last 30%",
                          "restore_controls": "on end, skip, or death; reset Camera.CameraType to Custom"},
    })
    return cam


REGISTRY = []


def export(path):
    with open(path, "w") as f:
        json.dump({"cinematics": REGISTRY}, f, indent=1)
    return len(REGISTRY)

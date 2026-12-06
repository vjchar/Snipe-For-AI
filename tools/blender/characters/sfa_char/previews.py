"""Preview render set for a completed character (Cycles CPU, headless).

Views: front/rear/left/right orthographic, 3/4 hero, close-up, helmet, reactor, joint, silhouette, neutral,
cinematic, scale comparison (vs a 5.5-stud player proxy), turntable (GIF + contact strip).
Character faces +Y; its left is -X.
"""
import math
import os
import bpy
from mathutils import Vector as V

from sfa.core import look_rot
from . import geo, mats, stage

VIEWS = ["front_ortho", "rear_ortho", "left_ortho", "right_ortho", "hero_34", "closeup", "helmet", "reactor", "joint",
         "silhouette", "neutral", "cinematic", "scale", "turntable"]


def setup(samples=16, res=(1000, 1000)):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    for m in sc.timeline_markers:
        m.camera = None


def camera():
    cam = bpy.data.objects.get("CAM_Preview")
    if cam is None:
        cam = bpy.data.objects.new("CAM_Preview", bpy.data.cameras.new("CAM_Preview"))
        bpy.context.scene.collection.objects.link(cam)
    for m in bpy.context.scene.timeline_markers:
        m.camera = None
    bpy.context.scene.camera = cam
    return cam


def shot(path, loc, tgt, lens=50, ortho=None):
    cam = camera()
    cam.location = V(loc)
    cam.rotation_euler = look_rot(V(loc), V(tgt))
    if ortho:
        cam.data.type, cam.data.ortho_scale = "ORTHO", ortho
    else:
        cam.data.type, cam.data.lens = "PERSP", lens
    cam.data.clip_end = 2000
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def player_proxy(H=5.5):
    """Neutral grey blockout of a default-size player avatar for scale comparison."""
    m = mats.material("PRES_Proxy", "graphite", "#7D858F")
    s = H / 5.5
    parts = [((0, 0, 1.0 * s), (0.45 * s, 0.4 * s, 2.0 * s)), ((0.55 * s, 0, 1.0 * s), (0.45 * s, 0.4 * s, 2.0 * s)),
             ((0.275 * s, 0, 3.0 * s), (1.6 * s, 0.75 * s, 2.0 * s)), ((-0.8 * s, 0, 3.0 * s), (0.45 * s, 0.45 * s, 1.9 * s)),
             ((1.35 * s, 0, 3.0 * s), (0.45 * s, 0.45 * s, 1.9 * s)), ((0.275 * s, 0, 4.6 * s), (0.85 * s, 0.85 * s, 1.0 * s))]
    out = []
    for i, (c, sz) in enumerate(parts):
        ob = geo.obox(f"PRES_Proxy{i}", c, (1, 0, 0), (0, 1, 0), sz, m, bevel=0.06 * s)
        out.append(ob)
    return out


def silhouette(on):
    vl = bpy.context.view_layer
    sc = bpy.context.scene
    if on:
        m = bpy.data.materials.get("PRES_Silhouette") or bpy.data.materials.new("PRES_Silhouette")
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        e, o = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
        e.inputs[0].default_value = (0, 0, 0, 1)
        nt.links.new(e.outputs[0], o.inputs[0])
        vl.material_override = m
        stage.set_visible(False)
        w = sc.world
        sc["_sil_world"] = w.name if w else ""
        ww = bpy.data.worlds.get("PRES_White") or bpy.data.worlds.new("PRES_White")
        ww.use_nodes = True
        ww.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
        sc.world = ww
        sc.view_settings.view_transform = "Standard"
    else:
        vl.material_override = None
        stage.set_visible(True)
        sc.world = bpy.data.worlds.get(sc.get("_sil_world", "")) or sc.world
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Punchy"


def pillars(on):
    for ob in bpy.data.objects:
        if ob.name.startswith("PRES_Stage_Pillar"):
            ob.hide_render = not on


def render_set(c, out_dir, views=None, samples=16, res=1000):
    """c = humanoid.Char. Writes <out_dir>/<cid>_<view>.png. Returns list of paths."""
    os.makedirs(out_dir, exist_ok=True)
    views = views or VIEWS
    setup(samples, (res, res))
    H, J, cid = c.H, c.J, c.cid.lower()
    mid = V((0, 0, H * 0.52))
    O = H * 1.22
    P = lambda v: os.path.join(out_dir, f"{cid}_{v}.png")
    paths = []
    for v in views:
        pillars(v not in ("rear_ortho", "left_ortho", "right_ortho", "turntable"))
        if v == "front_ortho":
            paths.append(shot(P(v), (0, H * 4, mid.z), mid, ortho=O))
        elif v == "rear_ortho":
            paths.append(shot(P(v), (0, -H * 4, mid.z), mid, ortho=O))
        elif v == "left_ortho":          # character's left side (-X)
            paths.append(shot(P(v), (-H * 4, 0, mid.z), mid, ortho=O))
        elif v == "right_ortho":
            paths.append(shot(P(v), (H * 4, 0, mid.z), mid, ortho=O))
        elif v == "hero_34":
            paths.append(shot(P(v), (H * 1.15, H * 1.95, H * 0.62), mid + V((0, 0, H * 0.02)), 68))
        elif v == "closeup":
            t = V((0, 0, H * 0.8))
            paths.append(shot(P(v), (H * 0.55, H * 0.95, H * 0.86), t, 50))
        elif v == "helmet":
            t = J["head"] + V((0, 0, H * 0.01))
            paths.append(shot(P(v), (H * 0.2, H * 0.5, t.z + H * 0.03), t, 70))
        elif v == "reactor":
            t = J["chest"] + V((0, H * 0.09, H * 0.02))
            paths.append(shot(P(v), (H * 0.08, H * 0.5, t.z + H * 0.02), t, 70))
        elif v == "joint":               # right knee + elbow area
            t = J["R_knee"].lerp(J["R_hip"], 0.25)
            paths.append(shot(P(v), (t.x + H * 0.35, H * 0.45, t.z + H * 0.05), t, 60))
        elif v == "silhouette":
            silhouette(True)
            paths.append(shot(P(v), (0, H * 4, mid.z), mid, ortho=O))
            silhouette(False)
        elif v == "neutral":
            # flat even lighting: hide coloured rims for a material/neutral read
            hid = [o for o in bpy.data.objects if o.name in ("PRES_RimA", "PRES_RimB")]
            for o in hid:
                o.hide_render = True
            paths.append(shot(P(v), (H * 0.6, H * 2.3, H * 0.55), mid, 50))
            for o in hid:
                o.hide_render = False
        elif v == "cinematic":
            sc = bpy.context.scene
            sc.render.resolution_x, sc.render.resolution_y = res, int(res * 9 / 16)
            paths.append(shot(P(v), (-H * 0.42, H * 0.95, H * 0.16), V((0, 0, H * 0.62)), 24))
            sc.render.resolution_x, sc.render.resolution_y = res, res
        elif v == "scale":
            px = player_proxy()
            for o in px:
                o.location.x += H * 0.42
            sc = bpy.context.scene
            sc.render.resolution_x, sc.render.resolution_y = res, int(res * 0.75)
            paths.append(shot(P(v), (H * 0.25, H * 3.2, H * 0.5), V((H * 0.25, 0, H * 0.45)), 50))
            sc.render.resolution_x, sc.render.resolution_y = res, res
            for o in px:
                bpy.data.objects.remove(o, do_unlink=True)
        elif v == "turntable":
            paths.append(turntable(c, out_dir, samples=max(6, samples // 2)))
    pillars(True)
    return paths


def turntable(c, out_dir, frames=16, samples=8, size=480):
    """Rotates the camera around the character (character is never moved). GIF + strip PNG."""
    from PIL import Image
    H, cid = c.H, c.cid.lower()
    sc = bpy.context.scene
    sc.cycles.samples = samples
    sc.render.resolution_x = sc.render.resolution_y = size
    mid = V((0, 0, H * 0.52))
    tmp = []
    R = H * 2.25
    for i in range(frames):
        a = i / frames * math.tau
        loc = (math.sin(a) * R, math.cos(a) * R, H * 0.62)
        p = os.path.join(out_dir, f"_tt_{i:02d}.png")
        shot(p, loc, mid, 50)
        tmp.append(p)
    ims = [Image.open(p).convert("RGB") for p in tmp]
    gif = os.path.join(out_dir, f"{cid}_turntable.gif")
    ims[0].save(gif, save_all=True, append_images=ims[1:], duration=110, loop=0)
    th = [im.resize((size // 2, size // 2)) for im in ims[::2]]
    strip = Image.new("RGB", (len(th) * (size // 2), size // 2))
    for i, im in enumerate(th):
        strip.paste(im, (i * (size // 2), 0))
    strip.save(os.path.join(out_dir, f"{cid}_turntable_strip.png"))
    for p in tmp:
        os.remove(p)
    return gif


def contact_sheet(paths, out, cols=4, cell=360, title_bg=(14, 16, 20)):
    from PIL import Image
    imgs = [p for p in paths if p.endswith(".png")]
    rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * cell), title_bg)
    for i, p in enumerate(imgs):
        im = Image.open(p).convert("RGB")
        im.thumbnail((cell, cell))
        x, y = (i % cols) * cell + (cell - im.width) // 2, (i // cols) * cell + (cell - im.height) // 2
        sheet.paste(im, (x, y))
    sheet.save(out)
    return out

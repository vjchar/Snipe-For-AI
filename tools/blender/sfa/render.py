"""Preview rendering: Cycles CPU (this pipeline runs headless without a GPU)."""
import math
import bpy
from mathutils import Vector
from .core import look_rot


def setup(profile="nexus", samples=24, res=(1280, 720)):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.cycles.transparent_max_bounces = 4
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"
    world(profile)


def world(profile):
    sc = bpy.context.scene
    w = bpy.data.worlds.get("SFA_World") or bpy.data.worlds.new("SFA_World")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(bg.outputs[0], out.inputs[0])
    if profile == "nexus":
        sky = nt.nodes.new("ShaderNodeTexSky")
        ok = False
        for t in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA", "HOSEK_WILKIE"):
            try:
                sky.sky_type = t
                ok = True
                break
            except TypeError:
                continue
        try:
            sky.sun_elevation = math.radians(28)
            sky.sun_rotation = math.radians(215)
            sky.altitude = 200
        except Exception:
            pass
        nt.links.new(sky.outputs[0], bg.inputs[0])
        bg.inputs[1].default_value = 0.35
        sun = bpy.data.objects.get("LGT_Sun")
        if sun is None:
            sun = bpy.data.objects.new("LGT_Sun", bpy.data.lights.new("LGT_Sun", "SUN"))
            sc.collection.objects.link(sun)
        sun.data.energy = 3.2
        sun.data.angle = math.radians(1.5)
        sun.data.color = (1.0, 0.96, 0.9)
        sun.rotation_euler = (math.radians(62), 0, math.radians(215 - 180))
    else:
        grad = nt.nodes.new("ShaderNodeTexGradient")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, math.radians(-90), 0)
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = (0.30, 0.10, 0.14, 1)
        cr.color_ramp.elements[1].color = (0.14, 0.06, 0.30, 1)
        e = cr.color_ramp.elements.new(0.52); e.color = (0.95, 0.36, 0.14, 1)
        nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], grad.inputs[0])
        nt.links.new(grad.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs[0])
        bg.inputs[1].default_value = 1.5
        sun = bpy.data.objects.get("LGT_Sun")
        if sun is None:
            sun = bpy.data.objects.new("LGT_Sun", bpy.data.lights.new("LGT_Sun", "SUN"))
            sc.collection.objects.link(sun)
        sun.data.energy = 4.0
        sun.data.angle = math.radians(2.5)
        sun.data.color = (1.0, 0.66, 0.45)
        sun.rotation_euler = (math.radians(66), 0, math.radians(150))


def fog(density=0.0008, color=(0.75, 0.85, 1.0), size=6000, z=-50, height=900):
    """Cheap atmospheric depth: one low-density volume box (Blender preview only)."""
    me = bpy.data.meshes.new("FX_Fog")
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co.x *= size; v.co.y *= size; v.co.z = v.co.z * height + z + height / 2
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("FX_Fog", me)
    bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new("FX_FogVolume"); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = density
    vol.inputs["Color"].default_value = (*color, 1)
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    me.materials.append(m)
    ob.hide_select = True
    return ob


def camera(name, loc, target, lens=35, clip_end=12000):
    cam = bpy.data.objects.get(name)
    if cam is None:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        bpy.context.scene.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = look_rot(loc, target)
    cam.data.lens = lens
    cam.data.clip_end = clip_end
    cam.data.clip_start = 0.5
    return cam


def still(cam, path, samples=None):
    sc = bpy.context.scene
    # Cinematic timeline markers bind cameras; Blender re-applies those bindings on every frame update and
    # would silently replace sc.camera. Unbind them for the duration of the still render.
    bound = [(m, m.camera) for m in sc.timeline_markers if m.camera]
    for m, _ in bound:
        m.camera = None
    sc.camera = cam
    if samples:
        sc.cycles.samples = samples
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = path
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        for m, c in bound:
            m.camera = c
    print("RENDERED", path)

"""render.py -- <blend> <out.png> <view> <action|none> <frame> <samples> <w> <h>"""
import sys, math
import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
blend, out, view, action, frame, samples, W, H = a[0], a[1], a[2], a[3], int(a[4]), int(a[5]), int(a[6]), int(a[7])
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
rig = bpy.data.objects["ChatGLT_Rig"]
if action == "none":
    rig.animation_data.action = None
    for pb in rig.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
else:
    rig.animation_data.action = bpy.data.actions[action]
sc.frame_set(frame)

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = samples
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Punchy"

# studio: curved backdrop + 3 area lights
w = bpy.data.worlds.new("w"); sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.014, 0.018, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 3, 0))
floor = bpy.context.active_object
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.subdivide(number_cuts=20); bpy.ops.object.mode_set(mode="OBJECT")
for v in floor.data.vertices:              # sweep the back up into a cyclorama
    yy = v.co.y + 3
    if yy > 1.0: v.co.z = (yy - 1.0) ** 2 * 0.6
for p in floor.data.polygons: p.use_smooth = True
fm = bpy.data.materials.new("floor"); fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.035, 0.04, 0.05, 1)
fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
floor.data.materials.append(fm)

def area(name, loc, energy, size, color, target=(0, 0, 1.1)):
    L = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); sc.collection.objects.link(L)
    L.data.energy = energy; L.data.size = size; L.data.color = color
    L.location = loc
    L.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
area("Key", (-2.2, -2.6, 2.8), 380, 1.6, (1.0, 0.95, 0.9))
area("Fill", (2.6, -2.0, 1.4), 90, 2.5, (0.85, 0.9, 1.0))
area("Rim", (1.4, 2.2, 2.6), 320, 1.0, (0.55, 1.0, 0.85))
area("Rim2", (-1.6, 2.0, 2.2), 160, 1.0, (0.8, 0.9, 1.0))

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
VIEWS = {  # location, look-at, focal length
    "hero": ((1.55, -4.2, 1.25), (0, 0, 0.95), 55),
    "front": ((0, -4.6, 1.0), (0, 0, 0.95), 50),
    "back": ((-1.6, 4.2, 1.3), (0, 0, 0.95), 55),
    "side": ((4.4, -0.3, 1.0), (0, 0, 0.95), 50),
    "face": ((0.35, -1.05, 1.72), (0, -0.05, 1.68), 85),
    "bust": ((0.6, -1.9, 1.55), (0, -0.02, 1.45), 70),
}
loc, look, lens = VIEWS[view]
cam.location = loc; cam.data.lens = lens
cam.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("RENDERED", out)

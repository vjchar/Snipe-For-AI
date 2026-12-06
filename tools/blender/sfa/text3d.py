"""3D text -> mesh (title monument, holographic signage). Uses Blender's built-in font."""
import math
import bpy
from .core import _link


def text_mesh(name, body, size=4.0, extrude=0.4, bevel=0.08, mat=None, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0),
              align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.bevel_resolution = 1
    cu.align_x = align
    cu.align_y = "BOTTOM"
    cu.space_character = 1.08
    tmp = bpy.data.objects.new(name + "_tmp", cu)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    me.name = name
    if mat is not None:
        me.materials.clear()
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    return _link(ob)

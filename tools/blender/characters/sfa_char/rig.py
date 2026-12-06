"""Rig preparation: R15 test armature, rigid bone parenting, articulation poses and a joint-clearance check.

This is Phase 02 rig *preparation* only (no animation library). The clearance check poses the armature
through a set of articulation extremes and reports bone pairs whose geometry starts intersecting compared
with the neutral pose - i.e. armour plates that will clip when the character moves.
"""
import math
import bpy
import bmesh
from mathutils import Vector as V, Euler
from mathutils.bvhtree import BVHTree

from . import skeleton

CHECK_LAYERS = {"Armor", "Helmet", "Reactor", "Body"}

# name -> {bone: (x, y, z) degrees in bone local space}
POSES = {
    "arms_raise_side": {"LeftUpperArm": (0, 0, -55), "RightUpperArm": (0, 0, 55)},
    "arms_forward": {"LeftUpperArm": (70, 0, 0), "RightUpperArm": (70, 0, 0)},
    "elbow_bend": {"LeftLowerArm": (95, 0, 0), "RightLowerArm": (95, 0, 0)},
    "hip_forward": {"LeftUpperLeg": (-70, 0, 0), "RightUpperLeg": (-35, 0, 0)},
    "knee_bend": {"LeftUpperLeg": (-45, 0, 0), "LeftLowerLeg": (90, 0, 0)},
    "head_turn": {"Head": (0, 40, 0)},
    "torso_twist": {"UpperTorso": (0, 25, 0)},
    "crouch": {"LeftUpperLeg": (-70, 0, 0), "RightUpperLeg": (-70, 0, 0), "LeftLowerLeg": (110, 0, 0),
               "RightLowerLeg": (110, 0, 0), "LeftFoot": (-35, 0, 0), "RightFoot": (-35, 0, 0)},
}


def build_armature(c):
    name = f"RIG_{c.cid}"
    arm = bpy.data.objects.get(name)
    if arm is not None:
        return arm
    data = bpy.data.armatures.new(name)
    arm = bpy.data.objects.new(name, data)
    c.colls["Rig"].objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = {}
    for nm, head, tail, parent in skeleton.bones(c.J):
        b = data.edit_bones.new(nm)
        b.head, b.tail = head, tail
        if (tail - head).length < 1e-4:
            b.tail = head + V((0, 0, 0.1))
        b.roll = 0
        if parent:
            b.parent = eb[parent]
        eb[nm] = b
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.data.display_type = "STICK"
    arm.show_in_front = True
    return arm


def parent_parts(c, arm):
    """Rigid skinning: every part with a `bone` property is bone-parented (world transform kept)."""
    n = 0
    for ob in bpy.data.objects:
        b = ob.get("bone")
        if not b or not (ob.name.startswith(f"CH_{c.cid}_") or ob.name.startswith(f"ATT_{c.cid}_")):
            continue
        if b == "HumanoidRootPart" or b not in arm.data.bones:
            b = "LowerTorso" if b != "HumanoidRootPart" else "HumanoidRootPart"
        mw = ob.matrix_world.copy()
        ob.parent = arm
        ob.parent_type = "BONE"
        ob.parent_bone = b
        bpy.context.view_layer.update()
        ob.matrix_world = mw
        n += 1
    return n


def set_pose(arm, pose):
    for pb in arm.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0, 0, 0)
    for b, rot in (pose or {}).items():
        arm.pose.bones[b].rotation_euler = Euler(tuple(math.radians(a) for a in rot))
    bpy.context.view_layer.update()


def _bone_bvh(c):
    groups = {}
    for ob in bpy.data.objects:
        if ob.type != "MESH" or not ob.name.startswith(f"CH_{c.cid}_") or ob.hide_render:
            continue
        if ob.get("layer") not in CHECK_LAYERS or ob.get("stage", 1) != 1:
            continue
        groups.setdefault(ob.parent_bone or ob.get("bone"), []).append(ob)
    out = {}
    for b, obs in groups.items():
        bm = bmesh.new()
        for ob in obs:
            tmp = bmesh.new()
            tmp.from_mesh(ob.data)
            tmp.transform(ob.matrix_world)
            me = bpy.data.meshes.new("_tmp")
            tmp.to_mesh(me)
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
            tmp.free()
        out[b] = BVHTree.FromBMesh(bm)
        bm.free()
    return out


def _overlaps(c):
    T = _bone_bvh(c)
    names = sorted(T)
    res = {}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            n = len(T[a].overlap(T[b]))
            if n:
                res[(a, b)] = n
    return res


def clearance_check(c, arm):
    """Returns {pose: [{pair, new_overlaps}]} relative to the neutral pose."""
    set_pose(arm, None)
    base = _overlaps(c)
    report = {"neutral_overlap_pairs": len(base), "poses": {}}
    for name, pose in POSES.items():
        set_pose(arm, pose)
        cur = _overlaps(c)
        issues = []
        for pair, n in cur.items():
            d = n - base.get(pair, 0)
            if d > 25:                               # ignore grazing contacts at designed joint seams
                issues.append({"pair": list(pair), "new_tri_overlaps": d})
        report["poses"][name] = sorted(issues, key=lambda x: -x["new_tri_overlaps"])
    set_pose(arm, None)
    return report

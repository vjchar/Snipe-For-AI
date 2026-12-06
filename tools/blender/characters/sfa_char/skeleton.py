"""Rig families, proportions and joint layout.

Convention (all characters):
  * 1 unit = 1 stud. Feet on Z=0. Character faces +Y in Blender (= Roblox -Z / LookVector after export).
  * Character LEFT = -X. Builders construct the left side with s=-1 and mirror with s=+1.
  * Neutral pose = A-pose: arms ~50-58 deg below horizontal, slight elbow/knee pre-bend, palms facing the body.
  * Bones use Roblox R15 part names so the rigid parts map 1:1 to R15 MeshParts / Motor6Ds later.
"""
import math
from mathutils import Vector as V

RIG_FAMILIES = {
    "standard_humanoid": "R15-compatible biped, rigid per-bone parts. NEXUS, ABYSS-SEEK, GEMINIX, PROTOTYPE-01",
    "heavy_humanoid": "R15 biped with wide shoulder/pauldron clearance, slower gait set. CLARION",
    "agile_humanoid": "R15 biped, longer limbs, extra spine/forearm blade sockets. GRAVOX",
    "floating_intelligence": "Torso + head + detached floating hands/shards; no legs; hover root. DREAMFORGE",
    "compact": "Short R15 biped (scaled R15 proportions, big head). ECHO",
    "drone": "Root + rotors / gimbals, no limbs (future)",
    "quadruped": "Spine chain + 4 legs (future)",
    "heavy_mech": "Pilot-less biped mech, hydraulic secondary bones (future)",
    "colossal_boss": "Segmented boss rig with per-part damage states (Rogue Titan, future)",
}

R15 = ["LowerTorso", "UpperTorso", "Head",
       "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm", "RightLowerArm", "RightHand",
       "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "RightUpperLeg", "RightLowerLeg", "RightFoot"]

DEFAULT = dict(ankle=0.055, knee=0.285, hip=0.50, waist=0.585, chest=0.70, shoulder=0.80, neck=0.855,
               head=0.925, top=1.0, hip_w=0.082, sh_w=0.175, upper_arm=0.17, fore_arm=0.155, hand=0.085,
               arm_angle=56.0, elbow_fwd=10.0, foot_len=0.15, stance=0.012)


def joints(H, prop=None):
    p = dict(DEFAULT)
    p.update(prop or {})
    J = {"p": p, "H": H}
    z = lambda k: p[k] * H
    J["root"] = V((0, 0, z("hip")))
    J["waist"] = V((0, 0, z("waist")))
    J["chest"] = V((0, 0, z("chest")))
    J["neck"] = V((0, 0, z("neck")))
    J["head"] = V((0, 0, z("head")))
    J["top"] = V((0, 0, z("top")))
    for side, s in (("L", -1), ("R", 1)):
        hx = s * p["hip_w"] * H
        J[side + "_hip"] = V((hx, 0, z("hip") - 0.02 * H))
        J[side + "_knee"] = V((hx + s * p["stance"] * H * 0.5, 0.012 * H, z("knee")))
        J[side + "_ankle"] = V((hx + s * p["stance"] * H, 0, z("ankle")))
        J[side + "_toe"] = J[side + "_ankle"] + V((s * 0.01 * H, p["foot_len"] * H * 0.72, -z("ankle") + 0.02 * H))
        J[side + "_heel"] = J[side + "_ankle"] + V((0, -p["foot_len"] * H * 0.28, -z("ankle") + 0.02 * H))
        sh = V((s * p["sh_w"] * H, 0, z("shoulder")))
        a = math.radians(p["arm_angle"])
        d1 = V((s * math.cos(a), 0, -math.sin(a)))
        b = math.radians(p["elbow_fwd"])
        d2 = (d1 * math.cos(b) + V((0, 1, 0)) * math.sin(b)).normalized()
        J[side + "_shoulder"] = sh
        J[side + "_elbow"] = sh + d1 * p["upper_arm"] * H
        J[side + "_wrist"] = J[side + "_elbow"] + d2 * p["fore_arm"] * H
        J[side + "_hand"] = J[side + "_wrist"] + d2 * p["hand"] * H
    return J


def bones(J):
    """R15 bone list (name, head, tail, parent)."""
    out = [("HumanoidRootPart", J["root"] - V((0, 0, 0.12 * J["H"])), J["root"], None),
           ("LowerTorso", J["root"], J["waist"], "HumanoidRootPart"),
           ("UpperTorso", J["waist"], J["neck"], "LowerTorso"),
           ("Head", J["neck"], J["top"], "UpperTorso")]
    for side, nm in (("L", "Left"), ("R", "Right")):
        out += [(nm + "UpperArm", J[side + "_shoulder"], J[side + "_elbow"], "UpperTorso"),
                (nm + "LowerArm", J[side + "_elbow"], J[side + "_wrist"], nm + "UpperArm"),
                (nm + "Hand", J[side + "_wrist"], J[side + "_hand"], nm + "LowerArm"),
                (nm + "UpperLeg", J[side + "_hip"], J[side + "_knee"], "LowerTorso"),
                (nm + "LowerLeg", J[side + "_knee"], J[side + "_ankle"], nm + "UpperLeg"),
                (nm + "Foot", J[side + "_ankle"], J[side + "_toe"], nm + "LowerLeg")]
    return out

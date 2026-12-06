"""Character builder + the generic mechanical humanoid.

A character = inner mechanical body (graphite) + joints (actuators) + outer armour shells + signature
pieces (helmet, reactor, pauldrons, accessories) supplied per design through a `style` dict.
Every mesh is registered with the R15 bone it rides on (rigid weighting) and a source layer/collection.
"""
import math
import bpy
from mathutils import Vector as V

from sfa.core import empty
from . import geo, mats, skeleton

LAYERS = ["Body", "Armor", "Joints", "Reactor", "Helmet", "Accessories", "Evolution", "FX_Markers", "Collision",
          "Rig", "Presentation"]
FWD, UP = V((0, 1, 0)), V((0, 0, 1))


def _coll(name, parent=None):
    parent = parent or bpy.context.scene.collection
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        parent.children.link(c)
    return c


class Char:
    def __init__(self, cid, H, palette, rig="standard_humanoid", prop=None, style=None):
        self.cid, self.H, self.rig = cid, H, rig
        self.palette = palette
        self.M = mats.build(cid, palette)
        self.J = skeleton.joints(H, prop)
        self.st = style or {}
        top = _coll(cid)
        self.colls = {L: _coll(f"{cid}_{L}", top) for L in LAYERS}
        self.root = empty(f"CH_{cid}_Root", (0, 0, 0), kind="ARROWS", size=H * 0.2)
        self._move(self.root, "Rig")

    # -- registration ------------------------------------------------------------
    def _move(self, ob, layer):
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        self.colls[layer].objects.link(ob)

    def put(self, ob, bone, layer="Armor", bevel=None, stage=1, segs=2):
        if not ob.name.startswith("CH_"):
            ob.name = f"CH_{self.cid}_{ob.name}"
        if ob.data is not None and ob.type == "MESH":
            ob.data.name = ob.name
        ob["bone"], ob["layer"], ob["stage"] = bone, layer, stage
        self._move(ob, layer)
        if bevel:
            geo.bevel_mod(ob, bevel, segs=segs)
        return ob

    def m(self, role):
        return self.M[role]

    def att(self, name, loc, bone, purpose, **props):
        ob = empty(f"ATT_{self.cid}_{name}", tuple(loc), kind="SPHERE", size=self.H * 0.03,
                   props={"bone": bone, "purpose": purpose, **props})
        ob["layer"] = "FX_Markers"
        self._move(ob, "FX_Markers")
        return ob

    def h(self, f):
        return f * self.H

    def role_side(self, s, default="armor"):
        sr = self.st.get("side_role")
        return sr[s] if sr else default

    def bone_side(self, s, base):
        return ("Left" if s < 0 else "Right") + base


# ============================================================================ generic body
def legs(c, st):
    J, h = c.J, c.h
    p, pc = st.get("p", 2.6), st.get("p_core", 2.2)
    k = st.get("leg_scale", 1.0)
    for side, s in (("L", -1), ("R", 1)):
        hip, knee, ank = J[side + "_hip"], J[side + "_knee"], J[side + "_ankle"]
        UL, LL, FT = c.bone_side(s, "UpperLeg"), c.bone_side(s, "LowerLeg"), c.bone_side(s, "Foot")
        ar = c.role_side(s)
        # inner mechanics
        c.put(geo.loft(f"{side}Thigh_Core", geo.seg_path(hip, knee, [(0.0, h(.034) * k, h(.034) * k), (0.5, h(.036) * k, h(.032) * k),
                                                                  (1.0, h(.026) * k, h(.026) * k)], pc), 14, c.m("body")), UL, "Body")
        c.put(geo.loft(f"{side}Shin_Core", geo.seg_path(knee, ank, [(0.0, h(.026) * k, h(.026) * k), (1.0, h(.021) * k, h(.021) * k)], pc), 12,
                       c.m("body")), LL, "Body")
        # hydraulic piston on the back of the shin
        bk = V((0, -h(.03) * k, 0))
        c.put(geo.cyl_ax(f"{side}Calf_Piston", knee + bk + V((0, 0, -h(.03))), ank + bk * 0.7 + V((0, 0, h(.05))), h(.007), 8,
                         c.m("metal")), LL, "Body")
        # thigh armour: front + outer plates
        tp = st.get("thigh", [(0.0, .044, .046), (0.22, .054, .055), (0.55, .050, .050), (0.85, .038, .040), (0.97, .032, .034)])
        path = geo.seg_path(hip + V((0, 0, -h(.01))), knee, [(t, h(a) * k, h(b) * k) for t, a, b in tp], p)
        # front plate split into an upper and lower panel (panel segmentation)
        c.put(geo.shell_dir(f"{side}Thigh_Front", path[:3] + [(path[2][0].lerp(path[3][0], 0.35),) + path[2][1:]],
                            FWD + V((s * 0.25, 0, 0)), st.get("thigh_w", 135), h(.008), 12, c.m(ar)), UL, "Armor", bevel=h(.0025))
        c.put(geo.shell_dir(f"{side}Thigh_Lower", [(path[2][0].lerp(path[3][0], 0.5),) + tuple(x * 1.02 for x in path[2][1:3]) + path[2][3:]]
                            + path[3:], FWD + V((s * 0.15, 0, 0)), st.get("thigh_w", 135) - 15, h(.008), 10,
                            c.m(st.get("thigh_lower_role", ar))), UL, "Armor", bevel=h(.0025))
        c.put(geo.shell_dir(f"{side}Thigh_Outer", [(q[0] + V((0, -h(.004), 0)),) + tuple(x + h(.006) for x in q[1:3]) + q[3:]
                                                   for q in path[:2]] + [path[2]], V((s, -0.35, 0)), 95, h(.007), 8,
                            c.m(st.get("thigh_outer_role", "armor2"))), UL, "Armor", bevel=h(.002))
        # knee: hinge + guard
        ax = V((1, 0, 0))
        c.put(geo.cyl_ax(f"{side}Knee_Hinge", knee - ax * h(.03) * k, knee + ax * h(.03) * k, h(.026) * k, 14, c.m("joint")), LL, "Joints")
        for e in (-1, 1):
            c.put(geo.cyl_ax(f"{side}Knee_Cap{e:+d}", knee + ax * e * h(.03) * k, knee + ax * e * h(.036) * k, h(.02) * k, 12,
                             c.m("metal")), LL, "Joints")
        kg = st.get("knee_guard", 1.0)
        c.put(geo.shell_dir(f"{side}Knee_Guard", geo.seg_path(knee + V((0, 0, h(.035))), knee - V((0, 0, h(.045))),
                                                             [(0, h(.03) * kg, h(.03) * kg), (0.5, h(.042) * kg, h(.04) * kg), (1, h(.03) * kg, h(.03) * kg)], p),
                            FWD, 130, h(.009), 10, c.m(ar)), LL, "Armor", bevel=h(.002))
        # greave
        gp = st.get("greave", [(0.04, .034, .040), (0.25, .042, .050), (0.6, .038, .043), (0.97, .027, .030)])
        gpath = geo.seg_path(knee - V((0, 0, h(.02))), ank + V((0, 0, h(.01))), [(t, h(a) * k, h(b) * k) for t, a, b in gp], p)
        c.put(geo.shell_dir(f"{side}Greave", gpath[:3], FWD, st.get("greave_w", 150), h(.009), 12, c.m(ar)), LL, "Armor", bevel=h(.0025))
        c.put(geo.shell_dir(f"{side}Greave_Low", [(gpath[2][0] - V((0, 0, h(.012))),) + tuple(x * 0.97 for x in gpath[2][1:3]) + gpath[2][3:],
                                                  gpath[3]], FWD, st.get("greave_w", 150) - 20, h(.008), 10,
                            c.m(st.get("greave_low_role", "metal"))), LL, "Armor", bevel=h(.002))
        cpath = [(q[0] - FWD * h(.006),) + (q[1] * 1.08, q[2] * 1.12) + q[3:] for q in gpath[:3]]
        c.put(geo.shell_dir(f"{side}Calf", cpath, -FWD + V((s * 0.4, 0, 0)), 110, h(.007), 8,
                            c.m(st.get("calf_role", "armor2"))), LL, "Armor", bevel=h(.002))
        # ankle + foot
        c.put(geo.ball(f"{side}Ankle", ank, h(.022) * k, c.m("joint"), 12, 8), FT, "Joints")
        foot(c, st, side, s, FT, ar)
        # hip ball joint
        c.put(geo.ball(f"{side}Hip_Joint", hip + V((0, 0, h(.005))), h(.034) * k, c.m("joint"), 14, 10), UL, "Joints")


def foot(c, st, side, s, bone, ar):
    J, h = c.J, c.h
    ank, toe, heel = J[side + "_ankle"], J[side + "_toe"], J[side + "_heel"]
    fw = st.get("foot_w", 1.0)
    zc = h(.022)
    a = V((heel.x, heel.y, zc)); b = V((toe.x, toe.y, zc * 0.7))
    pf = st.get("p_foot", 3.0)
    path = geo.seg_path(a, b, [(0.0, h(.03) * fw, h(.022)), (0.25, h(.036) * fw, h(.028)), (0.6, h(.036) * fw, h(.024)),
                               (0.92, h(.028) * fw, h(.014)), (1.0, h(.02) * fw, h(.008))], pf)
    c.put(geo.loft(f"{side}Boot", path, 14, c.m("body"), ref=(1, 0, 0)), bone, "Body", bevel=h(.002))
    # toe cap and instep armour
    c.put(geo.shell_dir(f"{side}Toe_Cap", path[2:], UP + FWD * 0.3, 170, h(.007), 10, c.m(ar), ref=(1, 0, 0)), bone, "Armor",
          bevel=h(.002))
    c.put(geo.shell_dir(f"{side}Instep", geo.seg_path(ank + V((0, h(.012), -h(.01))), a.lerp(b, 0.6) + V((0, 0, h(.018))),
                                                      [(0, h(.026) * fw, h(.022)), (1, h(.03) * fw, h(.02))], pf),
                        FWD + UP, 160, h(.007), 10, c.m(st.get("instep_role", "metal")), ref=(1, 0, 0)), bone, "Armor", bevel=h(.0015))
    # sole
    mid = a.lerp(b, 0.45)
    c.put(geo.obox(f"{side}Sole", V((mid.x, mid.y, h(.006))), (1, 0, 0), (0, 1, 0),
                   (h(.068) * fw, (b - a).length * 1.04, h(.012)), c.m("dark"), bevel=h(.003)), bone, "Body")
    c.put(geo.cyl_ax(f"{side}Heel_Spur", V((heel.x, heel.y + h(.01), h(.03))), V((heel.x, heel.y - h(.012), h(.024))),
                     h(.014), 10, c.m("metal")), bone, "Joints")


def arms(c, st):
    J, h = c.J, c.h
    p, pc = st.get("p", 2.6), st.get("p_core", 2.2)
    k = st.get("arm_scale", 1.0)
    for side, s in (("L", -1), ("R", 1)):
        sh, el, wr, hd = J[side + "_shoulder"], J[side + "_elbow"], J[side + "_wrist"], J[side + "_hand"]
        UA, LA, HA = c.bone_side(s, "UpperArm"), c.bone_side(s, "LowerArm"), c.bone_side(s, "Hand")
        ar = c.role_side(s)
        d1 = (el - sh).normalized()
        d2 = (wr - el).normalized()
        out = V((s, 0, 0))
        c.put(geo.ball(f"{side}Shoulder_Ball", sh, h(.034) * k, c.m("joint"), 14, 10), UA, "Joints")
        c.put(geo.loft(f"{side}UpperArm_Core", geo.seg_path(sh + d1 * h(.02), el, [(0, h(.026) * k, h(.026) * k), (0.5, h(.028) * k, h(.027) * k),
                                                                                (1, h(.021) * k, h(.021) * k)], pc), 12, c.m("body")), UA, "Body")
        up_prof = st.get("upperarm", [(0.15, .038, .036), (0.55, .042, .040), (0.95, .032, .031)])
        c.put(geo.shell_dir(f"{side}UpperArm_Plate", geo.seg_path(sh, el, [(t, h(a) * k, h(b) * k) for t, a, b in up_prof], p),
                            out + UP * 0.3, st.get("upperarm_w", 170), h(.007), 10, c.m(ar)), UA, "Armor", bevel=h(.002))
        # elbow hinge (axis perpendicular to the arm plane)
        ax = d1.cross(FWD).normalized()
        c.put(geo.cyl_ax(f"{side}Elbow_Hinge", el - ax * h(.024) * k, el + ax * h(.024) * k, h(.021) * k, 12, c.m("joint")), LA, "Joints")
        c.put(geo.shell_dir(f"{side}Elbow_Cop", geo.seg_path(el - d1 * h(.025), el + d2 * h(.03), [(0, h(.026), h(.026)), (0.5, h(.032), h(.032)),
                                                                                                (1, h(.024), h(.024))], p),
                            -FWD + out * 0.4, 140, h(.006), 8, c.m("metal")), LA, "Armor", bevel=h(.0015))
        c.put(geo.loft(f"{side}Forearm_Core", geo.seg_path(el, wr, [(0, h(.021) * k, h(.021) * k), (1, h(.018) * k, h(.017) * k)], pc), 12,
                       c.m("body")), LA, "Body")
        fa = st.get("forearm", [(0.1, .034, .033), (0.45, .040, .038), (0.92, .031, .030)])
        fpath = geo.seg_path(el, wr, [(t, h(a) * k, h(b) * k) for t, a, b in fa], p)
        c.put(geo.shell_dir(f"{side}Gauntlet", fpath, out + FWD * 0.2, st.get("gauntlet_w", 250), h(.008), 14, c.m(ar)), LA, "Armor",
              bevel=h(.002))
        c.put(geo.shell_dir(f"{side}Gauntlet_Trim", [fpath[-2], (fpath[-1][0] + d2 * h(.006),) + fpath[-1][1:]], out, 300, h(.006), 14,
                            c.m(st.get("cuff_role", "metal"))), LA, "Armor")
        c.put(geo.ball(f"{side}Wrist", wr, h(.017) * k, c.m("joint"), 10, 8), HA, "Joints")
        hand(c, st, side, s, wr, hd, HA, ar)


def hand(c, st, side, s, wr, tip, bone, ar):
    h = c.h
    k = st.get("hand_scale", 1.0)
    u = (tip - wr).normalized()
    v = (FWD - u * FWD.dot(u)).normalized()           # across the palm, towards the front (thumb side)
    w = u.cross(v)                                    # palm normal
    if w.dot(V((-s, 0, 0))) < 0:                      # make w point toward the body (palm faces in)
        w = -w
    L, W, T = h(.042) * k, h(.038) * k, h(.017) * k
    pc = wr + u * (L / 2 + h(.006))
    c.put(geo.obox(f"{side}Palm", pc, u, v, (L, W, T), c.m("body"), bevel=h(.004), segs=2), bone, "Body")
    c.put(geo.obox(f"{side}Hand_Back", pc - w * T * 0.55 + u * h(.002), u, v, (L * 0.92, W * 0.95, T * 0.3), c.m(ar),
                   bevel=h(.003), segs=2), bone, "Armor")
    # four fingers, three phalanges each, relaxed curl toward the palm
    segs_len = [h(.019) * k, h(.015) * k, h(.012) * k]
    curl = [math.radians(a) for a in st.get("curl", (14, 26, 24))]
    for fi in range(4):
        off = (fi - 1.5) / 1.5 * W * 0.38
        base = pc + u * (L / 2) + v * off
        d = u.copy()
        fw = W * 0.2 * (0.92 if fi in (0, 3) else 1.0)
        for si, sl in enumerate(segs_len):
            d = (d * math.cos(curl[si]) + w * math.sin(curl[si])).normalized()
            ln = sl * (0.85 if fi == 3 else 1.0)
            c.put(geo.obox(f"{side}F{fi}_{si}", base + d * ln / 2, d, v, (ln * 0.92, fw, T * 0.62),
                           c.m("metal" if si == 0 else "joint" if si == 1 else "metal"), bevel=h(.0018)), bone, "Body")
            base = base + d * ln
    # thumb
    tb = pc - u * (L * 0.15) + v * (W * 0.5)
    d = (u * 0.55 + v * 0.65 + w * 0.5).normalized()
    for si, sl in enumerate([h(.018) * k, h(.015) * k]):
        c.put(geo.obox(f"{side}Thumb_{si}", tb + d * sl / 2, d, w.cross(d), (sl * 0.92, W * 0.22, T * 0.65), c.m("metal"),
                       bevel=h(.0018)), bone, "Body")
        tb = tb + d * sl
        d = (d * math.cos(0.35) + w * math.sin(0.35)).normalized()


def torso(c, st):
    """Pelvis, abdomen segments, torso core, spine, neck. Chest armour is design-specific (st['chest'])."""
    J, h = c.J, c.h
    p = st.get("p", 2.6)
    r = (1, 0, 0)
    root, waist, neck = J["root"], J["waist"], J["neck"]
    cw, cd = st.get("chest_w", 1.0), st.get("chest_d", 1.0)
    # torso core (inner mechanics), ref X so angle 90deg = front
    core = [(root + V((0, 0, -h(.03))), h(.085), h(.055), 2.4), (root + V((0, 0, h(.03))), h(.092), h(.06), 2.4),
            (waist, h(.058), h(.046), 2.2), (J["chest"] - V((0, 0, h(.04))), h(.098) * cw, h(.062) * cd, 2.4),
            (J["chest"] + V((0, 0, h(.04))), h(.125) * cw, h(.072) * cd, 2.6), (neck - V((0, 0, h(.02))), h(.08) * cw, h(.055), 2.4),
            (neck, h(.04), h(.035), 2.0)]
    c.put(geo.loft("Torso_Core", core, 20, c.m("body"), ref=r), "UpperTorso", "Body")
    # pelvis armour: belt + front plate + side tassets
    pz = root.z
    belt = [(V((0, 0, pz - h(.02))), h(.092), h(.066), p), (V((0, 0, pz + h(.025))), h(.084), h(.062), p)]
    c.put(geo.shell("Belt", belt, 0, math.tau * 0.999, h(.01), 28, c.m(st.get("belt_role", "metal")), ref=r), "LowerTorso", "Armor",
          bevel=h(.002))
    c.put(geo.shell_dir("Pelvis_Front", [(V((0, h(.012), pz - h(.075))), h(.03), h(.05), p), (V((0, h(.006), pz - h(.045))), h(.058), h(.068), p),
                                         (V((0, h(.004), pz - h(.018))), h(.078), h(.072), p)],
                        FWD, 70, h(.01), 10, c.m(st.get("pelvis_role", "armor")), ref=r), "LowerTorso", "Armor", bevel=h(.002))
    tl = st.get("tasset_len", 0.075)
    for s in (-1, 1):
        for i, (dirv, w) in enumerate(((V((s, 0.15, 0)), 60), (V((s * 0.5, -1, 0)), 55))):
            c.put(geo.shell_dir(f"Tasset_{'L' if s < 0 else 'R'}{i}",
                                [(V((0, 0, pz - h(.005))), h(.104), h(.074), p), (V((0, 0, pz - h(tl))), h(.118), h(.088), p)],
                                dirv, w, h(.008), 8, c.m(c.role_side(s, st.get("tasset_role", "armor2"))), ref=r),
                  "LowerTorso", "Armor", bevel=h(.002))
    # abdomen: stacked segmented bands (flexible zone between pelvis and chest)
    nseg = st.get("abs_segments", 3)
    z0, z1 = pz + h(.035), J["chest"].z - h(.055)
    for i in range(nseg):
        za = z0 + (z1 - z0) * i / nseg
        zb = za + (z1 - z0) / nseg * 0.78
        rx = h(.064 + .014 * i / max(1, nseg - 1))
        c.put(geo.shell_dir(f"Abs_{i}", [(V((0, h(.004), za)), rx, h(.052), p), (V((0, h(.006), zb)), rx * 1.06, h(.056), p)],
                            FWD, 130, h(.008), 12, c.m(st.get("abs_role", "armor2")), ref=r), "UpperTorso" if i else "LowerTorso", "Armor",
              bevel=h(.002))
    # spine (back) - vertebrae
    nv = 7
    for i in range(nv):
        z = waist.z - h(.03) + (neck.z - waist.z) * i / (nv - 1) * 0.95
        y = -h(.062) * (1 - 0.25 * math.sin(math.pi * i / (nv - 1)))
        c.put(geo.obox(f"Spine_{i}", V((0, y - h(.012), z)), (1, 0, 0), (0, 1, 0), (h(.034), h(.026), h(.022)), c.m("metal"),
                       bevel=h(.004)), "UpperTorso", "Body")
    # neck: core + tendons
    c.put(geo.cyl_ax("Neck_Core", neck - V((0, 0, h(.01))), J["head"] - V((0, 0, h(.035))), h(.024), 12, c.m("joint")), "Head", "Joints")
    for s in (-1, 1):
        c.put(geo.cyl_ax(f"Neck_Tendon{s:+d}", neck + V((s * h(.03), h(.012), -h(.01))), J["head"] + V((s * h(.018), h(.016), -h(.05))),
                         h(.006), 8, c.m("metal")), "Head", "Body")


def body(c, st):
    skip = st.get("skip", ())
    torso(c, st)
    if "legs" not in skip:
        legs(c, st)
    if "arms" not in skip:
        arms(c, st)
    for fn in ("chest", "pauldron", "helmet", "reactor", "back", "extras"):
        f = st.get(fn)
        if f is None:
            continue
        if fn == "pauldron":
            for s in (-1, 1):
                f(c, s)
        else:
            f(c)
    markers_common(c)


def markers_common(c):
    J, h = c.J, c.h
    c.att("Head_Top", J["top"] + V((0, 0, h(.02))), "Head", "overhead UI / nameplate")
    c.att("Chest_Reactor", J["chest"] + V((0, h(.1), 0)), "UpperTorso", "reactor VFX / ability charge")
    c.att("Ground", V((0, 0, 0.05)), "HumanoidRootPart", "ground effects / ultimate decal")
    c.att("Back", J["chest"] + V((0, -h(.12), 0)), "UpperTorso", "back VFX / evolution modules")
    for side, nm in (("L", "Left"), ("R", "Right")):
        c.att(f"{nm}Grip", J[side + "_hand"] - (J[side + "_hand"] - J[side + "_wrist"]) * 0.35, nm + "Hand", "weapon grip")
        c.att(f"{nm}Foot", J[side + "_ankle"] * V((1, 1, 0)), nm + "Foot", "footstep VFX")

"""PROTOTYPE-01 - Code Collective - Common Assault. Original character; the upgrade-path test frame.

Industrial and boxy (p >= 4): bolted steel plates, orange hazard-striped shoulder blocks, a cage-grill helm with a
single green bar visor, an exposed caged reactor, and a rear mounting rail with empty upgrade hardpoints. Every
hardpoint is an ATT_ socket so later upgrades bolt on without remodelling. Steel / orange / blue / green.
"""
import math
from mathutils import Vector as V

from . import geo, parts
from .humanoid import Char, body, FWD, UP

PALETTE = {
    "armor": ("steel", "#8A9099"), "armor2": ("ceramic", "#E8731C"), "metal": ("steel", "#5D6570"),
    "body": ("graphite", "#1A1C1F"), "joint": ("joint", "#2A2D31"), "accent": ("energy", "#6BFF5A"),
    "energy": ("energy", "#6BFF5A"), "visor": ("visor", "#8CFF6B"), "holo": ("holo", "#9CFF8C"),
    "crystal": ("crystal", "#C8FFB8"), "dark": ("graphite", "#0E0F11"), "trim": ("brushed", "#3A7BD5"),
}
H = 6.8
P = 4.5
META = dict(id="PROTOTYPE_01", faction="code_collective", rarity="common", tier="starter")


def chest(c):
    h = c.h
    rings = [(.645, .09, .066, P, 0, .004), (.70, .114, .078, P, 0, .007), (.75, .122, .08, P, 0, .006), (.795, .112, .074, P, 0, .002)]
    parts.torso_plate(c, "Chest_Plate", rings, (0, 1, 0), 110, "armor", bevel=.002)
    parts.torso_plate(c, "Chest_Back", rings, (0, -1, 0), 120, "armor", bevel=.002)
    for s in (-1, 1):
        parts.torso_plate(c, f"Side_{'L' if s < 0 else 'R'}", rings, (s, 0, 0), 60, "trim", thick=.009)
        for i, z in enumerate((.67, .78)):
            c.put(geo.cyl_ax(f"Bolt_{'L' if s < 0 else 'R'}{i}", V((s * h(.075), h(.088), h(z))), V((s * h(.075), h(.096), h(z))), h(.007), 6,
                             c.m("metal")), "UpperTorso", "Armor")


def pauldron(c, s):
    J, h = c.J, c.h
    sd = "L" if s < 0 else "R"
    sh = J[sd + "_shoulder"]
    ctr = sh + V((s * h(.03), 0, h(.012)))
    bone = c.bone_side(s, "UpperArm")
    c.put(geo.obox(f"Pauldron_{sd}", ctr, (1, 0, 0), (0, 1, 0), (h(.11), h(.12), h(.07)), c.m("armor2"), bevel=h(.006), segs=1), bone, "Armor")
    for k in range(3):     # hazard stripes on the outer face
        y = -h(.04) + k * h(.04)
        c.put(geo.blade(f"Hazard_{sd}{k}", [ctr + V((s * h(.056), y, h(.034))), ctr + V((s * h(.056), y + h(.018), h(.034))),
                                           ctr + V((s * h(.056), y + h(.036), -h(.034))), ctr + V((s * h(.056), y + h(.018), -h(.034)))],
                        h(.004), c.m("dark")), bone, "Armor")
    c.att(f"Upgrade_Shoulder_{sd}", ctr + V((0, 0, h(.04))), bone, "upgrade hardpoint (shoulder launcher / shield)", empty=True)


def helmet(c):
    h = c.h
    prof = [(.872, .045, .052, .006), (.90, .056, .064, .006), (.95, .058, .066, .004), (.985, .052, .06, 0), (1.0, .04, .048, -.002)]
    sh = parts.helmet_shell(c, prof, 4.5)
    parts.visor(c, sh, .935, .948, .058, .066, width=120, p=4.5)
    parts.head_core(c)
    for i in range(5):     # cage grill bars over the lower face
        x = (-2 + i) * h(.016)
        c.put(geo.cyl_ax(f"Grill{i}", V((x, h(.074), h(.878))), V((x, h(.074), h(.928))), h(.004), 6, c.m("metal")), "Head", "Helmet")
    c.put(geo.obox("Grill_Frame", V((0, h(.073), h(.928))), (1, 0, 0), (0, 1, 0), (h(.09), h(.01), h(.008)), c.m("trim")), "Head", "Helmet")
    c.put(geo.obox("Helm_Fin", V((0, -h(.01), h(1.005))), (0, 1, 0), (1, 0, 0), (h(.1), h(.012), h(.018)), c.m("armor2"), bevel=h(.003)),
          "Head", "Helmet")


def reactor(c):
    h = c.h
    F = V((0, h(.095), h(.725)))
    c.put(geo.ball("Reactor_Core", F, h(.022), c.m("energy"), 12, 8), "UpperTorso", "Reactor")
    for i in range(4):
        a = i / 4 * math.tau + math.pi / 4
        o = V((math.cos(a) * h(.026), 0, math.sin(a) * h(.026)))
        c.put(geo.cyl_ax(f"Cage{i}", F + o - FWD * h(.012), F + o * 0.6 + FWD * h(.024), h(.004), 6, c.m("metal")), "UpperTorso", "Reactor")
    parts.ring(c, "Reactor_Mount", F - FWD * h(.01), (0, 1, 0), .028, .04, .008, "trim", "UpperTorso", "Reactor", n=4, p=1.0)


def back(c):
    h = c.h
    c.put(geo.obox("Rail", V((0, -h(.1), h(.72))), (1, 0, 0), (0, 1, 0), (h(.15), h(.02), h(.03)), c.m("metal"), bevel=h(.003)), "UpperTorso", "Armor")
    c.put(geo.obox("Rail_V", V((0, -h(.095), h(.68))), (1, 0, 0), (0, 1, 0), (h(.03), h(.02), h(.14)), c.m("metal"), bevel=h(.003)),
          "UpperTorso", "Armor")
    for s in (-1, 1):
        p = V((s * h(.06), -h(.115), h(.72)))
        c.put(geo.obox(f"Hardpoint_{'L' if s < 0 else 'R'}", p, (1, 0, 0), (0, 1, 0), (h(.03), h(.015), h(.03)), c.m("armor2"), bevel=h(.003)),
              "UpperTorso", "Armor")
        c.att(f"Upgrade_Back_{'L' if s < 0 else 'R'}", p - FWD * h(.01), "UpperTorso", "upgrade hardpoint (back module)", empty=True)


def extras(c):
    J, h = c.J, c.h
    c.att("Upgrade_Arm_R", J["R_elbow"].lerp(J["R_wrist"], .5) + V((h(.04), 0, 0)), "RightLowerArm", "upgrade hardpoint (arm weapon)", empty=True)
    c.att("Upgrade_Head", J["top"] + V((0, -h(.02), 0)), "Head", "upgrade hardpoint (sensor)", empty=True)
    c.att("Ultimate_Field", V((0, 0, 0.05)), "HumanoidRootPart", "assault burst origin", radius=10)


STYLE = dict(p=P, p_core=3.5, p_foot=4.5, chest=chest, pauldron=pauldron, helmet=helmet, reactor=reactor, back=back, extras=extras,
             thigh_outer_role="armor2", calf_role="trim", abs_role="metal", tasset_role="armor2", belt_role="trim", instep_role="armor2")


def build(stage=1):
    c = Char("PROTOTYPE_01", H, PALETTE, "standard_humanoid", prop=dict(sh_w=0.17), style=STYLE)
    body(c, STYLE)
    return c

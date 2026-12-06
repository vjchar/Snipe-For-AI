"""DREAMFORGE - The Architects - Mythic Reality Architect (floating_intelligence rig).

Unconventional silhouette: no legs - the torso tapers into a hovering crystalline spire; no upper arms - detached
gauntlet hands float beside the body; an abstract faceted head inside a tilted visor ring; floating crystal
pauldrons; and a large 'imagination aperture' ring of shards behind the back. Purple iridescent.
Mythic tier: reviewed separately against the budget.
"""
import math
from mathutils import Vector as V

from . import geo, parts
from .humanoid import Char, body, hand, FWD, UP

PALETTE = {
    "armor": ("celestial", "#B79CFF"), "armor2": ("graphite", "#2A1748"), "metal": ("polished", "#E6DBFF"),
    "body": ("graphite", "#160C26"), "joint": ("joint", "#2B1D45"), "accent": ("energy", "#FF5AF0"),
    "energy": ("energy", "#D86BFF"), "visor": ("visor", "#FF8AF4"), "holo": ("holo", "#C9A8FF"),
    "crystal": ("crystal", "#C8A8FF"), "dark": ("graphite", "#0A0612"), "trim": ("polished", "#F2E8FF"),
}
H = 7.6
P = 2.4
META = dict(id="DREAMFORGE", faction="architects", rarity="mythic", tier="mythic")


def chest(c):
    h = c.h
    rings = [(.62, .07, .056, P, 0, .004), (.68, .1, .072, P, 0, .007), (.74, .12, .08, P, 0, .007), (.79, .108, .072, P, 0, .002)]
    parts.torso_plate(c, "Mantle", rings, (0, 1, 0), 140, "armor")
    parts.torso_plate(c, "Mantle_Back", rings, (0, -1, 0), 140, "armor2")
    parts.torso_plate(c, "Collar", [(.79, .11, .074, P), (.845, .06, .05, P)], (0, 1, 0), 300, "trim", thick=.008, n=20)
    # hovering spire replacing legs (LowerTorso)
    sp = [(V((0, 0, h(.53))), h(.09), h(.064), P), (V((0, 0, h(.46))), h(.085), h(.062), P), (V((0, h(.01), h(.38))), h(.06), h(.046), 2.0),
          (V((0, h(.02), h(.3))), h(.035), h(.03), 1.6), (V((0, h(.03), h(.22))), h(.004), h(.004), 1.4)]
    c.put(geo.loft("Spire", sp, 16, c.m("armor"), ref=parts.X), "LowerTorso", "Armor", bevel=h(.002))
    for i in range(3):
        a = i / 3 * math.tau + .4
        p = V((math.cos(a) * h(.09), math.sin(a) * h(.07), h(.3 - i * .03)))
        c.put(geo.octa(f"Spire_Shard{i}", p, h(.012), h(.012), h(.035), c.m("crystal")), "LowerTorso", "Accessories")
    parts.ring(c, "Hover_Ring", V((0, h(.02), h(.26))), (0, 0, 1), .06, .07, .006, "energy", "LowerTorso", n=32)
    c.att("Hover_Core", V((0, h(.03), h(.22))), "LowerTorso", "hover emitter VFX")


def pauldron(c, s):
    J, h = c.J, c.h
    sd = "L" if s < 0 else "R"
    p = J[sd + "_shoulder"] + V((s * h(.05), 0, h(.035)))
    c.put(geo.octa(f"Pauldron_{sd}", p, h(.06), h(.04), h(.035), c.m("crystal"),
                   axes=(V((s * .9, 0, .44)).normalized(), V((0, 1, 0)), V((-s * .44, 0, .9)).normalized())), c.bone_side(s, "UpperArm"), "Armor")
    c.put(geo.octa(f"Pauldron_Core_{sd}", p, h(.02), h(.02), h(.014), c.m("energy")), c.bone_side(s, "UpperArm"), "Armor")
    # floating gauntlet + hand (no upper/lower arm geometry)
    wr, tip = J[sd + "_wrist"] + V((s * h(.03), 0, h(.02))), J[sd + "_hand"] + V((s * h(.03), 0, h(.02)))
    el = J[sd + "_elbow"] + V((s * h(.03), 0, h(.02)))
    c.put(geo.loft(f"{sd}Gauntlet", [(el.lerp(wr, .45), h(.022), h(.022), 1.6), (el.lerp(wr, .7), h(.038), h(.036), 1.6),
                                     (wr - (wr - el).normalized() * h(.01), h(.03), h(.028), 1.6)], 8, c.m("armor"), ref=parts.X),
          c.bone_side(s, "LowerArm"), "Armor", bevel=h(.002))
    parts.ring(c, f"{sd}Wrist_Ring", el.lerp(wr, .6), (wr - el), .045, .05, .004, "energy", c.bone_side(s, "LowerArm"), n=24)
    hand(c, c.st, sd, s, wr, tip, c.bone_side(s, "Hand"), "armor")


def helmet(c):
    h = c.h
    hd = V((0, h(.01), h(.93)))
    c.put(geo.octa("Head_Facet", hd, h(.05), h(.055), h(.075), c.m("armor")), "Head", "Helmet")
    c.put(geo.octa("Head_Core", hd + V((0, h(.03), 0)), h(.02), h(.03), h(.03), c.m("visor")), "Head", "Helmet")
    parts.ring(c, "Visor_Ring", hd, (0, 0.25, 1), .07, .08, .01, "trim", "Head", "Helmet", n=32)
    parts.ring(c, "Visor_Ring_Glow", hd + V((0, 0, h(.004))), (0, 0.25, 1), .081, .086, .004, "accent", "Head", "Helmet", n=32)
    for i in range(5):
        a = math.radians(-60 + i * 30)
        b = hd + V((math.sin(a) * h(.04), -h(.01), h(.06) + math.cos(a) * h(.02)))
        c.put(geo.octa(f"Crown{i}", b + V((math.sin(a) * h(.02), 0, h(.035))), h(.008), h(.008), h(.03 + (2 - abs(i - 2)) * .01),
                       c.m("crystal"), axes=(V((math.cos(a), 0, -math.sin(a))), V((0, 1, 0)), V((math.sin(a), 0, math.cos(a))))), "Head", "Helmet")


def reactor(c):
    h = c.h
    F = V((0, h(.092), h(.72)))
    c.put(geo.octa("Reactor_Core", F, h(.02), h(.014), h(.03), c.m("accent")), "UpperTorso", "Reactor")
    parts.ring(c, "Reactor_Ring", F, (0, 1, 0), .03, .036, .006, "trim", "UpperTorso", "Reactor", n=6, p=2.0)


def back(c):
    h = c.h
    O = V((0, -h(.17), h(.8)))
    parts.ring(c, "Aperture", O, (0, 1, 0), .2, .215, .01, "trim", "UpperTorso", n=48)
    parts.ring(c, "Aperture_Glow", O, (0, 1, 0), .216, .224, .006, "energy", "UpperTorso", n=48)
    for i in range(10):
        a = i / 10 * math.tau + .3
        d = V((math.cos(a), 0, math.sin(a)))
        p = O + d * h(.25)
        c.put(geo.octa(f"Aperture_Shard{i}", p, h(.01), h(.008), h(.04 if i % 2 else .028), c.m("crystal"),
                       axes=(V((-d.z, 0, d.x)), V((0, 1, 0)), d)), "UpperTorso", "Accessories")
    c.att("Aperture", O, "UpperTorso", "imagination aperture (rotates; INFINITE IMAGINATION portal)")


def extras(c):
    c.att("Ultimate_Field", V((0, 0, 0.05)), "HumanoidRootPart", "INFINITE IMAGINATION reality-rewrite field", radius=32)


STYLE = dict(p=P, skip=("legs", "arms"), chest=chest, pauldron=pauldron, helmet=helmet, reactor=reactor, back=back, extras=extras,
             tasset_len=0.0, abs_role="armor2", tasset_role="armor2", hand_scale=1.6)


def build(stage=1):
    c = Char("DREAMFORGE", H, PALETTE, "floating_intelligence", prop=dict(sh_w=0.17, arm_angle=40), style=STYLE)
    body(c, STYLE)
    return c

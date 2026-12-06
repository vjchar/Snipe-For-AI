"""ABYSS-SEEK - Rogue Network - Legendary Precision Hunter.

Aquatic-inspired mechanical hunter (deep-sea predator language, not any specific animal or logo): a dorsal fin crest,
a multi-lens sensor cluster instead of a visor, gill-slat vents on the ribs, swept forearm fins, and a curved sensor
lure that arcs over the head from the back. Deep blue / cyan.
"""
import math
from mathutils import Vector as V

from . import geo, parts
from .humanoid import Char, body, FWD, UP

PALETTE = {
    "armor": ("ceramic", "#163A6B"), "armor2": ("graphite", "#0B1C33"), "metal": ("brushed", "#5BA6C9"),
    "body": ("graphite", "#081322"), "joint": ("joint", "#152740"), "accent": ("energy", "#29E6FF"),
    "energy": ("energy", "#29E6FF"), "visor": ("visor", "#5CF2FF"), "holo": ("holo", "#7FE9FF"),
    "crystal": ("crystal", "#9FF6FF"), "dark": ("graphite", "#04080F"), "trim": ("polished", "#8FD0E6"),
}
H = 7.1
P = 2.2
META = dict(id="ABYSS_SEEK", faction="rogue_network", rarity="legendary", tier="hero")


def chest(c):
    h = c.h
    rings = [(.645, .082, .064, P, 0, .004), (.69, .104, .076, P, 0, .007), (.74, .122, .08, P, 0, .007), (.79, .112, .074, P, 0, .002)]
    parts.torso_plate(c, "Breast", rings, (0, 1, 0), 120, "armor")
    parts.torso_plate(c, "Back_Plate", rings, (0, -1, 0), 100, "armor")
    for s in (-1, 1):
        sd = "L" if s < 0 else "R"
        for i in range(4):          # gill slats
            z = .655 + i * .028
            parts.torso_plate(c, f"Gill_{sd}{i}", [(z, .108 + i * .004, .078, P), (z + .016, .112 + i * .004, .08, P)], (s, 0.1, 0), 46,
                              "metal" if i % 2 else "armor2", thick=.006, bevel=.001)
        parts.torso_plate(c, f"Gill_Glow_{sd}", [(.652, .1, .072, P), (.76, .114, .077, P)], (s, 0.1, 0), 40, "energy", thick=.004, bevel=0)


def pauldron(c, s):
    prof = [(0, .006, .006), (.2, .046, .044), (.6, .056, .052), (1, .042, .04)]
    parts.pauldron_dome(c, s, prof, 220, 2.0, "armor", "A", start=-.02, length=.12)
    parts.pauldron_dome(c, s, [(0, .057, .053), (1, .05, .047)], 160, 2.0, "metal", "B", start=.06, length=.04, thick=.007)


def helmet(c):
    h = c.h
    prof = [(.872, .04, .05, .012), (.90, .052, .066, .014), (.935, .055, .07, .01), (.965, .05, .064, 0), (.99, .036, .05, -.012),
            (1.0, .016, .026, -.022)]
    parts.helmet_shell(c, prof, 2.2)
    parts.head_core(c)
    # sensor cluster: 3 lenses per side + one central hunter lens
    for s in (-1, 1):
        for i, (x, z, r) in enumerate(((.022, .938, .009), (.038, .928, .007), (.044, .948, .0055))):
            parts.lens(c, f"Sensor_{'L' if s < 0 else 'R'}{i}", V((s * h(x), h(.08 - x * .35), h(z))), (s * 0.5, 1, 0), r, "visor", "metal")
    parts.lens(c, "Sensor_C", V((0, h(.085), h(.915))), (0, 1, -0.2), .01, "energy", "trim")
    # dorsal fin crest
    c.put(geo.blade("Dorsal", [V((0, h(.04), h(.99))), V((0, -h(.02), h(1.05))), V((0, -h(.12), h(1.03))), V((0, -h(.1), h(.95)))],
                    h(.008), c.m("metal"), bevel=h(.0015)), "Head", "Helmet")
    for s in (-1, 1):
        c.put(geo.blade(f"Gill_Fin_{'L' if s < 0 else 'R'}", [V((s * h(.05), h(.02), h(.9))), V((s * h(.08), -h(.06), h(.95))),
                                                             V((s * h(.075), -h(.07), h(.9))), V((s * h(.05), -h(.02), h(.88)))],
                        h(.005), c.m("armor2")), "Head", "Helmet")


def reactor(c):
    h = c.h
    F = V((0, h(.094), h(.728)))
    c.put(geo.obox("Reactor_Frame", F, (1, 0, 0), (0, 1, 0), (h(.03), h(.012), h(.07)), c.m("trim"), bevel=h(.006)), "UpperTorso", "Reactor")
    c.put(geo.obox("Reactor_Slit", F + FWD * h(.004), (1, 0, 0), (0, 1, 0), (h(.012), h(.012), h(.056)), c.m("energy"), bevel=h(.004)),
          "UpperTorso", "Reactor")


def back(c):
    h = c.h
    pts = [V((0, -h(.1), h(.74))), V((0, -h(.2), h(.9))), V((0, -h(.14), h(1.08))), V((0, h(.02), h(1.12))), V((0, h(.12), h(1.06)))]
    c.put(geo.tube("Lure_Stalk", pts, h(.007), 8, c.m("metal")), "UpperTorso", "Accessories")
    c.put(geo.ball("Lure_Light", pts[-1] + V((0, h(.01), -h(.02))), h(.018), c.m("energy"), 14, 10), "UpperTorso", "Accessories")
    parts.ring(c, "Lure_Ring", pts[-1] + V((0, h(.01), -h(.02))), (0, 1, 0), .022, .027, .005, "trim", "UpperTorso")
    c.att("Lure", pts[-1], "UpperTorso", "sensor lure (DEEP NEURAL ANALYSIS scan origin)")
    c.put(geo.obox("Back_Tank", V((0, -h(.1), h(.71))), (1, 0, 0), (0, 1, 0), (h(.07), h(.03), h(.11)), c.m("armor2"), bevel=h(.01)),
          "UpperTorso", "Armor")


def extras(c):
    J, h = c.J, c.h
    for s in (-1, 1):
        sd = "L" if s < 0 else "R"
        el, wr = J[sd + "_elbow"], J[sd + "_wrist"]
        d = (wr - el).normalized()
        o = el.lerp(wr, 0.15) + V((s * h(.03), -h(.02), 0))
        c.put(geo.blade(f"Arm_Fin_{sd}", [o, o + d * h(.15) + V((s * h(.01), -h(.01), 0)), o + V((s * h(.03), -h(.07), h(.02)))], h(.006),
                        c.m("metal")), c.bone_side(s, "LowerArm"), "Accessories")
    c.att("Ultimate_Field", V((0, 0, 0.05)), "HumanoidRootPart", "DEEP NEURAL ANALYSIS scan sphere", radius=30)


STYLE = dict(p=P, chest=chest, pauldron=pauldron, helmet=helmet, reactor=reactor, back=back, extras=extras,
             thigh_outer_role="armor2", calf_role="metal", abs_role="armor2", tasset_role="armor2")


def build(stage=1):
    c = Char("ABYSS_SEEK", H, PALETTE, "standard_humanoid", prop=dict(sh_w=0.168), style=STYLE)
    body(c, STYLE)
    return c

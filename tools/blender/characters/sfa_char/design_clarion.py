"""CLARION - The Neural Order - Legendary Tactical Guardian.

Silhouette keys (deliberately unlike NEXUS): very wide flat-topped three-tier pauldrons, a tall smooth helm with a
narrow horizontal slit and brow ridge, a single continuous breastplate with a concentric amber lens, a bronze
rear tabard, and two hovering kite shields that orbit the forearms. Ivory / bronze / amber.
"""
import math
from mathutils import Vector as V

from . import geo, parts
from .humanoid import Char, body, FWD, UP

PALETTE = {
    "armor": ("ceramic", "#F2EBDD"), "armor2": ("brushed", "#8C6A3F"), "metal": ("brushed", "#A89A86"),
    "body": ("graphite", "#1E1B18"), "joint": ("joint", "#2E2A26"), "accent": ("energy", "#FFB347"),
    "energy": ("energy", "#FFB347"), "visor": ("visor", "#FF9E2C"), "holo": ("holo", "#FFD9A0"),
    "crystal": ("crystal", "#FFE2B0"), "dark": ("graphite", "#120F0C"), "trim": ("polished", "#C9A15A"),
}
H = 7.4
P = 3.0
META = dict(id="CLARION", faction="neural_order", rarity="legendary", tier="hero")


def chest(c):
    h = c.h
    rings = [(.64, .088, .068, P, 0, .004), (.69, .112, .080, P, 0, .008), (.745, .136, .086, P, 0, .008), (.795, .126, .080, P, 0, .003)]
    parts.torso_plate(c, "Breastplate", rings, (0, 1, 0), 170, "armor")
    parts.torso_plate(c, "Breast_Band", [(.70, .122, .086, P, 0, .012), (.718, .126, .088, P, 0, .012)], (0, 1, 0), 176, "trim", thick=.006,
                      bevel=.0015)
    for s in (-1, 1):
        parts.torso_plate(c, f"Flank_{'L' if s < 0 else 'R'}", [(r[0] - .01,) + r[1:] for r in rings], (s, -0.2, 0), 70, "armor2", thick=.009)
    parts.torso_plate(c, "Back_Plate", rings, (0, -1, 0), 120, "armor")
    parts.torso_plate(c, "Gorget", [(.79, .12, .08, P), (.84, .07, .058, P)], (0, 1, 0), 320, "trim", thick=.01, n=20)


def pauldron(c, s):
    # three stacked, almost flat-topped plates -> broad horizontal shoulder line
    prof = [(0, .02, .02), (.15, .07, .068), (.55, .085, .078), (1, .075, .07)]
    parts.pauldron_dome(c, s, prof, 220, 4.0, "armor", "A", d=(0.9, 0, -0.44), start=-.06, length=.16)
    parts.pauldron_dome(c, s, [(0, .086, .08), (1, .08, .074)], 200, 4.0, "armor2", "B", d=(0.9, 0, -0.44), start=.065, length=.05,
                        off=(0, 0, -.012), thick=.009)
    parts.pauldron_dome(c, s, [(0, .082, .076), (1, .07, .066)], 190, 4.0, "armor", "C", d=(0.9, 0, -0.44), start=.105, length=.045,
                        off=(0, 0, -.024), thick=.009)
    parts.pauldron_dome(c, s, [(0, .0875, .0815), (1, .0875, .0815)], 8, 4.0, "energy", "Glow", d=(0.9, 0, -0.44), start=.02, length=.09,
                        thick=.004, n=1, bevel=0)


def helmet(c):
    h = c.h
    prof = [(.872, .042, .05, .006), (.90, .056, .066, .008), (.94, .058, .07, .006), (.975, .055, .066, 0), (1.0, .046, .058, -.006),
            (1.018, .024, .036, -.01)]
    sh = parts.helmet_shell(c, prof, 3.0)
    parts.visor(c, sh, .922, .941, .059, .071, width=124, p=3.0)
    parts.head_core(c)
    # brow ridge + cheek guards
    c.put(geo.shell_dir("Brow", [(V((0, h(.008), h(.945))), h(.062), h(.074), 3.0), (V((0, h(.008), h(.953))), h(.061), h(.073), 3.0)], FWD, 150,
                        h(.008), 16, c.m("trim"), ref=parts.X), "Head", "Helmet", bevel=h(.0015))
    for s in (-1, 1):
        c.put(geo.shell_dir(f"Cheek_{'L' if s < 0 else 'R'}", [(V((0, h(.01), h(.874))), h(.048), h(.058), 3.0),
                                                              (V((0, h(.012), h(.915))), h(.062), h(.075), 3.0)],
                            V((s * 0.6, 1, 0)), 60, h(.008), 10, c.m("armor2"), ref=parts.X), "Head", "Helmet", bevel=h(.0015))
    # low wide crest ridge (bronze)
    c.put(geo.blade("Crest", [V((0, h(.05), h(.975))), V((0, h(.02), h(1.03))), V((0, -h(.06), h(1.03))), V((0, -h(.075), h(.96)))],
                    h(.012), c.m("armor2"), bevel=h(.002)), "Head", "Helmet")


def reactor(c):
    h = c.h
    F = V((0, h(.098), h(.735)))
    parts.ring(c, "Reactor_Bezel", F, FWD, .022, .04, .012, "trim", "UpperTorso", "Reactor", n=32)
    parts.ring(c, "Reactor_Ring2", F + FWD * h(.005), FWD, .044, .049, .004, "energy", "UpperTorso", "Reactor", n=32)
    c.put(geo.cyl_ax("Reactor_Core", F - FWD * h(.006), F + FWD * h(.004), h(.021), 24, c.m("energy")), "UpperTorso", "Reactor")
    c.put(geo.cyl_ax("Reactor_Lens", F + FWD * h(.004), F + FWD * h(.008), h(.012), 24, c.m("crystal")), "UpperTorso", "Reactor")


def back(c):
    h = c.h
    # bronze rear tabard (LowerTorso) + three lantern nodes on a spine ridge
    c.put(geo.shell_dir("Tabard", [(V((0, -h(.01), h(.5))), h(.1), h(.075), P), (V((0, -h(.02), h(.42))), h(.11), h(.085), P),
                                   (V((0, -h(.03), h(.33))), h(.1), h(.085), P)], -FWD, 80, h(.008), 10, c.m("armor2"), ref=parts.X),
          "LowerTorso", "Armor", bevel=h(.002))
    for i in range(3):
        z = .70 + i * .04
        p = V((0, -h(.1), h(z)))
        c.put(geo.ball(f"Lantern{i}", p, h(.014), c.m("energy"), 12, 8), "UpperTorso", "Reactor")
        parts.ring(c, f"Lantern_Ring{i}", p, (0, 1, 0), .015, .021, .008, "trim", "UpperTorso", "Reactor", n=16)


def extras(c):
    J, h = c.J, c.h
    for s in (-1, 1):
        sd = "L" if s < 0 else "R"
        el, wr = J[sd + "_elbow"], J[sd + "_wrist"]
        m = el.lerp(wr, 0.5) + V((s * h(.1), h(.02), h(.01)))
        k = [m + V((0, 0, h(.13))), m + V((0, h(.055), h(.05))), m + V((0, h(.04), -h(.08))), m + V((0, 0, -h(.14))),
             m + V((0, -h(.04), -h(.08))), m + V((0, -h(.055), h(.05)))]
        c.put(geo.blade(f"Shield_{sd}", k, h(.014), c.m("armor"), bevel=h(.003)), c.bone_side(s, "LowerArm"), "Accessories")
        c.put(geo.blade(f"Shield_Rim_{sd}", [p + V((s * h(.009), 0, 0)) + (m - p) * 0.12 for p in k], h(.004), c.m("trim")),
              c.bone_side(s, "LowerArm"), "Accessories")
        c.put(geo.blade(f"Shield_Core_{sd}", [p + V((s * h(.012), 0, 0)) + (m - p) * 0.62 for p in k], h(.004), c.m("energy")),
              c.bone_side(s, "LowerArm"), "Accessories")
        c.att(f"Shield_{sd}", m, c.bone_side(s, "LowerArm"), "floating shield socket (orbits forearm, detaches for COGNITIVE SANCTUARY)")
    c.att("Ultimate_Field", V((0, 0, 0.05)), "HumanoidRootPart", "COGNITIVE SANCTUARY dome origin", radius=20)


STYLE = dict(p=P, chest=chest, pauldron=pauldron, helmet=helmet, reactor=reactor, back=back, extras=extras, tasset_len=0.11,
             chest_w=1.1, thigh_outer_role="armor2", calf_role="armor2", abs_role="armor2", gauntlet_w=260, knee_guard=1.2)


def build(stage=1):
    c = Char("CLARION", H, PALETTE, "heavy_humanoid", prop=dict(sh_w=0.19, hip_w=0.088, arm_angle=60), style=STYLE)
    body(c, STYLE)
    return c

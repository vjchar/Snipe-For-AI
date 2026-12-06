"""GEMINIX - The Architects - Legendary Dual Intelligence.

Silhouette keys: a mirrored-but-different body (left half cobalt, right half violet), a split helm with a vertical
seam and one lens per half, twin chest reactors, two counter-rotating half-ring 'orbit' modules above the shoulders
and transformable forearm modules (blade on one arm, emitter on the other). No star or gem logo motifs.
"""
import math
from mathutils import Vector as V

from . import geo, parts
from .humanoid import Char, body, FWD, UP

PALETTE = {
    "armor": ("ceramic", "#2F8CFF"), "armor2": ("ceramic", "#8A3CF0"), "metal": ("brushed", "#B4BCD8"),
    "body": ("graphite", "#141626"), "joint": ("joint", "#262A40"), "accent": ("energy", "#C06BFF"),
    "energy": ("energy", "#53B8FF"), "visor": ("visor", "#8FD2FF"), "holo": ("holo", "#A9B8FF"),
    "crystal": ("crystal", "#C9C2FF"), "dark": ("graphite", "#0B0C16"), "trim": ("polished", "#E3E6F2"),
}
H = 7.1
P = 2.5
SIDE = {-1: "armor", 1: "armor2"}
GLOW = {-1: "energy", 1: "accent"}
META = dict(id="GEMINIX", faction="architects", rarity="legendary", tier="hero")


def chest(c):
    rings = [(.645, .086, .066, P, 0, .004), (.69, .108, .078, P, 0, .007), (.74, .128, .084, P, 0, .007), (.79, .12, .078, P, 0, .002)]
    for s in (-1, 1):
        sd = "L" if s < 0 else "R"
        parts.torso_plate(c, f"Pec_{sd}", rings, (s * 0.6, 1, 0), 64, SIDE[s])
        parts.torso_plate(c, f"Lat_{sd}", rings, (s, -0.6, 0), 60, SIDE[-s], thick=.009)
    parts.torso_plate(c, "Seam", [(r[0],) + r[1:5] + (r[5] + .004,) for r in rings], (0, 1, 0), 10, "trim", thick=.014)
    parts.torso_plate(c, "Back_Plate", rings, (0, -1, 0), 80, "trim", thick=.01)
    parts.torso_plate(c, "Collar", [(.79, .116, .078, P), (.835, .072, .058, P)], (0, 1, 0), 300, "metal", thick=.009, n=20)


def pauldron(c, s):
    prof = [(0, .006, .006), (.15, .05, .048), (.45, .068, .064), (1, .056, .052)]
    parts.pauldron_dome(c, s, prof, 230, 2.2, SIDE[s], "A")
    parts.pauldron_dome(c, s, [(0, .07, .066), (1, .062, .058)], 200, 2.2, "metal", "B", start=.09, length=.05, thick=.008)
    parts.pauldron_dome(c, s, [(0, .0705, .0665), (1, .066, .062)], 8, 2.2, GLOW[s], "Glow", start=.03, length=.07, thick=.004, n=1, bevel=0)


def helmet(c):
    h = c.h
    prof = [(.872, .04, .048, .006), (.90, .054, .064, .006), (.935, .059, .069, .004), (.965, .056, .066, -.002), (.99, .044, .056, -.008),
            (1.004, .02, .03, -.012)]
    sh = parts.helmet_shell(c, prof, 2.3, role="trim")
    parts.head_core(c)
    for s in (-1, 1):
        sd = "L" if s < 0 else "R"
        path = [(V((0, h(oy), h(z))), h(rx + .004), h(ry + .004), 2.3) for z, rx, ry, oy in prof[:-1]]
        c.put(geo.shell_dir(f"Helm_Half_{sd}", path, V((s, -0.05, 0.25)), 118, h(.006), 14, c.m(SIDE[s]), ref=parts.X), "Head", "Helmet",
              bevel=h(.0015))
        parts.lens(c, f"Eye_{sd}", V((s * h(.026), h(.071), h(.935))), (s * 0.3, 1, 0), .015, GLOW[s], "metal")
    c.put(geo.blade("Helm_Seam", [V((0, h(.072), h(.88))), V((0, h(.07), h(.96))), V((0, h(.02), h(1.012))), V((0, -h(.06), h(.995))),
                                  V((0, -h(.07), h(.92)))], h(.008), c.m("dark")), "Head", "Helmet")


def reactor(c):
    h = c.h
    for s in (-1, 1):
        F = V((s * h(.045), h(.094), h(.73)))
        parts.ring(c, f"Reactor_Bezel_{'L' if s < 0 else 'R'}", F, (s * 0.35, 1, 0), .014, .024, .01, "trim", "UpperTorso", "Reactor", n=24)
        c.put(geo.ball(f"Reactor_Core_{'L' if s < 0 else 'R'}", F, h(.014), c.m(GLOW[s]), 16, 10), "UpperTorso", "Reactor")
    c.put(geo.tube("Reactor_Bridge", [V((-h(.03), h(.1), h(.73))), V((0, h(.106), h(.722))), V((h(.03), h(.1), h(.73)))], h(.004), 6,
                   c.m("crystal")), "UpperTorso", "Reactor")


def back(c):
    J, h = c.J, c.h
    # two counter-rotating half rings hovering above/behind the shoulders (transformable orbit modules)
    for s in (-1, 1):
        sd = "L" if s < 0 else "R"
        o = V((s * h(.13), -h(.07), h(.97)))
        parts.ring(c, f"Orbit_{sd}", o, (s * 0.35, -0.2, 1), .075, .088, .012, SIDE[s], "UpperTorso", a0=0 if s < 0 else math.pi,
                   a1=math.pi if s < 0 else math.tau, n=24)
        parts.ring(c, f"Orbit_Glow_{sd}", o, (s * 0.35, -0.2, 1), .089, .095, .007, GLOW[s], "UpperTorso", a0=0 if s < 0 else math.pi,
                   a1=math.pi if s < 0 else math.tau, n=24)
        c.att(f"Orbit_{sd}", o, "UpperTorso", "twin orbit module (counter-rotates; merges for TWIN REALITY)")
    c.put(geo.obox("Back_Spine_Plate", V((0, -h(.098), h(.73))), (1, 0, 0), (0, 1, 0), (h(.06), h(.02), h(.12)), c.m("metal"), bevel=h(.006)),
          "UpperTorso", "Armor")


def extras(c):
    J, h = c.J, c.h
    # transformable forearm modules: blade (left / cobalt) and emitter (right / violet)
    el, wr = J["L_elbow"], J["L_wrist"]
    d = (wr - el).normalized()
    b0 = el.lerp(wr, 0.3) + V((-h(.035), -h(.01), 0))
    c.put(geo.blade("Module_Blade_L", [b0, b0 + d * h(.2) + V((-h(.025), 0, 0)), b0 + d * h(.16) + V((-h(.045), 0, -h(.0))),
                                       b0 + V((-h(.03), 0, h(.01)))], h(.008), c.m("energy")), "LeftLowerArm", "Accessories")
    el, wr = J["R_elbow"], J["R_wrist"]
    d = (wr - el).normalized()
    m = el.lerp(wr, 0.55)
    c.put(geo.cyl_ax("Module_Emitter_R", m + V((h(.04), 0, 0)), m + V((h(.04), 0, 0)) + d * h(.08), h(.022), 16, c.m("armor2"), r2=h(.016)),
          "RightLowerArm", "Accessories", bevel=h(.002))
    parts.ring(c, "Module_Emitter_Ring", m + V((h(.04), 0, 0)) + d * h(.082), d, .008, .015, .004, "accent", "RightLowerArm")
    c.att("Module_L", b0, "LeftLowerArm", "transformable module (blade form)")
    c.att("Module_R", m, "RightLowerArm", "transformable module (emitter form)")
    c.att("Ultimate_Field", V((0, 0, 0.05)), "HumanoidRootPart", "TWIN REALITY split-field origin", radius=22)


STYLE = dict(p=P, chest=chest, pauldron=pauldron, helmet=helmet, reactor=reactor, back=back, extras=extras,
             side_role=SIDE, thigh_outer_role="metal", calf_role="metal", abs_role="metal", tasset_role="armor2", pelvis_role="trim")


def build(stage=1):
    c = Char("GEMINIX", H, PALETTE, "standard_humanoid", prop=dict(sh_w=0.172), style=STYLE)
    body(c, STYLE)
    return c

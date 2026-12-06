"""ECHO - Code Collective - Common Support (compact rig). Original character.

Friendly and readable at small size: big rounded head with a wide screen visor showing two eye lights, a ring-tipped
antenna, speaker-disc ears with concentric echo rings, a rounded chest with a sound-wave emblem of nested arcs,
and a compact backpack amplifier. White / soft teal.
"""
import math
from mathutils import Vector as V

from . import geo, parts
from .humanoid import Char, body, FWD, UP

PALETTE = {
    "armor": ("ceramic", "#F4F7FA"), "armor2": ("ceramic", "#5FD3C6"), "metal": ("brushed", "#AEB8C2"),
    "body": ("graphite", "#24303A"), "joint": ("joint", "#33414D"), "accent": ("energy", "#7CFFEA"),
    "energy": ("energy", "#7CFFEA"), "visor": ("visor", "#7CFFEA"), "holo": ("holo", "#A8FFF2"),
    "crystal": ("crystal", "#C8FFF6"), "dark": ("graphite", "#10161C"), "trim": ("polished", "#DDE5EC"),
}
H = 4.6
P = 2.2
META = dict(id="ECHO", faction="code_collective", rarity="common", tier="starter")
PROP = dict(ankle=0.06, knee=0.22, hip=0.40, waist=0.47, chest=0.56, shoulder=0.63, neck=0.67, head=0.80, top=1.0,
            hip_w=0.08, sh_w=0.15, upper_arm=0.12, fore_arm=0.11, hand=0.07, foot_len=0.16, arm_angle=62)


def chest(c):
    h = c.h
    rings = [(.5, .085, .07, P, 0, .004), (.55, .1, .08, P, 0, .008), (.6, .1, .078, P, 0, .006), (.64, .08, .065, P, 0, .002)]
    parts.torso_plate(c, "Chest", rings, (0, 1, 0), 170, "armor")
    parts.torso_plate(c, "Chest_Back", rings, (0, -1, 0), 150, "armor2")


def pauldron(c, s):
    parts.pauldron_dome(c, s, [(0, .006, .006), (.2, .05, .05), (.6, .06, .06), (1, .05, .05)], 230, 2.0, "armor2", "A", start=-.03,
                        length=.1)


def helmet(c):
    h = c.h
    prof = [(.70, .07, .07, .004), (.75, .125, .118, .006), (.83, .145, .135, .008), (.92, .13, .122, .004), (.98, .08, .078, 0),
            (1.0, .02, .02, 0)]
    sh = parts.helmet_shell(c, prof, 2.3, n=32)
    parts.visor(c, sh, .76, .87, .14, .13, width=110, oy=.008, p=2.3, role="dark")
    for s in (-1, 1):
        sd = "L" if s < 0 else "R"
        c.put(geo.loft(f"Eye_{sd}", [(V((s * h(.04), h(.125), h(.81))), h(.016), h(.022), 2.0),
                                     (V((s * h(.04), h(.131), h(.81))), h(.016), h(.022), 2.0)], 16, c.m("visor"), ref=(1, 0, 0)), "Head", "Helmet")
        e = V((s * h(.146), 0, h(.83)))
        ax = V((s, 0, 0))
        c.put(geo.cyl_ax(f"Ear_{sd}", e - ax * h(.01), e + ax * h(.012), h(.05), 24, c.m("armor2")), "Head", "Helmet", bevel=h(.003))
        for k in range(2):
            parts.ring(c, f"Ear_Ring_{sd}{k}", e + ax * h(.013), ax, .016 + k * .016, .022 + k * .016, .004, "energy", "Head", "Helmet", n=24)
    top = V((0, -h(.01), h(.995)))
    c.put(geo.cyl_ax("Antenna", top, top + V((h(.02), -h(.02), h(.1))), h(.007), 8, c.m("metal")), "Head", "Helmet")
    c.put(geo.ball("Antenna_Tip", top + V((h(.022), -h(.022), h(.11))), h(.016), c.m("energy"), 12, 8), "Head", "Helmet")


def reactor(c):
    h = c.h
    F = V((0, h(.098), h(.575)))
    c.put(geo.ball("Reactor_Core", F, h(.014), c.m("energy"), 12, 8), "UpperTorso", "Reactor")
    for k in range(3):         # nested sound-wave arcs, opening upward-right (not a logo)
        parts.ring(c, f"Wave{k}", F + FWD * h(.002), (0, 1, 0), .022 + k * .013, .028 + k * .013, .004, "energy" if k % 2 == 0 else "armor2",
                   "UpperTorso", "Reactor", a0=math.radians(-40), a1=math.radians(40), n=8)


def back(c):
    h = c.h
    B = V((0, -h(.115), h(.56)))
    c.put(geo.loft("Backpack", [(B + V((0, 0, -h(.07))), h(.08), h(.04), 3.0), (B, h(.09), h(.05), 3.0), (B + V((0, 0, h(.07))), h(.08), h(.04), 3.0)],
                   20, c.m("armor2"), ref=parts.X), "UpperTorso", "Accessories", bevel=h(.003))
    for k in range(2):
        parts.ring(c, f"Speaker{k}", B - FWD * h(.05), (0, -1, 0), .014 + k * .022, .022 + k * .022, .006, "energy" if k else "metal",
                   "UpperTorso", n=24)
    c.att("Support_Pulse", B - FWD * h(.06), "UpperTorso", "support pulse / heal ring origin")


def extras(c):
    c.att("Ultimate_Field", V((0, 0, 0.05)), "HumanoidRootPart", "support echo field", radius=12)


STYLE = dict(p=P, chest=chest, pauldron=pauldron, helmet=helmet, reactor=reactor, back=back, extras=extras, abs_segments=2,
             tasset_len=0.06, leg_scale=1.25, arm_scale=1.2, hand_scale=1.3, foot_w=1.3, chest_w=0.9,
             thigh_outer_role="armor2", calf_role="armor2", abs_role="body")


def build(stage=1):
    c = Char("ECHO", H, PALETTE, "compact", prop=PROP, style=STYLE)
    body(c, STYLE)
    return c

"""GRAVOX - Rogue Network - Legendary Chaos Assault.

Silhouette keys: lean, long-limbed, faceted (p<2) black armour; asymmetric jagged shoulder spikes (bigger on the
right), a single diagonal slash visor, an unstable reactor (tilted shard in a broken ring), floating fracture
shards behind the back and white-hot crack lines. Black / silver / white.
"""
import math
from mathutils import Vector as V

from . import geo, parts
from .humanoid import Char, body, FWD, UP

PALETTE = {
    "armor": ("graphite", "#1A1B1F"), "armor2": ("brushed", "#9AA0A8"), "metal": ("polished", "#C8CDD3"),
    "body": ("graphite", "#0E0F12"), "joint": ("joint", "#26282D"), "accent": ("energy", "#FFFFFF"),
    "energy": ("energy", "#E9EEFF"), "visor": ("visor", "#F4F7FF"), "holo": ("holo", "#D0D8FF"),
    "crystal": ("crystal", "#E8ECFF"), "dark": ("graphite", "#060608"), "trim": ("polished", "#F2F2F2"),
}
H = 7.3
P = 1.6
META = dict(id="GRAVOX", faction="rogue_network", rarity="legendary", tier="hero")


def chest(c):
    h = c.h
    rings = [(.64, .08, .062, P, 0, .004), (.70, .112, .074, P, 0, .008), (.75, .124, .078, P, 0, .006), (.795, .108, .07, P, 0, .002)]
    for s in (-1, 1):
        sd = "L" if s < 0 else "R"
        parts.torso_plate(c, f"Pec_{sd}", rings, (s * 0.7, 1, 0.1), 58, "armor")
        parts.torso_plate(c, f"Rib_{sd}", [(r[0] - .04,) + r[1:] for r in rings[:3]], (s, 0.2, 0), 40, "armor2", thick=.008)
    parts.torso_plate(c, "Back_Plate", rings, (0, -1, 0), 90, "armor")
    # white-hot fracture lines across the chest (zig-zag conduits, deliberately asymmetric)
    pts = [V((-h(.07), h(.092), h(.78))), V((-h(.03), h(.1), h(.75))), V((-h(.05), h(.101), h(.72))), V((h(.0), h(.104), h(.7))),
           V((h(.04), h(.1), h(.69))), V((h(.08), h(.09), h(.66)))]
    c.put(geo.tube("Fracture_A", pts, h(.0035), 5, c.m("energy")), "UpperTorso", "Reactor")


def pauldron(c, s):
    J, h = c.J, c.h
    sd = "L" if s < 0 else "R"
    big = 1.35 if s > 0 else 0.85
    parts.pauldron_dome(c, s, [(0, .006, .006), (.2, .05, .046), (.6, .06, .056), (1, .046, .042)], 210, 1.4, "armor", "A", start=-.02,
                        length=.13)
    sh = J[sd + "_shoulder"]
    bone = c.bone_side(s, "UpperArm")
    for k, (dx, dz, ln) in enumerate(((.02, .07, .16), (.06, .04, .12), (.09, .0, .09))):
        o = sh + V((s * h(dx), -h(.01), h(dz)))
        tip = o + V((s * h(ln * .55 * big), -h(.03), h(ln * big)))
        c.put(geo.blade(f"Spike_{sd}{k}", [o + V((-s * h(.02), 0, 0)), tip, o + V((s * h(.03), 0, -h(.01)))], h(.012), c.m("armor2" if k else "metal"),
                        bevel=h(.001)), bone, "Armor")


def helmet(c):
    h = c.h
    prof = [(.872, .036, .044, .008), (.90, .05, .062, .01), (.935, .054, .066, .006), (.97, .05, .06, -.004), (.995, .036, .046, -.01),
            (1.008, .012, .02, -.02)]
    sh = parts.helmet_shell(c, prof, 1.6)
    parts.head_core(c, r=.045)
    # diagonal slash visor: a thin tilted blade on the faceplate (no boolean, keeps it angular)
    c.put(geo.blade("Visor_Slash", [V((-h(.045), h(.073), h(.948))), V((h(.05), h(.077), h(.928))), V((h(.05), h(.078), h(.918))),
                                    V((-h(.045), h(.074), h(.938)))], h(.008), c.m("visor")), "Head", "Helmet")
    c.put(geo.blade("Horn", [V((h(.03), -h(.01), h(.99))), V((h(.07), -h(.07), h(1.06))), V((h(.05), -h(.04), h(.98)))], h(.01), c.m("metal")),
          "Head", "Helmet")
    c.put(geo.blade("Jaw", [V((-h(.035), h(.058), h(.878))), V((h(.035), h(.058), h(.878))), V((h(.02), h(.07), h(.9))), V((-h(.02), h(.07), h(.9)))],
                    h(.008), c.m("armor2")), "Head", "Helmet")


def reactor(c):
    h = c.h
    F = V((0, h(.094), h(.73)))
    for i, (a0, a1) in enumerate(((10, 100), (130, 200), (235, 330))):
        parts.ring(c, f"Reactor_Broken{i}", F, FWD, .026, .036, .01, "metal", "UpperTorso", "Reactor", a0=math.radians(a0), a1=math.radians(a1),
                   n=8, p=1.5)
    t = math.radians(24)
    c.put(geo.octa("Reactor_Shard", F + FWD * h(.006), h(.012), h(.008), h(.026), c.m("energy"),
                   axes=(V((math.cos(t), 0, -math.sin(t))), V((0, 1, 0)), V((math.sin(t), 0, math.cos(t))))), "UpperTorso", "Reactor")


def back(c):
    h = c.h
    # floating fracture shards (unstable halo fragments) - irregular, never symmetric
    pts = [(-.12, -.13, .9, 18), (-.05, -.15, .96, -10), (.06, -.14, .99, 32), (.14, -.12, .92, -25), (.17, -.1, .84, 8)]
    for i, (x, y, z, rot) in enumerate(pts):
        t = math.radians(rot)
        p = V((h(x), h(y), h(z)))
        c.put(geo.octa(f"Shard{i}", p, h(.01), h(.006), h(.03 + .006 * (i % 3)), c.m("crystal" if i % 2 else "metal"),
                       axes=(V((math.cos(t), 0, -math.sin(t))), V((0, 1, 0)), V((math.sin(t), 0, math.cos(t))))), "UpperTorso", "Accessories")
        c.att(f"Shard_{i}", p, "UpperTorso", "unstable shard socket (jitter / CHAOS PROTOCOL burst)")
    c.put(geo.obox("Back_Vent", V((0, -h(.09), h(.72))), (1, 0, 0), (0, 1, 0), (h(.05), h(.02), h(.1)), c.m("armor2"), bevel=h(.004)),
          "UpperTorso", "Armor")


def extras(c):
    J, h = c.J, c.h
    # forearm blade on the right arm only (asymmetry)
    el, wr = J["R_elbow"], J["R_wrist"]
    d = (wr - el).normalized()
    b = el.lerp(wr, 0.2) + V((h(.03), -h(.02), 0))
    c.put(geo.blade("Arm_Blade_R", [b, b + d * h(.24) + V((h(.02), -h(.01), 0)), b + d * h(.1) + V((h(.045), -h(.02), 0))], h(.008), c.m("trim")),
          "RightLowerArm", "Accessories")
    c.att("Ultimate_Field", V((0, 0, 0.05)), "HumanoidRootPart", "CHAOS PROTOCOL distortion field", radius=26)


STYLE = dict(p=P, p_core=1.8, chest=chest, pauldron=pauldron, helmet=helmet, reactor=reactor, back=back, extras=extras,
             thigh_outer_role="armor2", calf_role="armor2", abs_role="armor2", pelvis_role="armor", tasset_role="armor",
             p_foot=1.6, leg_scale=0.92, arm_scale=0.92)


def build(stage=1):
    c = Char("GRAVOX", H, PALETTE, "agile_humanoid",
             prop=dict(sh_w=0.165, hip_w=0.074, upper_arm=0.18, fore_arm=0.168, knee=0.29, arm_angle=60), style=STYLE)
    body(c, STYLE)
    return c

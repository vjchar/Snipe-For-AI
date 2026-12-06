"""NEXUS - The Neural Order - Legendary Adaptive Commander. Flagship production standard.

Silhouette keys: swept twin-fin crest, layered two-tier pauldrons, split pectoral framing a diamond reactor,
three floating neural modules arcing behind the head, rear conduits feeding the shoulders.
"""
import math
from mathutils import Vector as V

from . import geo
from .humanoid import Char, body, FWD, UP

PALETTE = {
    "armor": ("ceramic", "#EEF1F4"), "armor2": ("graphite", "#2A2F37"), "metal": ("brushed", "#B9C1CA"),
    "body": ("graphite", "#15181D"), "joint": ("joint", "#2B3038"), "accent": ("energy", "#19F0C8"),
    "energy": ("energy", "#19F0C8"), "visor": ("visor", "#3FF5E0"), "holo": ("holo", "#5AE8FF"),
    "crystal": ("crystal", "#9FFFEA"), "dark": ("graphite", "#0D0F12"), "trim": ("polished", "#D7DCE2"),
}
H = 7.0
P = 2.6
X = (1, 0, 0)


def chest(c):
    J, h = c.J, c.h
    z = lambda f: h(f)
    plate = [(V((0, 0, z(.645))), h(.084), h(.066), P, 0, h(.004)), (V((0, 0, z(.69))), h(.108), h(.078), P, 0, h(.007)),
             (V((0, 0, z(.74))), h(.130), h(.084), P, 0, h(.007)), (V((0, 0, z(.79))), h(.122), h(.078), P, 0, h(.002))]
    for s in (-1, 1):
        sd = "L" if s < 0 else "R"
        c.put(geo.shell_dir(f"Pec_{sd}", plate, V((s * 0.55, 1, 0)), 62, h(.011), 12, c.m("armor"), ref=X), "UpperTorso", "Armor",
              bevel=h(.003))
        c.put(geo.shell_dir(f"Ribs_{sd}", [(q[0] - V((0, 0, h(.035))),) + tuple(x * 0.98 for x in q[1:3]) + q[3:] for q in plate],
                            V((s, 0.05, 0)), 48, h(.009), 8, c.m("armor2"), ref=X), "UpperTorso", "Armor", bevel=h(.002))
        c.put(geo.shell_dir(f"Lat_{sd}", [(q[0] + V((0, -h(.004), 0)),) + tuple(x * 1.0 for x in q[1:3]) + q[3:] for q in plate],
                            V((s, -0.75, 0)), 52, h(.009), 8, c.m("armor"), ref=X), "UpperTorso", "Armor", bevel=h(.0025))
    # sternum frame the reactor sits in
    c.put(geo.shell_dir("Sternum", [(q[0] + V((0, h(.004), 0)),) + q[1:] for q in plate], FWD, 24, h(.016), 6, c.m("metal"), ref=X),
          "UpperTorso", "Armor", bevel=h(.002))
    # collar / gorget
    c.put(geo.shell_dir("Collar", [(V((0, 0, z(.79))), h(.118), h(.078), P), (V((0, -h(.004), z(.835))), h(.072), h(.058), P)],
                        FWD, 300, h(.009), 20, c.m("trim"), ref=X), "UpperTorso", "Armor", bevel=h(.002))
    # back plate with energy channel
    c.put(geo.shell_dir("Back_Plate", plate, -FWD, 96, h(.011), 12, c.m("armor"), ref=X), "UpperTorso", "Armor", bevel=h(.003))


def pauldron(c, s):
    J, h = c.J, c.h
    sd = "L" if s < 0 else "R"
    sh = J[sd + "_shoulder"]
    d = V((s * 0.72, 0, -0.69)).normalized()
    a = sh - d * h(.03) + UP * h(.012)
    b = a + d * h(.15)
    top = V((s * 0.55, 0, 1))
    c.put(geo.shell_dir(f"Pauldron_{sd}_A", geo.seg_path(a - d * h(.02), b, [(0, h(.006), h(.006)), (0.12, h(.045), h(.044)), (0.35, h(.066), h(.064)),
                                                                           (0.75, h(.07), h(.066)), (1, h(.06), h(.056))], P),
                        top, 235, h(.011), 16, c.m("armor")), c.bone_side(s, "UpperArm"), "Armor", bevel=h(.003))
    a2, b2 = a + d * h(.075) + top.normalized() * -h(.012), a + d * h(.2)
    c.put(geo.shell_dir(f"Pauldron_{sd}_B", geo.seg_path(a2, b2, [(0, h(.066), h(.064)), (0.6, h(.07), h(.066)), (1, h(.058), h(.054))], P),
                        top, 205, h(.009), 14, c.m("armor2")), c.bone_side(s, "UpperArm"), "Armor", bevel=h(.0025))
    c.put(geo.shell_dir(f"Pauldron_{sd}_Trim", geo.seg_path(b - d * h(.012), b + d * h(.004), [(0, h(.067), h(.063)), (1, h(.067), h(.063))], P),
                        top, 225, h(.012), 16, c.m("trim")), c.bone_side(s, "UpperArm"), "Armor")
    # emerald light strip along the outer edge of tier A
    c.put(geo.shell_dir(f"Pauldron_{sd}_Glow", geo.seg_path(a + d * h(.05), b - d * h(.02), [(0, h(.0745), h(.0705)), (1, h(.0695), h(.0655))], P),
                        top, 6, h(.004), 1, c.m("energy")), c.bone_side(s, "UpperArm"), "Armor")


def helmet(c):
    J, h = c.J, c.h
    z = lambda f: h(f)
    prof = [(.872, .040, .048, .006), (.90, .055, .064, .006), (.935, .060, .070, .004), (.965, .057, .068, -.002),
            (.988, .045, .058, -.008), (1.0, .022, .032, -.012)]
    path = [(V((0, h(oy), z(zz))), h(rx), h(ry), 2.4) for zz, rx, ry, oy in prof]
    shell = c.put(geo.loft("Helmet", path, 28, c.m("armor"), ref=X), "Head", "Helmet", bevel=h(.0025))
    # visor slot: boolean cut + recessed visor band
    band = [(V((0, h(.006), z(.913))), h(.061), h(.071), 2.4), (V((0, h(.005), z(.947))), h(.063), h(.073), 2.4)]
    cutter = geo.shell_dir("Visor_Cutter", [(q[0],) + tuple(x + h(.012) for x in q[1:3]) + q[3:] for q in band], FWD, 150, h(.03), 20,
                           c.m("dark"), ref=X)
    c.put(cutter, "Head", "Helmet")
    geo.boolean_cut(shell, cutter)
    shell.modifiers.move(len(shell.modifiers) - 1, 0)            # cut before bevel
    c.put(geo.shell_dir("Visor", [(q[0],) + tuple(x - h(.004) for x in q[1:3]) + q[3:] for q in band], FWD, 146, h(.006), 20,
                        c.m("visor"), ref=X), "Head", "Helmet")
    c.put(geo.loft("Head_Core", [(V((0, h(.004), z(.88))), h(.045), h(.05), 2.2), (V((0, h(.004), z(.95))), h(.054), h(.062), 2.2),
                                 (V((0, 0, z(.98))), h(.04), h(.05), 2.2)], 16, c.m("dark"), ref=X), "Head", "Body")
    # jaw guard
    c.put(geo.shell_dir("Jaw", [(V((0, h(.008), z(.874))), h(.043), h(.052), 2.4), (V((0, h(.008), z(.908))), h(.058), h(.068), 2.4)],
                        FWD, 118, h(.008), 14, c.m("trim"), ref=X), "Head", "Helmet", bevel=h(.0015))
    # swept twin crest fins + emerald crest light
    for s in (-1, 1):
        x = s * h(.014)
        pts = [V((x, h(.045), z(.975))), V((x, h(.0), z(1.012))), V((x, -h(.075), z(1.006))), V((x, -h(.11), z(.958))),
               V((x, -h(.05), z(.978)))]
        c.put(geo.blade(f"Crest_{'L' if s < 0 else 'R'}", pts, h(.007), c.m("trim"), bevel=h(.0015)), "Head", "Helmet")
    c.put(geo.blade("Crest_Light", [V((0, h(.03), z(.99))), V((0, -h(.06), z(1.0))), V((0, -h(.08), z(.985))), V((0, h(.01), z(.985)))],
                    h(.006), c.m("energy")), "Head", "Helmet")
    # sensor ear modules
    for s in (-1, 1):
        e = V((s * h(.058), -h(.004), z(.93)))
        ax = V((s, 0, 0))
        c.put(geo.cyl_ax(f"Ear_{'L' if s < 0 else 'R'}", e, e + ax * h(.014), h(.024), 16, c.m("metal")), "Head", "Helmet", bevel=h(.0015))
        c.put(geo.arc_ring(f"Ear_Ring_{'L' if s < 0 else 'R'}", e + ax * h(.0145), ax, h(.012), h(.017), h(.002), 0, math.tau, 20,
                           c.m("energy")), "Head", "Helmet")
        c.put(geo.blade(f"Ear_Fin_{'L' if s < 0 else 'R'}", [e + ax * h(.008) + V((0, -h(.01), h(.012))), e + ax * h(.008) + V((0, -h(.055), h(.03))),
                                                             e + ax * h(.008) + V((0, -h(.05), h(.02))), e + ax * h(.008) + V((0, -h(.012), -h(.004)))],
                        h(.004), c.m("armor2")), "Head", "Helmet")


def reactor(c):
    J, h = c.J, c.h
    F = V((0, h(.093), h(.718)))
    n = FWD
    c.put(geo.arc_ring("Reactor_Bezel", F, n, h(.026), h(.041), h(.014), 0, math.tau, 28, c.m("trim"), p=1.15), "UpperTorso", "Reactor",
          bevel=h(.0015))
    c.put(geo.arc_ring("Reactor_Housing", F - n * h(.008), n, h(.018), h(.03), h(.01), 0, math.tau, 28, c.m("dark"), p=1.15),
          "UpperTorso", "Reactor")
    c.put(geo.octa("Reactor_Core", F + n * h(.002), h(.014), h(.012), h(.02), c.m("energy")), "UpperTorso", "Reactor")
    for i in range(3):
        a0 = math.radians(90 + i * 120 - 40)
        c.put(geo.arc_ring(f"Reactor_Arc{i}", F + n * h(.004 + .002 * i), n, h(.046), h(.051), h(.004), a0, a0 + math.radians(80), 12,
                           c.m("energy")), "UpperTorso", "Reactor")
    for i, a in enumerate((0, 90, 180, 270)):
        t = math.radians(a)
        c.put(geo.ball(f"Reactor_Node{i}", F + V((math.cos(t) * h(.041), 0, math.sin(t) * h(.041) * 1.0)) + n * h(.006), h(.0045),
                       c.m("metal"), 8, 6), "UpperTorso", "Reactor")


def back(c):
    J, h = c.J, c.h
    B = V((0, -h(.088), h(.72)))
    c.put(geo.cyl_ax("Back_Reactor", B, B - FWD * h(.03), h(.034), 20, c.m("metal")), "UpperTorso", "Reactor", bevel=h(.002))
    c.put(geo.cyl_ax("Back_Reactor_Core", B - FWD * h(.03), B - FWD * h(.036), h(.022), 20, c.m("energy")), "UpperTorso", "Reactor")
    for s in (-1, 1):
        sd = "L" if s < 0 else "R"
        sh = J[sd + "_shoulder"]
        pts = [B - FWD * h(.02) + V((s * h(.02), 0, h(.02))), V((s * h(.05), -h(.11), h(.79))), V((s * h(.1), -h(.085), h(.835))),
               sh + V((s * -h(.02), -h(.04), h(.05)))]
        c.put(geo.tube(f"Conduit_{sd}", pts, h(.009), 8, c.m("energy")), "UpperTorso", "Reactor")
        c.put(geo.tube(f"Conduit_Sleeve_{sd}", pts[:3], h(.012), 8, c.m("metal")), "UpperTorso", "Body")


def extras(c):
    J, h = c.J, c.h
    head = J["head"]
    # floating neural modules (rigid, on their own 'Float' sockets parented to UpperTorso)
    for i, a in enumerate((-38, 0, 38)):
        t = math.radians(a)
        p = head + V((math.sin(t) * h(.15), -h(.1) - math.cos(t) * h(.04), h(.06) - abs(a) / 38 * h(.035)))
        c.put(geo.octa(f"Neural_Module{i}", p, h(.016), h(.016), h(.03), c.m("crystal")), "UpperTorso", "Accessories")
        c.put(geo.arc_ring(f"Neural_Frame{i}", p, FWD, h(.024), h(.029), h(.004), 0, math.tau, 4, c.m("trim"), p=1.0), "UpperTorso",
              "Accessories")
        c.put(geo.octa(f"Neural_Spark{i}", p, h(.005), h(.005), h(.01), c.m("energy")), "UpperTorso", "Accessories")
        c.att(f"Float_{i}", p, "UpperTorso", "floating neural module socket (bob/orbit in runtime)")
    # retractable holographic command display on the left forearm
    el, wr = J["L_elbow"], J["L_wrist"]
    mid = el.lerp(wr, 0.55)
    d = (wr - el).normalized()
    up = (V((-1, 0, 0.35)) - d * V((-1, 0, 0.35)).dot(d)).normalized()
    c.put(geo.obox("Holo_Emitter", mid + up * h(.04), d, FWD, (h(.05), h(.022), h(.012)), c.m("metal"), bevel=h(.003)),
          "LeftLowerArm", "Accessories")
    c.put(geo.obox("Holo_Panel", mid + up * h(.075) + FWD * h(.01), d, FWD, (h(.075), h(.05), h(.0015)), c.m("holo")),
          "LeftLowerArm", "Accessories").__setitem__("retractable", True)
    c.att("Holo_Projector", mid + up * h(.06), "LeftLowerArm", "holographic projection / tactical map")
    c.att("Ultimate_Field", V((0, 0, 0.05)), "HumanoidRootPart", "ABSOLUTE INTELLIGENCE ground field", radius=24)
    c.att("Ultimate_Cam_A", V((h(.55), h(.85), h(.75))), "HumanoidRootPart", "ultimate camera A", look_at="Chest_Reactor")
    c.att("Ultimate_Cam_B", V((-h(.3), h(.45), h(.2))), "HumanoidRootPart", "ultimate camera B (low hero)", look_at="Head_Top")


STYLE = dict(p=P, chest=chest, pauldron=pauldron, helmet=helmet, reactor=reactor, back=back, extras=extras)


def build(stage=1):
    c = Char("NEXUS", H, PALETTE, "standard_humanoid", prop=dict(sh_w=0.172), style=STYLE)
    body(c, STYLE)
    if stage > 1:
        evolve(c, stage)
    return c


META = dict(id="NEXUS", faction="neural_order", rarity="legendary", tier="hero", stage_tier="hero")


# ============================================================================ evolution
def evolve(c, stage):
    """Physical evolution geometry (Evolution layer, tagged stage=n). Stage II = Ascendant Commander prototype,
    Stage III = concept geometry (Neural Sovereign). Base parts are kept; evolution parts layer on top."""
    J, h = c.J, c.h
    if stage >= 2:
        for s in (-1, 1):
            sd = "L" if s < 0 else "R"
            sh = J[sd + "_shoulder"]
            bone = c.bone_side(s, "UpperArm")
            # swept pauldron command fins (two per side)
            for k, (up, back) in enumerate(((0.09, 0.03), (0.06, 0.07))):
                o = sh + V((s * h(.05), -h(.01) - h(back) * 0.3, h(.035)))
                pts = [o, o + V((s * h(.06), -h(back), h(up))), o + V((s * h(.11), -h(back) - h(.02), h(up) + h(.03))),
                       o + V((s * h(.075), -h(.01), h(.01)))]
                c.put(geo.blade(f"Evo2_Fin_{sd}{k}", pts, h(.008), c.m("trim"), bevel=h(.0015)), bone, "Evolution", stage=2)
                c.put(geo.blade(f"Evo2_FinGlow_{sd}{k}", [pts[0] + V((0, 0, h(.004))), pts[1] + V((0, 0, h(.002))),
                                                         pts[1].lerp(pts[2], 0.5)], h(.009), c.m("energy")), bone, "Evolution", stage=2)
            # gauntlet power rings
            el, wr = J[sd + "_elbow"], J[sd + "_wrist"]
            d = (wr - el).normalized()
            for k, t in enumerate((0.45, 0.7)):
                c.put(geo.arc_ring(f"Evo2_Gaunt_{sd}{k}", el.lerp(wr, t), d, h(.034), h(.04), h(.008), 0, math.tau, 20,
                                   c.m("energy" if k else "trim")), c.bone_side(s, "LowerArm"), "Evolution", stage=2)
            # neural wing blades from the back reactor
            B = V((s * h(.03), -h(.12), h(.74)))
            for k, (ang, ln) in enumerate(((28, .28), (8, .34), (-12, .24))):
                t = math.radians(ang)
                tip = B + V((s * math.cos(t) * h(ln), -h(.09) - k * h(.015), math.sin(t) * h(ln) + h(.06)))
                mid = B.lerp(tip, 0.55) + V((0, -h(.02), h(.03)))
                c.put(geo.blade(f"Evo2_Wing_{sd}{k}", [B, mid, tip, B.lerp(tip, 0.7) + V((0, 0, -h(.035)))], h(.007), c.m("armor"),
                                bevel=h(.0015)), "UpperTorso", "Evolution", stage=2)
                c.put(geo.tube(f"Evo2_WingVein_{sd}{k}", [B + V((0, -h(.004), 0)), mid + V((0, -h(.006), -h(.008))), tip + V((0, -h(.004), -h(.006)))],
                               h(.0035), 6, c.m("energy")), "UpperTorso", "Evolution", stage=2)
        # crown antenna + reactor halo
        top = J["top"]
        c.put(geo.blade("Evo2_Crown", [top + V((0, h(.02), -h(.01))), top + V((0, -h(.02), h(.07))), top + V((0, -h(.05), h(.075))),
                                       top + V((0, -h(.06), -h(.02)))], h(.008), c.m("trim"), bevel=h(.0015)), "Head", "Evolution", stage=2)
        F = V((0, h(.097), h(.718)))
        c.put(geo.arc_ring("Evo2_Reactor_Halo", F, FWD, h(.06), h(.066), h(.006), 0, math.tau, 4, c.m("energy"), p=1.0),
              "UpperTorso", "Evolution", stage=2)
        c.att("Evo2_Wing_Root", V((0, -h(.12), h(.74))), "UpperTorso", "Stage II wing VFX root")
    if stage >= 3:
        # Stage III concept: neural halo crown + six-module orbit ring
        hd = J["head"] + V((0, -h(.03), h(.12)))
        c.put(geo.arc_ring("Evo3_Halo", hd, V((0, 0.35, 1)), h(.085), h(.095), h(.006), 0, math.tau, 40, c.m("energy")),
              "Head", "Evolution", stage=3)
        c.put(geo.arc_ring("Evo3_HaloFrame", hd + V((0, 0, -h(.004))), V((0, 0.35, 1)), h(.096), h(.104), h(.008), 0, math.tau, 40,
                           c.m("trim")), "Head", "Evolution", stage=3)
        for i in range(6):
            t = i / 6 * math.tau
            p = V((math.cos(t) * h(.34), math.sin(t) * h(.34) - h(.05), h(.62) + math.sin(t * 2) * h(.03)))
            c.put(geo.octa(f"Evo3_Orbit{i}", p, h(.02), h(.02), h(.036), c.m("crystal")), "UpperTorso", "Evolution", stage=3)
            c.put(geo.octa(f"Evo3_OrbitCore{i}", p, h(.007), h(.007), h(.013), c.m("energy")), "UpperTorso", "Evolution", stage=3)


EVOLUTION = {
    1: dict(name="NEXUS", title="Adaptive Commander", status="modeled"),
    2: dict(name="NEXUS ASCENDANT", title="Ascendant Commander", status="prototype_modeled",
            adds=["pauldron command fins", "gauntlet power rings", "neural wing blades", "crown antenna", "reactor halo"]),
    3: dict(name="NEXUS SOVEREIGN", title="Neural Sovereign", status="concept_geometry", adds=["neural halo crown", "six-module orbit"]),
    4: dict(name="NEXUS OMNIARCH", title="Omniarch", status="documented"),
    5: dict(name="NEXUS SINGULAR", title="Singular Intelligence", status="documented"),
}

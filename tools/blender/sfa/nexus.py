"""World 1 - NEXUS PRIME.  Layout (studs, +Y = north, plaza centre at origin):

    NW Archive        N  Grand Dimension Gate        NE Command Center
    W  AI Containment     [ Nexus Plaza / Reactor ]   E  Commander HQ District
    SW Neural Academy  S  Technology Arsenal (spawn side)   SE Evolution Sanctuary

Districts float on separate mega-platforms linked by bridges (streaming zones = platforms).
"""
import math
import random
import bpy
from mathutils import Vector
from .core import (In, box, cyl, ring, torus, prism, loft_profile, place, obj, empty, key, spin, polar, facing,
                   TAU, join_mesh, mesh_from_bm, bm_box)
from .materials import M
from . import kit
from .markers import mk, boundary
from .text3d import text_mesh

PLAZA_R = 150
DISTRICTS = {
    # name: (angle_deg, distance, platform radius)  -- round platforms
    "Gate":       (90, 600, 175),
    "Command":    (45, 470, 120),
    "Archive":    (135, 470, 130),
    "Academy":    (225, 470, 135),
    "Arsenal":    (270, 420, 105),
    "Evolution":  (315, 470, 120),
}
CONTAINMENT = dict(x0=-330, x1=-1080, w=320)      # long west platform (sniping)
HQ = dict(x0=330, x1=1010, w=360)                  # east platform, 8 plots


def dpos(name):
    a, d, _r = DISTRICTS[name]
    return polar(d, math.radians(a))


# ======================================================================= ground / platforms
def mega_platform_rect(name, x0, x1, w, h=10):
    cx, L = (x0 + x1) / 2, abs(x1 - x0)
    box(f"SM_{name}_Deck", (L, w, 1.2), (cx, 0, -1.2), M("Floor"), bevel=0.3, z0=True)
    box(f"SM_{name}_Body", (L - 6, w - 6, h), (cx, 0, -h - 1.2), M("Graphite"), bevel=1.0, z0=True)
    box(f"SM_{name}_Keel", (L * 0.8, w * 0.5, 14), (cx, 0, -h - 15), M("GraphiteDark"), bevel=2.0, z0=True)
    for side in (-1, 1):
        box(f"SM_{name}_EdgeGlow{side}", (L - 8, 0.8, 0.8), (cx, side * (w / 2 - 2.6), -h * 0.5), M("Cyan"), z0=True)
    # perimeter railings
    rail = kit.railing(16)
    n = int((L - 20) // 16)
    for side in (-1, 1):
        for i in range(n):
            x = min(x0, x1) + 10 + 8 + i * 16
            if abs(x - (x0 if x0 > 0 else x0)) < 30:   # keep the bridge landing open
                continue
            place(f"SM_{name}_Rail", rail, (x, side * (w / 2 - 1), 0))


def round_platform(name, center, r):
    me = kit.platform_disc(r, h=10)
    place(f"SM_{name}_Platform", me, center)
    loft_profile(f"SM_{name}_Underside", [(r - 4, -10), (r * 0.6, -28), (r * 0.25, -40), (0.5, -44)], n=48,
                 loc=center, mat=M("GraphiteDark"))
    ring(f"SM_{name}_UnderGlow", r * 0.42, r * 0.46, 0.6, (center[0], center[1], -32.5), M("Cyan"), n=48)


def bridge_between(name, p0, p1, width=24):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    me = kit.bridge(round(L / 8) * 8, width)
    ob = place(f"SM_Bridge_{name}", me, (p0 + p1) / 2, (0, 0, math.atan2(d.y, d.x) - math.pi / 2))
    ob.scale.y = L / (round(L / 8) * 8)
    return ob


def base_world():
    with In("NexusPrime/00_Layout"):
        # plaza platform
        round_platform("Plaza", (0, 0, 0), PLAZA_R + 12)
        for n, (a, d, r) in DISTRICTS.items():
            round_platform(n, dpos(n), r)
            dirv = Vector(polar(1, math.radians(a)))
            bridge_between(n, dirv * (PLAZA_R + 8), dirv * (d - r + 4))
        mega_platform_rect("Containment", CONTAINMENT["x0"], CONTAINMENT["x1"], CONTAINMENT["w"])
        bridge_between("Containment", (-PLAZA_R - 8, 0, 0), (CONTAINMENT["x0"] + 4, 0, 0), 32)
        mega_platform_rect("HQDistrict", HQ["x0"], HQ["x1"], HQ["w"])
        bridge_between("HQDistrict", (PLAZA_R + 8, 0, 0), (HQ["x0"] - 4, 0, 0), 32)
        # cloud sea far below the floating city
        box("SM_CloudSea", (9000, 9000, 1), (0, 0, -180), M("Water"), z0=True)
        for n in DISTRICTS:
            c = dpos(n)
            mk("FASTTRAVEL", n, "01", (c[0], c[1], 0.5), size=6)
        mk("FASTTRAVEL", "Containment", "01", (CONTAINMENT["x0"] - 30, 0, 0.5), size=6)
        mk("FASTTRAVEL", "HQDistrict", "01", (HQ["x0"] + 30, 0, 0.5), size=6)
        mk("FASTTRAVEL", "Plaza", "01", (0, -70, 4.5), size=6)


# ======================================================================= NEXUS PLAZA
def arch(name, w=74, h=64, thick=9, opening=(48, 46), loc=(0, 0, 0), rot_z=0.0):
    """Monumental avenue arch: custom silhouette (outer pointed ellipse, inner opening) + trim."""
    def arc(rx, rz, n=24):
        return [(-rx * math.cos(math.pi * i / n), rz * math.sin(math.pi * i / n) ** 0.85) for i in range(n + 1)]
    outer = arc(w / 2, h)
    inner = arc(opening[0] / 2, opening[1])
    poly = outer + [(p[0], p[1]) for p in reversed(inner)]
    ob = prism(f"SM_{name}", [(x, z) for x, z in poly], thick, mat=M("Pearl"))
    ob.rotation_euler = (math.pi / 2, 0, rot_z)
    ob.location = Vector(loc) + Vector((math.sin(rot_z) * thick / 2, -math.cos(rot_z) * thick / 2, 0)) * -1
    trim = [(x * 1.04, z * 1.02) for x, z in inner]
    trim_poly = trim + [(x, z) for x, z in reversed(inner)]
    t = prism(f"SM_{name}_Trim", trim_poly, thick + 0.6, mat=M("Cyan"))
    t.rotation_euler = ob.rotation_euler
    t.location = ob.location + Vector((math.sin(rot_z), -math.cos(rot_z), 0)) * 0.3
    # feet / plinths
    for sx in (-1, 1):
        off = Vector((math.cos(rot_z), math.sin(rot_z), 0)) * sx * (w + opening[0]) / 4
        box(f"SM_{name}_Plinth", ((w - opening[0]) / 2 + 4, thick + 4, 5), Vector(loc) + off, M("Graphite"),
            bevel=0.6, rot=(0, 0, rot_z), z0=True)
    return ob


def reactor(center=(0, 0, 0)):
    cx, cy, _ = center
    with In("NexusPrime/01_Plaza/Reactor"):
        place("SM_Reactor_Podium", kit.platform_disc(48, h=4, light="Emerald"), (cx, cy, 4))
        place("SM_Reactor_Podium2", kit.platform_disc(32, h=3, light="Cyan"), (cx, cy, 7))
        loft_profile("SM_Reactor_Base", [(26, 7), (26, 10), (21, 14), (16, 15), (14, 15)], n=64, loc=(cx, cy, 0),
                     mat=M("Graphite"))
        cyl("SM_Reactor_Core", 8.5, 56, (cx, cy, 12), M("Emerald"), n=32)
        cyl("SM_Reactor_CoreGlass", 11, 58, (cx, cy, 11), M("Glass"), n=48)
        # ribs - custom leaning struts around the core
        rib = kit.strut(62, -7, 2.0)
        for i in range(8):
            a = TAU * i / 8
            p = polar(19, a, 10, (cx, cy))
            place("SM_Reactor_Rib", rib, p, (0, 0, a + math.pi / 2))
        loft_profile("SM_Reactor_Crown", [(4, 70), (20, 72), (23, 76), (17, 80), (8, 84), (0.5, 92)], n=64,
                     loc=(cx, cy, 0), mat=M("Pearl"))
        ring("SM_Reactor_CrownGlow", 20.2, 21.6, 1.2, (cx, cy, 74.5), M("Cyan"), n=64)
        cyl("FX_Reactor_SkyBeam", 1.6, 700, (cx, cy, 92), M("CyanSoft"), n=12)
        # animated energy rings (separate assemblies, named pivots at their centres)
        for i, (R, tilt, speed, mat) in enumerate([(28, 18, 0.10, "Cyan"), (33, -24, -0.07, "Emerald"),
                                                    (38, 8, 0.05, "Silver")]):
            piv = empty(f"PIVOT_Reactor_Ring{i+1}", (cx, cy, 40 + i * 6), (math.radians(tilt), 0, 0), "SPHERE", 4)
            t = torus(f"ANIM_Reactor_Ring{i+1}", R, 0.9 if mat != "Silver" else 1.4, mat=M(mat), n=96, m=10)
            t.parent = piv
            spin(t, "Z", speed, 0, 240)
            for k in range(6):
                a = TAU * k / 6
                nd = box(f"ANIM_Reactor_Ring{i+1}_Node", (3.6, 3.6, 3.6), polar(R, a), M("Graphite"), bevel=0.5)
                nd.parent = t


def plaza():
    with In("NexusPrime/01_Plaza"):
        # plaza floor detailing: concentric rings + radial seams
        ring("SM_Plaza_FloorRingA", 46, 62, 0.25, (0, 0, 0), M("PearlPanel"), n=128)
        ring("SM_Plaza_FloorRingB", 62, 63, 0.3, (0, 0, 0), M("CyanSoft"), n=128)
        ring("SM_Plaza_FloorRingC", 100, 102, 0.3, (0, 0, 0), M("FloorDark"), n=128)
        ring("SM_Plaza_FloorRingD", 145, 152, 0.4, (0, 0, 0), M("Graphite"), n=128)
        for i in range(16):
            a = TAU * i / 16
            if i % 2 == 0:
                place("SM_Plaza_FloorBand", kit_floor_band(), polar(0, a), (0, 0, a))
        reactor()
        # energy conduits radiating from the reactor to each avenue
        cmesh = kit.conduit(88)
        for i in range(8):
            a = TAU * i / 8 + TAU / 16
            place("SM_Plaza_Conduit", cmesh, polar(106, a, 1.2), (0, 0, a))
        # monumental arches on the 4 main avenues
        for nm, a in (("N", 90), ("E", 0), ("W", 180), ("S", 270)):
            ar = math.radians(a)
            arch(f"Plaza_Arch_{nm}", loc=polar(PLAZA_R - 6, ar), rot_z=ar - math.pi / 2)
        # elevated ring walkway (z=26) with columns, glass parapet, observation balconies
        ring("SM_Plaza_Skyway_Deck", 92, 104, 1.6, (0, 0, 26), M("Floor"), n=128)
        ring("SM_Plaza_Skyway_Under", 94, 102, 2.6, (0, 0, 23.4), M("Graphite"), n=128)
        ring("SM_Plaza_Skyway_Glow", 97.5, 98.5, 0.3, (0, 0, 23.2), M("Cyan"), n=128)
        for R in (92.3, 103.7):
            ring(f"SM_Plaza_Skyway_Glass{int(R)}", R - 0.15, R + 0.15, 3.2, (0, 0, 27.6), M("Glass"), n=128)
            torus(f"SM_Plaza_Skyway_Rail{int(R)}", R, 0.3, (0, 0, 31), M("Silver"), n=128, m=6)
        colm = kit.column(26, 1.8)
        for i in range(16):
            a = TAU * i / 16
            place("SM_Plaza_Skyway_Column", colm, polar(98, a + TAU / 32))
        for i, a in enumerate([45, 135, 225, 315]):
            ar = math.radians(a)
            c = polar(116, ar, 26)
            cyl(f"SM_Plaza_ObsDeck{i+1}_Floor", 13, 1.2, (c[0], c[1], 25.4), M("Glass"), n=48)
            ring(f"SM_Plaza_ObsDeck{i+1}_Rim", 12.6, 13.6, 1.8, (c[0], c[1], 25), M("Silver"), n=48)
            torus(f"SM_Plaza_ObsDeck{i+1}_Rail", 13.1, 0.3, (c[0], c[1], 30), M("Silver"), n=48, m=6)
            loft_profile(f"SM_Plaza_ObsDeck{i+1}_Bracket", [(2, 0), (2.5, 12), (9, 24.5), (0.5, 24.5)], n=12,
                         loc=(c[0], c[1], 0), mat=M("Graphite"))
            mk("OBS", "Plaza", f"Overlook{i+1}", (c[0], c[1], 26.6), ar - math.pi / 2, view="district_overlook")
        # glass elevators to the skyway (animated cars)
        for i, a in enumerate([0, 180]):
            ar = math.radians(a + 22)
            c = polar(98, ar)
            cyl(f"SM_Plaza_Elevator{i+1}_Shaft", 5, 34, (c[0], c[1], 0), M("Glass"), n=24)
            ring(f"SM_Plaza_Elevator{i+1}_Frame", 4.9, 5.6, 34, (c[0], c[1], 0), M("Silver"), n=6)
            car = cyl(f"ANIM_Plaza_Elevator{i+1}_Car", 4.4, 0.8, (c[0], c[1], 0.2), M("Cyan"), n=24)
            for f, zz in ((0, 0.2), (72, 0.2), (144, 26.2), (216, 26.2), (288, 0.2)):
                key(car, "location", f, (c[0], c[1], zz))
        # avenue holo signage at each of the 8 exits
        holo = kit.holo_display(10, 5)
        labels = {90: "DIMENSION GATE", 45: "COMMAND CENTER", 0: "COMMANDER HQ", 315: "EVOLUTION",
                  270: "ARSENAL", 225: "NEURAL ACADEMY", 180: "AI CONTAINMENT", 135: "AI ARCHIVE"}
        for a, label in labels.items():
            ar = math.radians(a)
            off = TAU / 40
            c = polar(PLAZA_R - 22, ar + off)
            place(f"SM_Plaza_Sign_{label.replace(' ', '')}", holo, c, (0, 0, ar - math.pi / 2))
            text_mesh(f"SM_Plaza_SignText_{label.replace(' ', '')}", label, 0.9, 0.05, 0.0, M("Cyan"),
                      loc=(c[0] - math.cos(ar) * 0.3, c[1] - math.sin(ar) * 0.3, 10.2), rot=(math.pi / 2, 0, ar + math.pi / 2))
        # landscaping: planter arcs with stylised trees between avenues
        tree = tree_mesh()
        for q in range(8):
            a0 = TAU * q / 8 + math.radians(8)
            a1 = a0 + math.radians(29)
            ring(f"SM_Plaza_Planter{q}", 118, 134, 2.2, (0, 0, 0), M("PearlPanel"), n=64, a0=a0, a1=a1)
            ring(f"SM_Plaza_PlanterGrass{q}", 119, 133, 2.4, (0, 0, 0), M("Grass"), n=64, a0=a0 + 0.004, a1=a1 - 0.004)
            for k in range(3):
                a = a0 + (a1 - a0) * (k + 0.5) / 3
                place("SM_Plaza_Tree", tree, polar(126, a, 2.4), (0, 0, random.uniform(0, TAU)),
                      (s := random.uniform(0.85, 1.15), s, s))
        # light posts around the inner ring
        lp = kit.light_post(14)
        for i in range(16):
            place("SM_Plaza_LightPost", lp, polar(82, TAU * i / 16 + TAU / 32))
        # robotic maintenance stations
        for i, a in enumerate([20, 160, 200, 340]):
            maintenance_station(f"Plaza_Maint{i+1}", polar(74, math.radians(a)), math.radians(a))
        title_monument()
        spawn_area()


def tree_mesh():
    from .core import kit_mesh
    def b():
        parts = [cyl("trunk", 0.7, 7, (0, 0, 0), M("Graphite"), n=8, r2=0.4),
                 loft_profile("crown", [(0.1, 5), (5.5, 7), (6, 10), (4.5, 14), (0.1, 16.5)], n=16, mat=M("Grass")),
                 torus("halo", 4.2, 0.15, (0, 0, 9), M("Emerald"), n=24, m=4)]
        return join_mesh("KIT_tree", parts)
    return kit_mesh("tree", b)


def maintenance_station(name, loc, a):
    place(f"SM_{name}_Generator", kit.generator(), loc, (0, 0, a + math.pi / 2))
    base = Vector(loc) + Vector((math.cos(a), math.sin(a), 0)) * -9
    cyl(f"SM_{name}_ArmBase", 1.8, 2, base, M("Graphite"), n=12)
    piv = empty(f"PIVOT_{name}_Arm", (base.x, base.y, 2), (0, 0, a), "SPHERE", 2)
    up = box(f"ANIM_{name}_ArmUpper", (1.2, 1.2, 9), (0, 0, 0), M("Pearl"), bevel=0.3, z0=True)
    up.parent = piv
    up.rotation_euler = (math.radians(35), 0, 0)
    fore = box(f"ANIM_{name}_ArmFore", (1.0, 1.0, 7), (0, 0, 9), M("Pearl"), bevel=0.3, z0=True)
    fore.parent = up
    fore.rotation_euler = (math.radians(70), 0, 0)
    tool = cyl(f"ANIM_{name}_ArmTool", 0.8, 1.4, (0, 0, 7), M("Cyan"), n=8)
    tool.parent = fore
    for f, rz in ((0, a), (60, a + 0.7), (120, a)):
        key(piv, "rotation_euler", f, (0, 0, rz))


def title_monument():
    y = -84
    with In("NexusPrime/01_Plaza/TitleMonument"):
        prism("SM_Title_Pedestal", [(-46, -7), (46, -7), (52, 0), (46, 7), (-46, 7), (-52, 0)], 4, (0, y, 0), M("Graphite"),
              bevel=0.4)
        prism("SM_Title_PedestalTop", [(-44, -5), (44, -5), (49, 0), (44, 5), (-44, 5), (-49, 0)], 1, (0, y, 4), M("Pearl"),
              bevel=0.2)
        box("SM_Title_Glow", (88, 0.4, 0.5), (0, y - 5.6, 3.6), M("Cyan"), z0=True)
        text_mesh("SM_Title_Text", "SNIPE FOR AI", 11, 2.2, 0.25, M("Pearl"), loc=(0, y - 1.5, 5))
        text_mesh("SM_Title_Subtitle", "THE SINGULARITY", 3.6, 0.6, 0.06, M("Emerald"), loc=(0, y - 2.6, 18))
        box("SM_Title_Backplate", (96, 1.2, 4.6), (0, y + 2.5, 0), M("GraphiteDark"), bevel=0.4, z0=True)
        for sx in (-1, 1):
            prism(f"SM_Title_Fin{sx}", [(0, 0), (4, 0), (2, 34), (0, 30)], 2, (sx * 50 - (0 if sx > 0 else 4), y + 3.5, 0),
                  M("Silver")).rotation_euler = (math.pi / 2, 0, 0)


def spawn_area():
    with In("NexusPrime/01_Plaza/Spawn"):
        c = (0, -112, 0)
        place("SM_Spawn_Pad", kit.platform_disc(14, h=1.2, light="Emerald"), (c[0], c[1], 1.2))
        ring("SM_Spawn_Halo", 15.5, 16.5, 0.3, (c[0], c[1], 1.25), M("Emerald"), n=64)
        for i in range(8):
            a = TAU * i / 8
            p = polar(8, a, 1.4, c[:2])
            mk("SPAWN", "Plaza", f"{i+1:02d}", p, math.radians(90) - math.pi / 2, size=2.5)
        mk("CAM", "Plaza", "ArrivalEnd", (0, -134, 9), size=4, note="Cinematic 01 end frame")


# ======================================================================= markers / scale refs
def scale_refs():
    with In("NexusPrime/99_ScaleReference"):
        place("REF_Player_Spawn", kit.mannequin(5.5), (6, -100, 1.2))
        place("REF_AI_Standard", kit.mannequin(6.5, "Violet"), (10, -100, 1.2))


# ======================================================================= preview cameras
def preview_shots():
    g = Vector(dpos("Gate")); ev = Vector(dpos("Evolution")); ac = Vector(dpos("Academy"))
    x0 = CONTAINMENT["x0"]
    return {
        "plaza_aerial": ((300, -360, 250), (0, 0, 15), 26),
        "plaza_eye_spawn": ((0, -132, 7.5), (0, 0, 34), 22),
        "plaza_reactor_close": ((46, -58, 18), (0, 0, 46), 22),
        "plaza_monument": ((-18, -106, 3.5), (8, -86, 10), 18),
        "city_aerial": ((1100, -1300, 900), (-80, 120, 0), 26),
        "gate_hero": ((120, g.y - 300, 40), (0, g.y, 95), 24),
        "gate_eye": ((0, g.y - 140, 17), (0, g.y, 80), 20),
        "containment_aerial": ((x0 + 120, -380, 260), (x0 - 330, 0, 0), 24),
        "containment_snipe_eye": ((x0 - 112, 0, 35.5), (x0 - 420, 0, 4), 28),
        "containment_closeup": ((x0 - 60, -110, 14), (x0 - 140, -40, 18), 22),
        "hq_aerial": ((330, -260, 160), (430, 95, 10), 26),
        "hq_eye": ((430, 0, 6), (430, 95, 18), 20),
        "evolution_close": ((ev.x + 14, ev.y - 14, 10), (ev.x - 30, ev.y + 30, 12), 16),
        "academy_aerial": ((ac.x + 160, ac.y - 160, 120), (ac.x, ac.y, 0), 26),
    }


def cinematics():
    from . import cinematics as C
    g = Vector(dpos("Gate"))
    C.make("01", "The Arrival at Nexus Prime", 300, [
        (0, (1500, -2300, 700), (0, 0, 80), 24),
        (96, (760, -1100, 330), (0, 0, 70)),
        (192, (240, -420, 130), (0, 0, 70)),
        (264, (70, -180, 62), (0, 0, 60), 22),
        (336, (-6, -230, 30), (0, -84, 22)),
        (396, (-4, -146, 12), (0, -84, 14)),
        (432, (0, -134, 9), (0, 0, 30), 24)],
        events=[{"t": 8.0, "event": "reactor_reveal"}, {"t": 16.5, "event": "title_monument"}, {"t": 18.0, "event": "restore_controls"}],
        storyboard=["High above the cloud sea; skyline and floating platforms", "Glide between skyline towers toward the city",
                    "Reactor sky-beam reveal", "Orbit the reactor rings", "Descend under the skyway past the arch",
                    "Title monument fly-by", "Settle behind the player at the spawn pad"])
    x0 = CONTAINMENT["x0"]
    C.make("02", "AI Containment District Introduction", 800, [
        (0, (x0 + 140, -40, 30), (x0 - 40, 0, 20)), (60, (x0 + 30, -10, 22), (x0 - 40, 0, 18)),
        (120, (x0 - 60, 0, 40), (x0 - 300, 0, 0)), (192, (x0 - 104, 8, 36), (x0 - 420, 0, 4))],
        events=[{"t": 1.25, "event": "door_open", "target": "ANIM_Cont_MainDoor*"}, {"t": 3.0, "event": "scanners_on"}],
        storyboard=["Approach the containment facade", "Main doors part", "Rise over the lanes", "Land on the sniping deck"])
    ox, oy = hq_plot_origins()[0]
    C.make("03", "Headquarters Acquisition", 1000, [
        (0, (ox - 60, oy - 140, 40), (ox, oy, 15)), (60, (ox - 10, oy - 80, 12), (ox, oy - 20, 10)),
        (120, (ox + 40, oy - 60, 30), (ox + 46, oy + 30, 4)), (168, (ox + 60, oy - 120, 34), (ox, oy + 10, 14))],
        events=[{"t": 2.5, "event": "door_open", "target": "ANIM_HQ_Door*"}, {"t": 2.5, "event": "training_machine_on"}],
        storyboard=["Approach the plot", "Energy systems ignite", "Entrance opens", "Training machinery spins up", "Hero shot"])
    ev = Vector(dpos("Evolution"))
    C.make("04", "Evolution Sanctuary", 1200, [
        (0, (ev.x, ev.y - 40, 6), (ev.x, ev.y, 20)), (80, (ev.x + 30, ev.y - 25, 18), (ev.x, ev.y, 24)),
        (192, (ev.x, ev.y - 34, 40), (ev.x, ev.y, 18), 20)],
        events=[{"t": 2.5, "event": "platform_rise"}, {"t": 4.2, "event": "arms_engage"}],
        storyboard=["Chamber dark", "Rings spin up", "Platform rises", "Arms engage", "Showcase"])
    C.make("05", "Grand Dimension Gate Activation", 0, [
        (0, (60, g.y - 330, 30), (0, g.y, 90), 24), (60, (110, g.y - 260, 50), (0, g.y, 96)),
        (150, (40, g.y - 190, 60), (0, g.y, 100)), (200, (8, g.y - 120, 90), (0, g.y, 100), 22),
        (240, (0, g.y - 6, 100), (0, g.y + 50, 100), 18)],
        events=[{"t": 1.0, "event": "gate_state", "state": "activation"}, {"t": 2.5, "event": "gate_state", "state": "ring_rotation"},
                {"t": 4.5, "event": "gate_state", "state": "energy_buildup"}, {"t": 6.25, "event": "gate_state", "state": "portal_opening"},
                {"t": 9.6, "event": "fade_white_then_teleport", "destination": "ForgottenNetwork"}],
        storyboard=["Dormant gate, squad on the deployment platform", "Clamps retract, beacons spin", "Rings accelerate",
                    "Generators charge", "Portal opens", "Camera pushes through the portal -> Forgotten Network"])
def kit_floor_band():
    from .core import kit_mesh
    def b():
        return join_mesh("KIT_floorband", [box("b", (82, 5, 0.2), (106, 0, 0), M("FloorDark"), z0=True),
                                            box("g", (82, 0.6, 0.26), (106, 0, 0), M("CyanSoft"), z0=True)])
    return kit_mesh("floorband", b)


# ======================================================================= GRAND DIMENSION GATE
def gate():
    from . import gate as G
    G.build(dpos("Gate"))


# ======================================================================= AI CONTAINMENT DISTRICT
SECTORS = ["Prototype Laboratory", "Industrial Intelligence Factory", "Cyber Intelligence District",
           "Advanced Neural Research Facility", "Quantum Containment Zone", "Restricted Singularity Sector"]
SECTOR_COLORS = ["Cyan", "Gold", "Emerald", "Violet", "CyanSoft", "WarnRed"]


def containment():
    x0, x1, w = CONTAINMENT["x0"], CONTAINMENT["x1"], CONTAINMENT["w"]
    wall = kit.wall_panel(16, 24)
    with In("NexusPrime/02_Containment/Entrance"):
        # monumental entrance facade at the bridge landing with a large animated door
        fx = x0 - 40
        for i in range(-9, 10):
            if abs(i) <= 1:
                continue
            place("SM_Cont_FacadeWall", wall, (fx, i * 16, 0), (0, 0, -math.pi / 2))
        prism("SM_Cont_GateFrame", [(-22, 0), (22, 0), (22, 40), (14, 48), (-14, 48), (-22, 40)], 6, (fx, 0, 0),
              M("Graphite"), bevel=0.5).rotation_euler = (math.pi / 2, 0, -math.pi / 2)
        text_mesh("SM_Cont_Title", "AI CONTAINMENT", 4, 0.4, 0.04, M("Cyan"), loc=(fx + 3.6, 0, 42),
                  rot=(math.pi / 2, 0, math.pi / 2))
        for side in (-1, 1):
            leaf = box(f"ANIM_Cont_MainDoor{'L' if side < 0 else 'R'}", (2, 15, 34), (fx, side * 7.5, 0), M("PearlPanel"),
                       bevel=0.3, z0=True)
            box(f"ANIM_Cont_MainDoorStripe{side}", (2.2, 1, 30), (0, -side * 6.5, 2), M("Cyan"), z0=True).parent = leaf
            for f, dy in ((800, 0), (830, 0), (870, side * 14)):
                key(leaf, "location", f, (fx, side * 7.5 + dy, 0))
            mk("DOOR", "Containment", f"Main{'L' if side < 0 else 'R'}", (fx, side * 7.5, 0), open_offset=[0, 14 * side, 0])
        place("SM_Cont_Tower1", kit.tower(41, 70, 18), (fx - 12, -150, 0))
        place("SM_Cont_Tower2", kit.tower(42, 70, 18), (fx - 12, 150, 0))
    with In("NexusPrime/02_Containment/Sector1_PrototypeLab"):
        prototype_lab()
    with In("NexusPrime/02_Containment/FutureSectors"):
        future_sector_gates()


def prototype_lab():
    x0, w = CONTAINMENT["x0"], CONTAINMENT["w"]
    ox = x0 - 110                         # observation platform x
    # --- elevated sniping observation platform (z = 30)
    prism("SM_S1_ObsDeck", [(-14, -70), (10, -70), (16, -60), (16, 60), (10, 70), (-14, 70)], 2.0, (ox, 0, 28), M("Floor"),
          bevel=0.3)
    prism("SM_S1_ObsUnder", [(-12, -66), (8, -66), (12, -56), (12, 56), (8, 66), (-12, 66)], 4.0, (ox, 0, 24), M("Graphite"),
          bevel=0.5)
    colm = kit.column(24, 1.6)
    for y in (-60, -20, 20, 60):
        place("SM_S1_ObsColumn", colm, (ox - 4, y, 0))
    place("SM_S1_ObsStairs", kit.stair(14, 28, 40), (ox - 34, -40, 0), (0, 0, -math.pi / 2))
    # the sniping edge faces WEST (-x), over the hunting field
    for y in range(-64, 65, 16):
        place("SM_S1_ObsRail", kit.railing(16), (ox - 13, y, 30), (0, 0, math.pi / 2))
    box("SM_S1_ObsWindshield", (0.4, 136, 3), (ox - 14.5, 0, 33.5), M("Glass"), z0=True)
    for i, y in enumerate(range(-56, 57, 16)):
        mk("OBS", "Sector1", f"Snipe{i+1:02d}", (ox - 8, y, 30), math.pi / 2, lane_min=150, lane_max=320)
        if i % 2 == 0:
            place("SM_S1_ScanStation", kit.lab_console(), (ox - 1, y, 30), (0, 0, math.pi / 2))
    for i, y in enumerate((-40, 0, 40)):
        place("SM_S1_TargetInfoHolo", kit.holo_display(12, 5), (ox + 12, y, 30), (0, 0, math.pi / 2))
    # --- hunting floor: 3 transport lanes running west, separated by energy barriers
    fx0, fx1 = ox + 28 - 2 * 28, x0 - 760          # field spans from just past platform to emergence chambers
    fx0 = ox - 30
    L = abs(fx1 - fx0)
    cx = (fx0 + fx1) / 2
    box("SM_S1_FieldFloor", (L, 240, 0.4), (cx, 0, 0), M("FloorDark"), z0=True)
    lanes = (-80, 0, 80)
    for li, y in enumerate(lanes):
        box(f"SM_S1_Lane{li+1}", (L, 36, 0.6), (cx, y, 0), M("PearlPanel"), bevel=0.1, z0=True)
        for side in (-1, 1):
            box(f"SM_S1_LaneEdge{li}{side}", (L, 0.8, 0.8), (cx, y + side * 18, 0), M("Cyan"), z0=True)
        # conveyor rollers (animated as a UV-less scrolling set: rollers spin)
        conv = box(f"SM_S1_Conveyor{li+1}", (L * 0.55, 10, 1.4), (cx - L * 0.15, y, 0), M("Graphite"), bevel=0.2, z0=True)
        for k in range(0, int(L * 0.55), 24):
            chev = box(f"ANIM_S1_ConveyorChevron{li+1}", (2, 8, 0.3), (cx - L * 0.15 - L * 0.275 + k, y, 1.4), M("Cyan"), z0=True)
            for f, dx in ((0, 0), (96, 24)):
                key(chev, "location", f, (chev.location.x + dx * (1 if f else 0) - (0 if f else 0), y, 1.4), "LINEAR")
        # AI movement routes (zig-zag through cover)
        for k in range(8):
            x = fx0 - 40 - k * (L - 80) / 7
            mk("AIROUTE", "Sector1", f"L{li+1}_{k+1:02d}", (x, y + (6 if k % 2 else -6), 0.6), 0.0, lane=li + 1, order=k + 1)
        for k in range(3):
            mk("CAPTURE", "Sector1", f"L{li+1}_{k+1}", (fx0 - 120 - k * 70, y, 0.6), 0.0, lane=li + 1)
    for y in (-40, 40):
        box(f"SM_S1_EnergyBarrier{y}", (L * 0.9, 0.3, 10), (cx, y, 0), M("Hologram"), z0=True)
        for k in range(0, int(L * 0.9), 40):
            place("SM_S1_BarrierPost", kit.light_post(11), (cx - L * 0.45 + k, y, 0))
    # scanning arches over the lanes
    for k, x in enumerate((fx0 - 90, fx0 - 200)):
        for li, y in enumerate(lanes):
            ar = ring(f"SM_S1_ScanArch{k}{li}", 19, 21.5, 3, (x, y, 0), M("Graphite"), n=48, a0=0, a1=math.pi, z0=False)
            ar.rotation_euler = (math.pi / 2, 0, math.pi / 2)
            gl = ring(f"ANIM_S1_ScanBeam{k}{li}", 18.4, 19, 1.0, (x, y, 0), M("Cyan"), n=48, a0=0, a1=math.pi, z0=False)
            gl.rotation_euler = (math.pi / 2, 0, math.pi / 2)
            for f, dx in ((0, -1.4), (24, 1.4), (48, -1.4)):
                key(gl, "location", f, (x + dx, y, 0))
    # cover: crates, consoles, generators scattered between lanes
    cr = kit.crate()
    rnd = random.Random(5)
    for k in range(26):
        x = fx0 - 40 - rnd.uniform(0, L - 120)
        y = rnd.choice(lanes) + rnd.choice((-12, 12))
        place("SM_S1_Cover", cr, (x, y, 0.6), (0, 0, rnd.uniform(0, 1)))
    for k, (x, y) in enumerate([(fx0 - 150, -120), (fx0 - 300, 120), (fx0 - 420, -120)]):
        place("SM_S1_Generator", kit.generator(), (x, y, 0), (0, 0, 0))
    # suspended mechanical bridges across the lanes (z = 18)
    for k, x in enumerate((fx0 - 140, fx0 - 330)):
        place(f"SM_S1_SuspendedBridge{k}", kit.bridge(240, 10), (x, 0, 18), (0, 0, 0))
        for y in (-120, 120):
            place("SM_S1_BridgePylon", kit.column(18, 2.0), (x, y, 0))
    # security towers at the field corners
    for k, (x, y) in enumerate([(fx0 - 20, -135), (fx0 - 20, 135), (fx1 + 40, -135), (fx1 + 40, 135)]):
        cyl(f"SM_S1_SecTower{k}", 3, 34, (x, y, 0), M("Graphite"), n=8)
        cyl(f"SM_S1_SecTowerCab{k}", 7, 6, (x, y, 34), M("Pearl"), n=8, bevel=0.3)
        lamp = cyl(f"ANIM_S1_SecLamp{k}", 1.6, 4, (x, y, 40), M("Cyan"), n=8)
        lamp.rotation_euler = (math.pi / 2, 0, 0)
        for f, rz in ((0, 0), (96, TAU)):
            lamp.rotation_euler = (math.pi / 2, 0, rz)
            key(lamp, "rotation_euler", f, None, "LINEAR")
    # robot emergence chambers at the far end (animated shutters)
    for li, y in enumerate(lanes):
        x = fx1 + 10
        box(f"SM_S1_Chamber{li+1}", (24, 30, 30), (x - 12, y, 0), M("Graphite"), bevel=1.0, z0=True)
        box(f"SM_S1_ChamberFrame{li+1}", (2, 24, 24), (x + 1, y, 0), M("Pearl"), bevel=0.4, z0=True)
        sh = box(f"ANIM_S1_ChamberShutter{li+1}", (1.4, 20, 20), (x + 2, y, 1), M("PearlPanel"), bevel=0.2, z0=True)
        for f, z in ((0, 1), (30, 1), (60, 21), (180, 21), (210, 1)):
            key(sh, "location", f, (x + 2, y, z))
        box(f"SM_S1_ChamberLight{li+1}", (0.4, 22, 0.8), (x + 2.2, y, 23), M("Emerald"), z0=True)
        mk("AISPAWN", "Sector1", f"Chamber{li+1}", (x - 4, y, 0.6), math.pi / 2, lane=li + 1)
    boundary("Sector1", "PlayArea", (cx, 0, 30), (L + 120, 300, 80), sector=1, name=SECTORS[0])
    mk("CAM", "Sector1", "Overview", (ox + 30, -150, 80), size=4)


def future_sector_gates():
    x1 = CONTAINMENT["x1"]
    wx = x1 + 60
    wall = kit.wall_panel(16, 24)
    for i in range(-9, 10):
        place("SM_Cont_SectorWall", wall, (wx, i * 16, 0), (0, 0, math.pi / 2))
    for k, (nm, col) in enumerate(zip(SECTORS[1:], SECTOR_COLORS[1:])):
        y = -120 + k * 60
        prism(f"SM_Sector{k+2}_GateFrame", [(-12, 0), (12, 0), (12, 26), (6, 32), (-6, 32), (-12, 26)], 8, (wx - 4, y, 0),
              M("Graphite"), bevel=0.4).rotation_euler = (math.pi / 2, 0, math.pi / 2)
        box(f"SM_Sector{k+2}_SealedDoor", (2, 18, 24), (wx - 6, y, 0), M("PearlPanel"), bevel=0.3, z0=True)
        box(f"SM_Sector{k+2}_Barrier", (0.3, 22, 28), (wx - 8, y, 0), M("Hologram" if k < 4 else "Violet"), z0=True)
        box(f"SM_Sector{k+2}_Light", (2.4, 18, 1.2), (wx - 6, y, 26), M(col), z0=True)
        text_mesh(f"SM_Sector{k+2}_Label", f"SECTOR {k+2}", 2.2, 0.2, 0.0, M(col), loc=(wx - 8.5, y, 33),
                  rot=(math.pi / 2, 0, -math.pi / 2))
        mk("DOOR", f"Sector{k+2}", "Entrance", (wx - 6, y, 0), -math.pi / 2, sector=k + 2, name=nm, locked=True)
        boundary(f"Sector{k+2}", "Reserved", (wx - 200, y, 30), (360, 56, 80), sector=k + 2, name=nm, reserved=True)


# ======================================================================= COMMANDER HQ DISTRICT
def hq_plot_origins():
    xs = [430, 590, 750, 910]
    return [(x, y) for y in (95, -95) for x in xs]


def hq_district():
    with In("NexusPrime/03_HQDistrict/Boulevard"):
        box("SM_HQ_Boulevard", (HQ["x1"] - HQ["x0"] - 20, 40, 0.4), ((HQ["x0"] + HQ["x1"]) / 2, 0, 0), M("FloorDark"), z0=True)
        for x in range(HQ["x0"] + 40, HQ["x1"], 40):
            place("SM_HQ_LightPost", kit.light_post(14), (x, 22, 0))
            place("SM_HQ_LightPost", kit.light_post(14), (x, -22, 0))
    for i, (x, y) in enumerate(hq_plot_origins()):
        rot = 0.0 if y < 0 else math.pi          # main entrance faces the boulevard
        with In(f"NexusPrime/03_HQDistrict/Plot{i+1}"):
            place(f"SM_HQ_Plot{i+1}_Pad", hq_pad_mesh(), (x, y, 0), (0, 0, rot))
            mk("HQPLOT", "HQDistrict", f"{i+1:02d}", (x, y, 0.5), rot, plot_size=[140, 140], template="HQ_Template_A")
            if i == 0:
                hq_template((x, y), rot)
            else:
                place(f"SM_HQ_Plot{i+1}_Unclaimed", kit.holo_display(14, 6), (x, y + (-50 if y > 0 else 50) * -1, 0.6),
                      (0, 0, rot))


def hq_pad_mesh():
    from .core import kit_mesh
    def b():
        return join_mesh("KIT_hqpad", [
            prism("pad", [(-70, -70), (70, -70), (70, 60), (60, 70), (-60, 70), (-70, 60)], 1.6, (0, 0, 0), M("Floor"), bevel=0.3),
            ring("ring", 18, 19, 1.8, (0, -46, 0), M("Emerald"), n=48),
            box("edge", (140, 1, 1.8), (0, -70, 0), M("Cyan"), z0=True)])
    return kit_mesh("hqpad", b)


HQ_MODULES = {
    # module: (local x, local y, footprint w, d, height, description)
    "CommandCore":    (0, 22, 44, 40, 34, "Main entrance, commander ID display, observation deck on roof"),
    "Barracks":       (-46, 30, 34, 50, 18, "AI barracks capsule pods"),
    "TrainingRoom":   (46, 30, 36, 46, 14, "Combat training room (open roof arena)"),
    "DefenseSim":     (-48, -28, 26, 26, 20, "Defense simulation dome"),
    "NeuralLab":      (48, -28, 28, 24, 16, "Neural intelligence laboratory (glass)"),
    "RepairBay":      (-22, -50, 22, 18, 12, "Repair and restoration facility"),
    "Armory":         (24, -52, 20, 16, 12, "Equipment armory vault"),
    "Deployment":     (0, -46, 36, 36, 2, "Squad deployment platform"),
}
HQ_EXPANSIONS = [(-60, 62), (60, 62), (0, 66)]


def hq_template(origin, rot):
    ox, oy = origin
    c, s = math.cos(rot), math.sin(rot)
    def P(x, y, z=0.0):
        return (ox + x * c - y * s, oy + x * s + y * c, z)
    R = lambda a=0.0: (0, 0, rot + a)
    wall = kit.wall_panel(16, 24)
    with In("NexusPrime/03_HQDistrict/HQ_Template_A"):
        # command core: chamfered mass, layered panels, glass band, roof deck
        cx, cy, w, d, h, _ = HQ_MODULES["CommandCore"]
        prism("SM_HQ_Core", [(-22, -20), (22, -20), (22, 14), (16, 20), (-16, 20), (-22, 14)], h, P(cx, cy), M("Pearl"), bevel=0.6
              ).rotation_euler = R()
        prism("SM_HQ_CoreBand", [(-22.4, -20.4), (22.4, -20.4), (22.4, 14), (16, 20.4), (-16, 20.4), (-22.4, 14)], 6, P(cx, cy, 16),
              M("Glass")).rotation_euler = R()
        prism("SM_HQ_CoreRoof", [(-24, -22), (24, -22), (24, 16), (18, 22), (-18, 22), (-24, 16)], 1.5, P(cx, cy, h), M("Graphite"),
              bevel=0.3).rotation_euler = R()
        for k in range(-1, 2):
            place("SM_HQ_RoofRail", kit.railing(16), P(cx + k * 16, cy - 21, h + 1.5), R())
        place("SM_HQ_StrategyTable", kit.platform_disc(5, 3, light="Cyan"), P(cx, cy, h + 4.5), R())
        cyl("SM_HQ_StrategyHolo", 4.5, 3, P(cx, cy, h + 4.6), M("Hologram"), n=32)
        mk("OBJECTIVE", "HQ", "StrategyTable", P(cx, cy, h + 5), rot, use="holographic strategy table")
        mk("OBS", "HQ", "CommanderDeck", P(cx, cy - 16, h + 1.6), rot)
        # entrance + animated doors + commander ID display
        box("SM_HQ_EntranceFrame", (16, 3, 18), P(cx, cy - 20.5), M("Graphite"), bevel=0.4, rot=R(), z0=True)
        for side in (-1, 1):
            leaf = box(f"ANIM_HQ_Door{'L' if side < 0 else 'R'}", (5.5, 1.2, 14), P(cx + side * 2.8, cy - 21.5), M("PearlPanel"),
                       bevel=0.2, rot=R(), z0=True)
            p0 = P(cx + side * 2.8, cy - 21.5); p1 = P(cx + side * 8.2, cy - 21.5)
            for f, p in ((1000, p0), (1060, p0), (1090, p1)):
                key(leaf, "location", f, p)
        place("SM_HQ_CommanderID", kit.holo_display(12, 4), P(cx, cy - 26, 0), R())
        text_mesh("SM_HQ_CommanderIDText", "COMMANDER", 1.4, 0.06, 0, M("Cyan"), loc=P(cx, cy - 26.3, 9.8),
                  rot=(math.pi / 2, 0, rot))
        mk("DOOR", "HQ", "Main", P(cx, cy - 21.5), rot, open_offset=[5.4, 0, 0])
        # barracks: long hall with capsule pods
        bx, by, bw, bd, bh, _ = HQ_MODULES["Barracks"]
        box("SM_HQ_Barracks", (bw, bd, bh), P(bx, by), M("PearlPanel"), bevel=0.8, rot=R(), z0=True)
        box("SM_HQ_BarracksRoof", (bw + 2, bd + 2, 1.2), P(bx, by, bh), M("Graphite"), bevel=0.3, rot=R(), z0=True)
        for k in range(5):
            pod = cyl(f"SM_HQ_Pod{k}", 2.6, 8, P(bx + bw / 2 + 0.5, by - 20 + k * 10, 1), M("Glass"), n=16)
            mk("ATTACH", "HQ", f"BarracksPod{k+1}", P(bx + bw / 2 + 0.5, by - 20 + k * 10, 1.2), rot, holds="captured_ai")
        # training room: low walls + rotating training machine
        tx, ty, tw, td, th, _ = HQ_MODULES["TrainingRoom"]
        ring("SM_HQ_TrainingWall", 16, 18, th, P(tx, ty), M("Graphite"), n=40)
        cyl("SM_HQ_TrainingFloor", 16, 0.4, P(tx, ty), M("FloorDark"), n=40)
        piv = empty("PIVOT_HQ_TrainingMachine", P(tx, ty, 0.4), R(), "SPHERE", 2)
        arm = box("ANIM_HQ_TrainingArm", (24, 1.4, 1.4), (0, 0, 4), M("Cyan"), bevel=0.2, z0=True)
        arm.parent = piv
        cyl("ANIM_HQ_TrainingHub", 2, 6, (0, 0, 0), M("Silver"), n=12).parent = piv
        for f, rz in ((1060, rot), (1168, rot + TAU)):
            piv.rotation_euler = (0, 0, rz); key(piv, "rotation_euler", f, None, "LINEAR")
        mk("ATTACH", "HQ", "TrainingSlot1", P(tx - 8, ty), rot, activity="combat_training")
        mk("ATTACH", "HQ", "TrainingSlot2", P(tx + 8, ty), rot, activity="combat_training")
        # defense simulation dome
        dx, dy, *_ = HQ_MODULES["DefenseSim"]
        loft_profile("SM_HQ_DefenseDome", [(13, 0), (13, 4), (11, 12), (7, 18), (0.5, 20)], n=40, loc=P(dx, dy), mat=M("Pearl"))
        ring("SM_HQ_DefenseDomeGlow", 12.9, 13.4, 0.8, P(dx, dy, 4), M("Violet"), n=40)
        # neural lab (glass box + consoles)
        nx, ny, nw, nd, nh, _ = HQ_MODULES["NeuralLab"]
        box("SM_HQ_NeuralLabGlass", (nw, nd, nh), P(nx, ny), M("Glass"), rot=R(), z0=True)
        box("SM_HQ_NeuralLabFrame", (nw + 1, nd + 1, 1.2), P(nx, ny, nh), M("Silver"), bevel=0.2, rot=R(), z0=True)
        place("SM_HQ_NeuralConsole", kit.lab_console(), P(nx, ny), R())
        # repair bay with robot arm, armory vault
        rx, ry, rw, rd, rh, _ = HQ_MODULES["RepairBay"]
        box("SM_HQ_RepairBay", (rw, rd, rh), P(rx, ry), M("Graphite"), bevel=0.6, rot=R(), z0=True)
        box("SM_HQ_RepairBayOpening", (rw - 4, 0.4, rh - 3), P(rx, ry - rd / 2 - 0.1), M("Cyan"), rot=R(), z0=True)
        ax, ay, aw, ad, ah, _ = HQ_MODULES["Armory"]
        prism("SM_HQ_Armory", [(-10, -8), (10, -8), (10, 5), (7, 8), (-7, 8), (-10, 5)], ah, P(ax, ay), M("GraphiteDark"),
              bevel=0.4).rotation_euler = R()
        cyl("SM_HQ_ArmoryVaultDoor", 4, 1, P(ax, ay - 8.3, 2), M("Gold"), n=24, rot=(math.pi / 2, 0, rot))
        # deployment platform
        px, py, *_ = HQ_MODULES["Deployment"]
        place("SM_HQ_DeployPad", kit.platform_disc(16, 2, light="Emerald"), P(px, py, 2), R())
        for k in range(4):
            mk("SQUAD", "HQ", f"Deploy{k+1}", P(px - 9 + k * 6, py, 2.2), rot)
        # future expansion slots
        for k, (ex, ey) in enumerate(HQ_EXPANSIONS):
            box(f"SM_HQ_ExpansionOutline{k+1}", (24, 18, 0.3), P(ex, ey, 1.6), M("Hologram"), rot=R(), z0=True)
            mk("HQSLOT", "HQ", f"Expansion{k+1}", P(ex, ey, 1.7), rot, slot_size=[24, 18])
        mk("CAM", "HQ", "HeroShot", P(60, -110, 30), rot)


# ======================================================================= OTHER DISTRICT FOUNDATIONS
def districts():
    col = kit.column(24)
    # NEURAL ACADEMY - arena colosseum, reflex tunnel, mech platform, training domes
    c = Vector(dpos("Academy"))
    with In("NexusPrime/04_NeuralAcademy"):
        ring("SM_Academy_ArenaWall", 52, 60, 14, c, M("Pearl"), n=64)
        ring("SM_Academy_ArenaTier", 60, 74, 8, c, M("PearlPanel"), n=64)
        ring("SM_Academy_ArenaGlow", 51.6, 52.4, 1, c + Vector((0, 0, 12)), M("Violet"), n=64)
        cyl("SM_Academy_ArenaFloor", 52, 0.4, c, M("FloorDark"), n=64)
        for k in range(6):
            a = TAU * k / 6
            h = cyl(f"ANIM_Academy_HoloOpponent{k}", 2, 7, c + Vector(polar(28, a)), M("Hologram"), n=12)
            for f, zz in ((0, 0), (24, 2), (48, 0)):
                key(h, "location", f, tuple(c + Vector(polar(28, a, zz))))
            mk("ATTACH", "Academy", f"Opponent{k+1}", tuple(c + Vector(polar(28, a, 0.5))), a)
        tun = loft_profile("SM_Academy_ReflexTunnel", [(10, 0), (10, 90)], n=24, loc=tuple(c + Vector((80, -60, 10))),
                           mat=M("Glass"), a0=0, a1=math.pi)
        tun.rotation_euler = (0, math.pi / 2, math.radians(30))
        place("SM_Academy_MechPlatform", kit.platform_disc(18, 4, light="Gold"), tuple(c + Vector((-85, 40, 4))))
        for k, off in enumerate([(-60, -80), (40, 85)]):
            loft_profile(f"SM_Academy_ShieldDome{k}", [(16, 0), (16, 3), (12, 12), (0.5, 17)], n=40, loc=tuple(c + Vector((*off, 0))),
                         mat=M("Hologram"))
            ring(f"SM_Academy_ShieldDomeBase{k}", 16, 18, 3, tuple(c + Vector((*off, 0))), M("Graphite"), n=40)
        mk("CAM", "Academy", "Overview", tuple(c + Vector((0, -150, 70))))
    # TECHNOLOGY ARSENAL - showroom hall with pedestals + vault cylinder + range
    c = Vector(dpos("Arsenal"))
    with In("NexusPrime/05_Arsenal"):
        prism("SM_Arsenal_Hall", [(-50, -20), (50, -20), (56, 0), (50, 20), (-50, 20), (-56, 0)], 22, tuple(c + Vector((0, 20, 0))),
              M("Pearl"), bevel=0.6)
        box("SM_Arsenal_Glass", (100, 1, 14), tuple(c + Vector((0, -0.6, 4))), M("Glass"), z0=True)
        box("SM_Arsenal_Canopy", (120, 30, 1.6), tuple(c + Vector((0, -6, 22))), M("Graphite"), bevel=0.4, z0=True)
        text_mesh("SM_Arsenal_Title", "TECHNOLOGY ARSENAL", 3, 0.3, 0.03, M("Gold"), loc=tuple(c + Vector((0, -21.5, 23.8))))
        for k in range(5):
            p = c + Vector((-40 + k * 20, -30, 0))
            ped = cyl(f"SM_Arsenal_Pedestal{k}", 3.4, 3, tuple(p), M("Graphite"), n=12, bevel=0.2)
            top = cyl(f"ANIM_Arsenal_PedestalTop{k}", 3, 0.6, tuple(p + Vector((0, 0, 3))), M("Cyan"), n=12)
            spin(top, "Z", 0.1, 0, 240)
            mk("WEAPON", "Arsenal", f"Display{k+1}", tuple(p + Vector((0, 0, 4))), 0.0)
            mk("CAM", "Arsenal", f"Inspect{k+1}", tuple(p + Vector((6, -10, 6))), 0.0, target="WEAPON_Display")
        loft_profile("SM_Arsenal_Vault", [(16, 0), (16, 26), (12, 30), (0.5, 30)], n=32, loc=tuple(c + Vector((72, 30, 0))),
                     mat=M("GraphiteDark"))
        ring("SM_Arsenal_VaultGlow", 15.8, 16.4, 1, tuple(c + Vector((72, 30, 20))), M("Gold"), n=32)
        box("SM_Arsenal_TestRange", (14, 60, 0.4), tuple(c + Vector((-75, -20, 0))), M("FloorDark"), z0=True)
        mk("OBJECTIVE", "Arsenal", "WeaponTestRange", tuple(c + Vector((-75, -48, 0.5))))
    # EVOLUTION SANCTUARY - central chamber with suspended rotating rings, cylinders, arms
    c = Vector(dpos("Evolution"))
    with In("NexusPrime/06_EvolutionSanctuary"):
        ring("SM_Evo_ChamberWall", 46, 50, 40, tuple(c), M("Pearl"), n=64)
        for k in range(8):
            a = TAU * k / 8 + TAU / 16
            box(f"SM_Evo_Window{k}", (14, 5, 26), tuple(c + Vector(polar(48, a, 8))), M("Glass"), rot=(0, 0, a + math.pi / 2), z0=True)
        loft_profile("SM_Evo_Roof", [(52, 40), (40, 46), (18, 50), (16, 54)], n=64, loc=tuple(c), mat=M("Graphite"))
        lift = cyl("ANIM_Evo_Platform", 10, 2, tuple(c), M("Emerald"), n=48)
        for f, zz in ((1200, 0), (1260, 0), (1300, 12), (1392, 12)):
            key(lift, "location", f, tuple(c + Vector((0, 0, zz))))
        for k, (R, tilt, sp) in enumerate([(22, 15, 0.15), (28, -20, -0.1), (34, 0, 0.06)]):
            piv = empty(f"PIVOT_Evo_Ring{k+1}", tuple(c + Vector((0, 0, 24))), (math.radians(tilt), 0, 0), "SPHERE", 3)
            r = torus(f"ANIM_Evo_Ring{k+1}", R, 1.1, mat=M("Silver" if k == 2 else "Violet"), n=96, m=10)
            r.parent = piv
            spin(r, "Z", sp, 0, 240)
        for k in range(4):
            a = TAU * k / 4
            cyl(f"SM_Evo_Cylinder{k}", 5, 18, tuple(c + Vector(polar(36, a))), M("Glass"), n=24)
            cyl(f"SM_Evo_CylinderCore{k}", 2, 16, tuple(c + Vector(polar(36, a, 1))), M("Emerald"), n=12)
            piv = empty(f"PIVOT_Evo_Arm{k}", tuple(c + Vector(polar(30, a + TAU / 8, 0))), (0, 0, a + TAU / 8 + math.pi), "SPHERE", 2)
            a1 = box(f"ANIM_Evo_Arm{k}", (1.6, 1.6, 16), (0, 0, 0), M("Pearl"), bevel=0.3, z0=True)
            a1.parent = piv
            for f, tilt in ((1200, 0.1), (1300, 0.9), (1392, 0.9)):
                a1.rotation_euler = (tilt, 0, 0); key(a1, "rotation_euler", f)
        mk("ATTACH", "Evolution", "TransformationPoint", tuple(c + Vector((0, 0, 20))), 0.0)
        for k, off in enumerate([(0, -90, 18), (70, -60, 40), (0, -20, 8)]):
            mk("CAM", "Evolution", f"Cine{k+1}", tuple(c + Vector(off)), 0.0)
    # AI ARCHIVE - grand dome + six category wings
    c = Vector(dpos("Archive"))
    with In("NexusPrime/07_Archive"):
        loft_profile("SM_Archive_Dome", [(48, 0), (48, 14), (44, 30), (32, 48), (16, 58), (0.5, 61)], n=64, loc=tuple(c),
                     mat=M("Pearl"))
        ring("SM_Archive_DomeBand", 47.6, 48.6, 2, tuple(c + Vector((0, 0, 13))), M("Cyan"), n=64)
        cats = ["Conversational", "Creative", "Scientific", "Programming", "Autonomous", "Quantum"]
        catcol = ["Cyan", "Violet", "Emerald", "CyanSoft", "Gold", "Violet"]
        for k, (nm, cc) in enumerate(zip(cats, catcol)):
            a = TAU * k / 6
            p = c + Vector(polar(70, a))
            w = box(f"SM_Archive_Wing_{nm}", (30, 26, 16), tuple(p), M("PearlPanel"), bevel=0.8, rot=(0, 0, a), z0=True)
            box(f"SM_Archive_WingBand_{nm}", (31, 27, 1), tuple(p + Vector((0, 0, 12))), M(cc), rot=(0, 0, a), z0=True)
            for j in range(3):
                q = p + Vector(polar(8, a + math.pi / 2, 0)) * (j - 1)
                mk("DISPLAY", "Archive", f"{nm}_{j+1}", tuple(q + Vector((0, 0, 1))), a, category=nm)
        for k in range(10):
            a = TAU * k / 10
            cyl(f"SM_Archive_Pedestal{k}", 2.4, 2, tuple(c + Vector(polar(30, a))), M("Graphite"), n=12)
            mk("DISPLAY", "Archive", f"Hall{k+1}", tuple(c + Vector(polar(30, a, 2.2))), a + math.pi, category="featured")
        cyl("SM_Archive_LegendaryVault", 8, 10, tuple(c), M("Gold"), n=24)
        mk("DISPLAY", "Archive", "LegendaryCore", tuple(c + Vector((0, 0, 10.5))), 0.0, category="legendary")
    # CENTRAL COMMAND CENTER - tall tower crowned by the multiverse map
    c = Vector(dpos("Command"))
    with In("NexusPrime/09_CommandCenter"):
        place("SM_Command_Tower", kit.tower(77, 150, 50), tuple(c + Vector((0, 30, 0))))
        prism("SM_Command_Briefing", [(-40, -20), (40, -20), (46, 0), (40, 20), (-40, 20), (-46, 0)], 16, tuple(c + Vector((0, -40, 0))),
              M("PearlPanel"), bevel=0.6)
        place("SM_Command_MapPlinth", kit.platform_disc(18, 6, light="Violet"), tuple(c + Vector((0, -40, 22))))
        globe = loft_profile("ANIM_Command_MultiverseMap", [(0.1, -14), (10, -10), (14, 0), (10, 10), (0.1, 14)], n=32,
                             loc=tuple(c + Vector((0, -40, 40))), mat=M("Hologram"))
        spin(globe, "Z", 0.05, 0, 240)
        for k in range(12):
            a = TAU * k / 12
            box(f"SM_Command_WorldNode{k+1}", (2, 2, 2), tuple(c + Vector(polar(17, a, 40))), M("Violet" if k else "Emerald"), bevel=0.3)
            mk("OBJECTIVE", "Command", f"WorldNode{k+1:02d}", tuple(c + Vector(polar(17, a, 40))), a, world_index=k + 1)
        for k in range(4):
            place("SM_Command_Station", kit.lab_console(), tuple(c + Vector((-30 + k * 20, -66, 0))), (0, 0, math.pi))
            mk("EVENT", "Command", f"CampaignStation{k+1}", tuple(c + Vector((-30 + k * 20, -70, 0))), math.pi)
        mk("CAM", "Command", "Briefing", tuple(c + Vector((0, -110, 30))))


# ======================================================================= SKYLINE / ATMOSPHERE
def skyline():
    rnd = random.Random(99)
    with In("NexusPrime/10_Skyline"):
        for k in range(46):
            a = rnd.uniform(0, TAU)
            d = rnd.uniform(1350, 2600)
            h = rnd.uniform(160, 520)
            w = rnd.uniform(40, 110)
            me = kit.tower(1000 + k % 12, round(h, -1), round(w, -1), lod=1)
            place("SM_Skyline_Tower", me, polar(d, a, -60), (0, 0, rnd.uniform(0, TAU)))
        for k in range(10):
            a = TAU * k / 10 + 0.2
            p = polar(rnd.uniform(1200, 1700), a, rnd.uniform(60, 220))
            place("SM_Skyline_FloatPlatform", kit.platform_disc(round(rnd.uniform(50, 90), -1), 10), p)
            cyl(f"SM_Skyline_EnergyTower{k}", 6, 380, polar(rnd.uniform(1800, 2400), a + 0.3, -60), M("Graphite"), n=8, r2=3)
            torus(f"SM_Skyline_EnergyTowerRing{k}", 14, 1.5, polar(rnd.uniform(1800, 2400), a + 0.3, 300), M("Cyan"), n=24, m=6)
        # animated transport vehicles on circular sky-lanes
        for lane, (R, z, n, sp) in enumerate([(900, 140, 6, 0.012), (1150, 220, 8, -0.009), (760, 90, 5, 0.016)]):
            piv = empty(f"PIVOT_SkyLane{lane+1}", (0, 0, z), (0, 0, 0), "CIRCLE", R)
            for k in range(n):
                a = TAU * k / n
                v = vehicle_mesh()
                car = place(f"ANIM_SkyVehicle_L{lane+1}_{k+1}", v, polar(R, a), (0, 0, a))
                car.parent = piv
            spin(piv, "Z", sp, 0, 240)


def vehicle_mesh():
    from .core import kit_mesh
    def b():
        return join_mesh("KIT_vehicle", [
            prism("hull", [(-3, -9), (3, -9), (4, 4), (2, 9), (-2, 9), (-4, 4)], 3, (0, 0, -1.5), M("Pearl"), bevel=0.4),
            box("canopy", (4, 6, 1.4), (0, 3, 1.5), M("Glass"), bevel=0.4, z0=True),
            box("glow", (6, 1, 0.6), (0, -9.2, -0.5), M("Cyan"), z0=True)])
    return kit_mesh("vehicle", b)

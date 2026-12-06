"""World 2 - THE FORGOTTEN NETWORK (first hostile dimension).

Layout (studs, +Y north):
    Rogue Titan Arena            (0, 900)
    Abandoned Industrial District (0, 150..560)      Corrupted Reactor Facility (480, 380)
    Resource Outpost (-470, 330)
    Dimensional Arrival Zone      (0, 0)
"""
import math
import random
import bpy
from mathutils import Vector
from .core import (In, box, cyl, ring, torus, prism, loft_profile, place, empty, key, spin, polar, TAU, join_mesh,
                   kit_mesh)
from .materials import M, srgb
from . import kit
from .markers import mk, boundary
from .text3d import text_mesh

ARENA = Vector((0, 900, 0))
REACTOR = Vector((480, 380, 0))
OUTPOST = Vector((-470, 330, 0))


def rubble_mesh(seed, s=6):
    rnd = random.Random(seed)
    def b():
        parts = []
        for k in range(5):
            p = box("r", (rnd.uniform(1, s), rnd.uniform(1, s), rnd.uniform(0.6, s * 0.5)),
                    (rnd.uniform(-s, s) * 0.5, rnd.uniform(-s, s) * 0.5, 0), M(rnd.choice(["Debris", "DarkMetal", "RustBronze"])),
                    bevel=0.1, z0=True)
            p.rotation_euler = (rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), rnd.uniform(0, TAU))
            parts.append(p)
        return join_mesh(f"KIT_rubble{seed}", parts)
    return kit_mesh(f"rubble{seed}", b)


def ground():
    rnd = random.Random(21)
    with In("ForgottenNetwork/00_Terrain"):
        # cracked tectonic plates at slightly different heights
        for gx in range(-8, 9):
            for gy in range(-3, 14):
                x, y = gx * 80, gy * 80
                if (Vector((x, y, 0)) - ARENA).length < 150:
                    continue
                dz = rnd.uniform(-1.6, 0.4)
                tilt = (rnd.uniform(-0.012, 0.012), rnd.uniform(-0.012, 0.012), rnd.uniform(-0.05, 0.05))
                me = kit_mesh("plate", lambda: join_mesh("KIT_plate", [box("p", (78, 78, 8), (0, 0, -8), M("Concrete"), bevel=0.8, z0=True)]))
                place("SM_FN_GroundPlate", me, (x, y, dz), tilt)
        box("SM_FN_Abyss", (6000, 6000, 1), (0, 400, -120), M("GraphiteDark"), z0=True)
        for k in range(120):
            place("SM_FN_Rubble", rubble_mesh(k % 8), (rnd.uniform(-600, 600), rnd.uniform(-200, 1050), 0),
                  (0, 0, rnd.uniform(0, TAU)), (s := rnd.uniform(0.8, 2.2), s, s))
        # floating corrupted structures + skyline of ruined towers
        for k in range(28):
            a = rnd.uniform(0, TAU); d = rnd.uniform(900, 1900)
            t = place("SM_FN_RuinTower", kit.tower(300 + k % 9, round(rnd.uniform(140, 380), -1), round(rnd.uniform(40, 90), -1),
                                                    theme="ruin", lod=1),
                      Vector(polar(d, a, -80)) + Vector((0, 400, 0)), (rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), a))
        for k in range(14):
            p = Vector((rnd.uniform(-900, 900), rnd.uniform(-300, 1400), rnd.uniform(90, 300)))
            if abs(p.x) < 250 and -100 < p.y < 1000:
                p.x += 500 * (1 if p.x >= 0 else -1)
            ob = place("SM_FN_FloatingDebris", rubble_mesh(k % 8, 14), p, (rnd.uniform(0, 1), rnd.uniform(0, 1), 0), (3, 3, 3))
            for f, dz in ((0, 0), (120, 6), (240, 0)):
                key(ob, "location", f, (p.x, p.y, p.z + dz))
        # energy storm: frozen lightning bolts (Blender preview); Roblox: Beam + flashing Neon
        for k in range(10):
            p = Vector((rnd.uniform(-1200, 1200), rnd.uniform(200, 1800), 260))
            pts = [p]
            for j in range(6):
                pts.append(pts[-1] + Vector((rnd.uniform(-25, 25), rnd.uniform(-25, 25), -rnd.uniform(20, 45))))
            for j in range(6):
                a, b2 = pts[j], pts[j + 1]
                seg = cyl(f"FX_FN_Lightning{k}", 0.8, (b2 - a).length, tuple(a), M("Corrupt"), n=4)
                seg.rotation_euler = (b2 - a).to_track_quat("Z", "Y").to_euler()


def arrival_zone():
    with In("ForgottenNetwork/01_ArrivalZone"):
        place("SM_FN_Arrival_Platform", kit.platform_disc(70, 8, theme="ruin", light="Corrupt"), (0, 0, 6))
        # broken receiver gate: ring arcs with missing segments, tilted
        for k, (a0, a1) in enumerate([(0.2, 1.9), (2.3, 3.6), (4.1, 5.6)]):
            r = ring(f"SM_FN_Arrival_BrokenRing{k}", 44, 52, 8, (0, 40, 52), M("DarkMetal"), n=96, a0=a0, a1=a1, z0=False)
            r.rotation_euler = (math.pi / 2, 0.08 * k, 0)
        ring("SM_FN_Arrival_RingGlow", 43.4, 44, 3, (0, 39, 52), M("Corrupt"), n=96, a0=0.4, a1=1.6, z0=False).rotation_euler = (math.pi / 2, 0, 0)
        for side in (-1, 1):
            pl = prism(f"SM_FN_Arrival_Pylon{side}", [(side * 50, 0), (side * 74, 0), (side * 66, 70), (side * 56, 92)][:: side],
                       16, (0, 48, 6), M("RustBronze"), bevel=0.6)
            pl.rotation_euler = (math.pi / 2, 0, 0)
        # dead equipment, broken holo, abandoned turrets, warning lights
        place("SM_FN_Arrival_DeadConsole", kit.lab_console("ruin"), (-24, -30, 6), (0, 0.15, 0.4))
        place("SM_FN_Arrival_BrokenHolo", kit.holo_display(10, 5, "ruin"), (26, -26, 6), (0.12, 0, -0.5))
        for k, a in enumerate([2.4, 3.9, 5.5, 0.8]):
            p = polar(60, a, 6)
            cyl(f"SM_FN_Arrival_TurretBase{k}", 3.2, 4, p, M("DarkMetal"), n=8)
            tb = box(f"SM_FN_Arrival_TurretBarrel{k}", (1.2, 9, 1.2), (p[0], p[1], p[2] + 5), M("RustBronze"), bevel=0.2)
            tb.rotation_euler = (0.3, 0, a)
            cyl(f"SM_FN_Arrival_WarnLamp{k}", 0.8, 1.2, (p[0], p[1], p[2] + 4), M("WarnRed"), n=8)
        for k in range(5):
            mk("SQUAD", "Arrival", f"Arrive{k+1}", (-20 + k * 10, 20, 6.4), math.pi / 2 - math.pi / 2)
        mk("SPAWN", "Arrival", "Squad", (0, 22, 6.4), 0.0)
        mk("CAM", "Arrival", "FirstView", (0, -40, 30), 0.0)
        mk("CHECKPOINT", "Arrival", "01", (0, 0, 6.4), 0.0)
        # ramp down to the ground
        place("SM_FN_Arrival_Ramp", kit.stair(30, 6, 24), (0, 82, 0), (0, 0, math.pi))
        place("SM_FN_Arrival_Ramp", kit.stair(30, 6, 24), (0, -82, 0), (0, 0, 0))


def industrial_district():
    rnd = random.Random(31)
    wall = kit.wall_panel(16, 24, "ruin")
    col = kit.column(24, theme="ruin")
    with In("ForgottenNetwork/02_IndustrialDistrict"):
        factories = [(-120, 220, 90, 70), (110, 240, 80, 90), (-110, 430, 100, 80), (120, 470, 90, 70)]
        for i, (fx, fy, fw, fd) in enumerate(factories):
            # destroyed robotics factory: wall panels with gaps, broken roof beams, inner machinery
            for side in range(4):
                n = int((fw if side % 2 == 0 else fd) // 16)
                for k in range(n):
                    if rnd.random() < 0.28:
                        place("SM_FN_Ind_Rubble", rubble_mesh(rnd.randint(0, 7)), (fx, fy, 0))
                        continue
                    t = -((fw if side % 2 == 0 else fd) / 2) + 8 + k * 16
                    if side == 0:   p, r = (fx + t, fy - fd / 2, 0), 0
                    elif side == 2: p, r = (fx + t, fy + fd / 2, 0), math.pi
                    elif side == 1: p, r = (fx + fw / 2, fy + t, 0), math.pi / 2
                    else:           p, r = (fx - fw / 2, fy + t, 0), -math.pi / 2
                    sc = 1.0 if rnd.random() > 0.3 else rnd.uniform(0.45, 0.8)
                    place(f"SM_FN_Ind_F{i}_Wall", wall, p, (rnd.uniform(-0.03, 0.03), 0, r), (1, 1, sc))
            for k in range(int(fw // 20)):
                if rnd.random() < 0.6:
                    b = box(f"SM_FN_Ind_F{i}_RoofBeam", (2, fd, 2.4), (fx - fw / 2 + 10 + k * 20, fy, 24), M("RustBronze"), bevel=0.2)
                    b.rotation_euler = (rnd.uniform(-0.15, 0.15), rnd.uniform(-0.2, 0.2), 0)
            place(f"SM_FN_Ind_F{i}_Generator", kit.generator("ruin"), (fx, fy, 0), (0, 0, rnd.uniform(0, TAU)))
            # production line inside
            box(f"SM_FN_Ind_F{i}_ProdLine", (fw * 0.7, 6, 3), (fx, fy + fd * 0.25, 0), M("DarkMetal"), bevel=0.3, z0=True)
            for k in range(4):
                arm = box(f"SM_FN_Ind_F{i}_DeadArm{k}", (1.2, 1.2, 10), (fx - fw * 0.3 + k * fw * 0.2, fy + fd * 0.25 + 4, 3),
                          M("RustBronze"), bevel=0.2, z0=True)
                arm.rotation_euler = (rnd.uniform(0.3, 1.2), 0, rnd.uniform(-0.5, 0.5))
            mk("ENCOUNTER", "Industrial", f"Factory{i+1}", (fx, fy, 0.5), 0.0, radius=max(fw, fd) / 2, waves=2 + i)
            for k in range(3):
                mk("ENEMY", "Industrial", f"F{i+1}_{k+1}", (fx + rnd.uniform(-fw / 3, fw / 3), fy + rnd.uniform(-fd / 3, fd / 3), 0.5), 0.0)
            mk("LOOT", "Industrial", f"Factory{i+1}", (fx + fw * 0.35, fy - fd * 0.3, 0.5), 0.0)
        # elevated walkways (z=22) linking the factories + machinery corridor
        for k, (a, b2) in enumerate([((-120, 260), (110, 260)), ((-110, 400), (120, 430)), ((0, 260), (0, 430))]):
            a, b2 = Vector((*a, 22)), Vector((*b2, 22))
            d = b2 - a
            ob = place(f"SM_FN_Ind_Walkway{k}", kit.bridge(round(d.length / 8) * 8, 10, "ruin"), (a + b2) / 2,
                       (0, 0, math.atan2(d.y, d.x) - math.pi / 2))
            for t in (0.2, 0.5, 0.8):
                place("SM_FN_Ind_WalkwayColumn", col, tuple(a + d * t - Vector((0, 0, 22))))
        cmesh = kit.conduit(32, 1.2, "ruin")
        for k in range(10):
            place("SM_FN_Ind_CorridorPipe", cmesh, (-12 if k % 2 else 12, 300 + k * 16, 6 + (k % 3) * 4), (0, 0, math.pi / 2))
        # broken containment chambers
        for k in range(5):
            p = Vector((rnd.uniform(-40, 40), 330 + k * 22, 0))
            ring(f"SM_FN_Ind_BrokenChamber{k}", 4, 4.6, 10, tuple(p), M("Glass"), n=24, a0=0, a1=rnd.uniform(3.2, 5.6))
            cyl(f"SM_FN_Ind_ChamberBase{k}", 5, 1.2, tuple(p), M("DarkMetal"), n=24)
            cyl(f"SM_FN_Ind_ChamberGlow{k}", 2, 0.3, tuple(p + Vector((0, 0, 1.2))), M("Corrupt"), n=16)
        # defensive barricades
        for k in range(8):
            prism(f"SM_FN_Ind_Barricade{k}", [(-6, -1.5), (6, -1.5), (5, 1.5), (-5, 1.5)], 5,
                  (rnd.uniform(-60, 60), 160 + k * 50, 0), M("DarkMetal"), bevel=0.3).rotation_euler = (0, 0, rnd.uniform(-0.6, 0.6))
        # hidden exploration path (side catwalk) + environmental clues
        place("SM_FN_Ind_HiddenCatwalk", kit.bridge(160, 6, "ruin"), (-205, 350, 12))
        for k, p in enumerate([(-205, 290, 12), (-205, 410, 12), (60, 520, 0), (-40, 180, 0)]):
            mk("LOOT" if k < 2 else "OBJECTIVE", "Industrial", f"Clue{k+1}", p, 0.0, clue="environmental_clue")
        boundary("Industrial", "Zone", (0, 360, 40), (440, 460, 100), streaming="ForgottenNetwork_Industrial")


def reactor_facility():
    c = REACTOR
    wall = kit.wall_panel(16, 24, "ruin")
    with In("ForgottenNetwork/03_ReactorFacility"):
        rooms = {"Entry": (0, -150, 60, 50), "Security": (-70, -60, 50, 50), "Pumps": (70, -60, 50, 50),
                 "Reactor": (0, 40, 90, 90), "Archive": (-80, 110, 40, 40), "Core": (0, 160, 50, 40)}
        for nm, (rx, ry, rw, rd) in rooms.items():
            p = c + Vector((rx, ry, 0))
            box(f"SM_FN_RF_{nm}_Floor", (rw, rd, 1), tuple(p), M("DarkMetal"), bevel=0.2, z0=True)
            for side, (dx, dy, r, L) in enumerate([(0, -rd / 2, 0, rw), (0, rd / 2, math.pi, rw), (rw / 2, 0, math.pi / 2, rd),
                                                   (-rw / 2, 0, -math.pi / 2, rd)]):
                n = int(L // 16)
                for k in range(n):
                    t = -L / 2 + 8 + k * 16
                    if k == n // 2:       # doorway in the middle of each wall
                        continue
                    off = Vector((t, 0, 0)) if side < 2 else Vector((0, t, 0))
                    place(f"SM_FN_RF_{nm}_Wall", wall, tuple(p + Vector((dx, dy, 0)) + off), (0, 0, r))
            mk("CHECKPOINT" if nm in ("Entry", "Reactor") else "ENCOUNTER", "ReactorFacility", nm, tuple(p + Vector((0, 0, 1.2))), 0.0)
        # security doors (animated) between rooms
        doors = [(0, -125), (-45, -60), (45, -60), (0, -5), (-40, 110), (0, 140)]
        for k, (dx, dy) in enumerate(doors):
            p = c + Vector((dx, dy, 1))
            frame = box(f"SM_FN_RF_DoorFrame{k}", (14, 3, 18), tuple(p), M("RustBronze"), bevel=0.3, z0=True)
            leaf = box(f"ANIM_FN_RF_Door{k}", (10, 1.2, 14), tuple(p), M("DarkMetal"), bevel=0.2, z0=True)
            for f, dz in ((0, 0), (40, 0), (60, 14), (120, 14), (140, 0)):
                key(leaf, "location", f, tuple(p + Vector((0, 0, dz))))
            box(f"SM_FN_RF_DoorLight{k}", (10, 0.4, 0.6), tuple(p + Vector((0, -1.8, 15))), M("WarnRed"), z0=True)
            mk("DOOR", "ReactorFacility", f"Security{k+1}", tuple(p), 0.0, locked=k in (3, 5), opens_with="objective")
        # reactor room: corrupted core, hazard ring, mechanical platforms (animated)
        rp = c + Vector((0, 40, 0))
        cyl("SM_FN_RF_ReactorCore", 10, 30, tuple(rp), M("Corrupt"), n=24)
        ring("SM_FN_RF_ReactorCage", 12, 13, 32, tuple(rp), M("RustBronze"), n=12)
        ring("SM_FN_RF_HazardRing", 18, 26, 0.4, tuple(rp + Vector((0, 0, 1))), M("WarnRed"), n=48)
        for k in range(3):
            plat = box(f"ANIM_FN_RF_Platform{k}", (10, 10, 1.4), tuple(rp + Vector(polar(34, TAU * k / 3, 2))), M("DarkMetal"), bevel=0.2)
            for f, dz in ((0, 2), (60, 10), (120, 2)):
                key(plat, "location", (f + k * 20), tuple(rp + Vector(polar(34, TAU * k / 3, dz))))
            mk("PUZZLE", "ReactorFacility", f"PlatformSwitch{k+1}", tuple(rp + Vector(polar(40, TAU * k / 3, 1.5))), 0.0)
        for k in range(4):
            mk("ENEMY", "ReactorFacility", f"Emergence{k+1}", tuple(rp + Vector(polar(30, TAU * k / 4 + 0.4, 1.2))), 0.0,
               role="corrupted_ai_emergence")
        mk("OBJECTIVE", "ReactorFacility", "HiddenTerminal", tuple(c + Vector((-90, 120, 1.2))), 0.0)
        mk("OBJECTIVE", "ReactorFacility", "ShutDownCore", tuple(rp + Vector((0, -20, 1.2))), 0.0)
        mk("LOOT", "ReactorFacility", "CoreVault", tuple(c + Vector((0, 170, 1.2))), 0.0)
        boundary("ReactorFacility", "Zone", tuple(c + Vector((0, 10, 30))), (240, 380, 80), streaming="ForgottenNetwork_Reactor")


def titan_arena():
    c = ARENA
    with In("ForgottenNetwork/04_RogueTitanArena/Static"):
        place("SM_FN_Arena_Platform", kit.platform_disc(120, 14, theme="ruin", light="Corrupt"), tuple(c + Vector((0, 0, 2))))
        ring("SM_FN_Arena_InnerRing", 40, 44, 0.6, tuple(c + Vector((0, 0, 2))), M("WarnRed"), n=96)
        ring("SM_FN_Arena_CombatRing", 86, 88, 0.6, tuple(c + Vector((0, 0, 2))), M("Ember"), n=96)
        # boundary walls (high ring segments) with a gap for the colossal doors (north)
        for k in range(10):
            a0 = math.radians(100) + k * math.radians(34)
            ring(f"SM_FN_Arena_BoundaryWall{k}", 128, 138, 46, tuple(c), M("DarkMetal"), n=96, a0=a0, a1=a0 + math.radians(30))
            box(f"SM_FN_Arena_Buttress{k}", (14, 22, 60), tuple(c + Vector(polar(140, a0 - math.radians(2)))), M("RustBronze"),
                bevel=0.8, rot=(0, 0, a0), z0=True)
        # corrupted energy pillars
        for k in range(8):
            a = TAU * k / 8 + TAU / 16
            p = c + Vector(polar(100, a, 2))
            cyl(f"SM_FN_Arena_Pillar{k}", 5, 52, tuple(p), M("DarkMetal"), n=8, bevel=0.3)
            cyl(f"SM_FN_Arena_PillarCore{k}", 2.2, 44, tuple(p + Vector((0, 0, 4))), M("Corrupt"), n=8)
            torus(f"SM_FN_Arena_PillarRing{k}", 6, 0.8, tuple(p + Vector((0, 0, 50))), M("Ember"), n=24, m=6)
        # elevated mechanical structures (gantries) for reinforcement drops
        for k, a in enumerate((math.radians(200), math.radians(340))):
            p = c + Vector(polar(110, a, 0))
            for s in (-1, 1):
                cyl(f"SM_FN_Arena_GantryLeg{k}{s}", 3, 40, tuple(p + Vector(polar(16, a + math.pi / 2)) * 1 * s - Vector(polar(16, a + math.pi / 2)) * 0
                                                                + Vector(polar(16 * s, a + math.pi / 2))), M("RustBronze"), n=8)
            box(f"SM_FN_Arena_GantryDeck{k}", (36, 12, 3), tuple(p + Vector((0, 0, 40))), M("DarkMetal"), bevel=0.3, rot=(0, 0, a + math.pi / 2), z0=True)
            mk("ENEMY", "TitanArena", f"Reinforcement{k+1}", tuple(p + Vector((0, 0, 43.5))), a + math.pi)
        # massive central reactor (corrupted)
        loft_profile("SM_FN_Arena_ReactorBase", [(30, 2), (30, 8), (22, 14), (16, 16)], n=48, loc=tuple(c), mat=M("RustBronze"))
        core = cyl("ANIM_FN_Arena_ReactorCore", 10, 70, tuple(c + Vector((0, 0, 16))), M("Corrupt"), n=24)
        for k in range(6):
            a = TAU * k / 6
            prism(f"SM_FN_Arena_ReactorRib{k}", [(-2, 0), (2, 0), (1, 80), (-1, 80)], 3, tuple(c + Vector(polar(18, a, 8))),
                  M("DarkMetal")).rotation_euler = (math.pi / 2, -0.12, a + math.pi / 2)
        # colossal containment doors to the north (boss emergence)
        dp = c + Vector((0, 136, 0))
        prism("SM_FN_Arena_DoorFrame", [(-60, 0), (60, 0), (60, 120), (36, 140), (-36, 140), (-60, 120)], 20, tuple(dp + Vector((0, 10, 0))),
              M("DarkMetal"), bevel=1.0).rotation_euler = (math.pi / 2, 0, 0)
        box("SM_FN_Arena_DoorHazard", (90, 1, 4), tuple(dp + Vector((0, -10.6, 116))), M("WarnRed"), z0=True)
        text_mesh("SM_FN_Arena_DoorText", "CONTAINMENT 00", 5, 0.4, 0.05, M("WarnRed"), loc=tuple(dp + Vector((0, -11, 124))))
        mk("BOSS", "TitanArena", "Emergence", tuple(dp + Vector((0, 30, 2))), math.pi, boss="Rogue Titan", height=70)
        for k in range(5):
            mk("SQUAD", "TitanArena", f"Start{k+1}", tuple(c + Vector((-32 + k * 16, -96, 2.4))), 0.0)
        for k, (off, tgt) in enumerate([((0, -230, 40), (0, 40, 30)), ((150, -60, 90), (0, 60, 20)), ((0, 40, 140), (0, 136, 60)),
                                        ((-70, 60, 12), (0, 136, 50)), ((0, -60, 8), (0, 136, 80))]):
            mk("CAM", "TitanArena", f"Cine{k+1}", tuple(c + Vector(off)), 0.0, look_at=list(c + Vector(tgt)))
        for ph in range(1, 4):
            mk("EVENT", "TitanArena", f"Phase{ph}", tuple(c + Vector((0, 0, 3))), 0.0, phase=ph)
        boundary("TitanArena", "Zone", tuple(c + Vector((0, 0, 60))), (300, 320, 160), streaming="ForgottenNetwork_Arena")
    with In("ForgottenNetwork/04_RogueTitanArena/Animated"):
        for side in (-1, 1):
            leaf = box(f"ANIM_FN_Arena_Door{'L' if side < 0 else 'R'}", (40, 8, 110), tuple(dp + Vector((side * 20, 0, 0))),
                       M("RustBronze"), bevel=0.8, z0=True)
            box(f"ANIM_FN_Arena_DoorStripe{side}", (4, 8.6, 100), (-side * 16, 0, 4), M("WarnRed"), z0=True).parent = leaf
            for f, dx in ((0, 0), (1080, 0), (1150, 0), (1230, side * 44)):
                key(leaf, "location", f, tuple(dp + Vector((side * 20 + dx, 0, 0))))
        # arena transformation: outer floor segments drop (phase 2) and rise again
        for k in range(6):
            a = TAU * k / 6
            seg = ring(f"ANIM_FN_Arena_FloorSegment{k}", 50, 84, 2, tuple(c + Vector((0, 0, 0.4))), M("DarkMetal"), n=48,
                       a0=a + 0.08, a1=a + TAU / 6 - 0.08)
            for f, dz in ((0, 0.4), (60, 0.4), (90, -12 if k % 2 else 0.4), (180, -12 if k % 2 else 0.4), (210, 0.4)):
                key(seg, "location", f, tuple(c + Vector((0, 0, dz))))
        piv = empty("PIVOT_FN_Arena_ReactorRings", tuple(c + Vector((0, 0, 50))), (0, 0, 0), "SPHERE", 4)
        for k, R in enumerate((24, 30)):
            t = torus(f"ANIM_FN_Arena_ReactorRing{k}", R, 1.3, (0, 0, k * 8), M("Ember"), n=64, m=8)
            t.parent = piv
        spin(piv, "Z", 0.08, 0, 240)


def outpost():
    c = OUTPOST
    glow = bpy.data.materials.new("OutpostEnergy"); glow.use_nodes = True
    b = glow.node_tree.nodes["Principled BSDF"]
    with In("ForgottenNetwork/05_ResourceOutpost"):
        box("SM_FN_Outpost_Pad", (150, 120, 1.4), tuple(c), M("Concrete"), bevel=0.3, z0=True)
        for k in range(3):
            p = c + Vector((-40 + k * 40, 20, 1.4))
            loft_profile(f"SM_FN_Outpost_Silo{k}", [(10, 0), (10, 26), (7, 32), (2, 34)], n=24, loc=tuple(p), mat=M("RustBronze"))
            ring(f"SM_FN_Outpost_SiloBand{k}", 10, 10.6, 1.2, tuple(p + Vector((0, 0, 18))), glow, n=24)
        place("SM_FN_Outpost_Processor", kit.generator("ruin"), tuple(c + Vector((0, -20, 1.4))), (0, 0, 0))
        place("SM_FN_Outpost_Processor2", kit.generator("ruin"), tuple(c + Vector((30, -24, 1.4))), (0, 0, 0.3))
        box("SM_FN_Outpost_ControlStation", (24, 16, 12), tuple(c + Vector((-50, -30, 1.4))), M("DarkMetal"), bevel=0.6, z0=True)
        box("SM_FN_Outpost_ControlWindow", (20, 0.4, 3), tuple(c + Vector((-50, -38.2, 8))), glow, z0=True)
        cyl("SM_FN_Outpost_Beacon", 2, 40, tuple(c + Vector((60, 30, 1.4))), M("DarkMetal"), n=8)
        flag = cyl("SM_FN_Outpost_OwnershipHolo", 6, 0.4, tuple(c + Vector((60, 30, 42))), glow, n=24)
        cyl("SM_FN_Outpost_EnergyCore", 4, 20, tuple(c + Vector((30, 40, 1.4))), glow, n=16)
        for k, off in enumerate([(-70, -55), (70, -55), (-70, 55), (70, 55)]):
            mk("ENEMY", "Outpost", f"Guard{k+1}", tuple(c + Vector((*off, 1.6))), 0.0, role="guard_post")
        mk("OBJECTIVE", "Outpost", "CaptureConsole", tuple(c + Vector((-50, -42, 1.6))), 0.0)
        mk("CAM", "Outpost", "Restoration", tuple(c + Vector((90, -120, 50))), 0.0)
        # corrupted -> restored transformation (frames 1400-1592): energy colour + intensity keyed
        for f, hexc, e in ((1400, "B03CFF", 6.0), (1450, "B03CFF", 0.2), (1490, "27E1FF", 0.2), (1530, "27E1FF", 8.0), (1592, "27E1FF", 8.0)):
            col = (*srgb(hexc), 1)
            b.inputs["Base Color"].default_value = col
            b.inputs["Emission Color"].default_value = col
            b.inputs["Emission Strength"].default_value = e
            for inp in ("Base Color", "Emission Color", "Emission Strength"):
                b.inputs[inp].keyframe_insert("default_value", frame=f)
        bpy.context.scene.timeline_markers.new("OUTPOST_corrupted", frame=1400)
        bpy.context.scene.timeline_markers.new("OUTPOST_restored", frame=1530)


def cinematics():
    from . import cinematics as C
    a = ARENA
    C.make("06", "The Forgotten Network Arrival", 600, [
        (0, (0, 30, 54), (0, -200, 40), 18), (60, (0, -20, 40), (0, -300, 20)), (130, (120, 120, 90), (0, 350, 20), 22),
        (200, (40, 260, 50), (0, 450, 10)), (260, (0, -50, 26), (0, 20, 6), 24)],
        world="ForgottenNetwork",
        events=[{"t": 0.0, "event": "portal_exit_flash"}, {"t": 5.5, "event": "reveal_first_combat_region"}],
        storyboard=["Burst out of the receiver ring", "Turn to the ruined skyline", "Fly over the industrial district",
                    "Corrupted machinery close pass", "Settle on the squad arrival platform"])
    C.make("07", "Rogue Titan Arena Introduction", 1080, [
        (0, (0, a.y - 260, 30), (0, a.y, 30), 22), (70, (0, a.y - 160, 20), (0, a.y + 136, 50)),
        (150, (80, a.y - 40, 60), (0, a.y + 136, 60)), (220, (0, a.y + 30, 30), (0, a.y + 160, 60), 20),
        (270, (0, a.y + 60, 16), (0, a.y + 166, 70), 18)],
        world="ForgottenNetwork",
        events=[{"t": 1.0, "event": "emergency_lights"}, {"t": 3.0, "event": "door_open", "target": "ANIM_FN_Arena_Door*"},
                {"t": 6.0, "event": "reactor_surge"}, {"t": 11.0, "event": "boss_emergence_marker"}],
        storyboard=["Enter through the fortress gap", "Warning lights flare", "Colossal doors grind open",
                    "Reveal the arena and the reactor", "Hold on the emergence point"])
    o = OUTPOST
    C.make("08", "Territory Restoration", 1400, [
        (0, (o.x + 110, o.y - 140, 60), (o.x, o.y, 10), 24), (90, (o.x + 60, o.y - 90, 30), (o.x, o.y, 14)),
        (192, (o.x - 30, o.y - 150, 40), (o.x, o.y, 20))],
        world="ForgottenNetwork",
        events=[{"t": 2.0, "event": "corrupted_energy_shutdown"}, {"t": 3.75, "event": "restored_energy_on"},
                {"t": 5.5, "event": "ownership_holo", "owner": "player"}],
        storyboard=["Outpost under corrupted control (violet)", "Energy shuts down", "Cyan restored energy ignites",
                    "Machinery restarts", "Ownership hologram"])


def preview_shots():
    a, r, o = ARENA, REACTOR, OUTPOST
    return {
        "fn_aerial": ((700, -500, 520), (0, 450, 0), 24),
        "fn_arrival_eye": ((0, -30, 12), (0, 200, 20), 20),
        "fn_industrial": ((-220, 150, 60), (0, 360, 10), 22),
        "fn_reactor_facility": ((r.x + 200, r.y - 260, 200), (r.x, r.y, 0), 24),
        "fn_arena_hero": ((30, a.y - 100, 22), (0, a.y + 90, 45), 16),
        "fn_arena_aerial": ((260, a.y - 260, 260), (0, a.y, 0), 22),
        "fn_outpost": ((o.x + 110, o.y - 140, 60), (o.x, o.y, 10), 24),
    }

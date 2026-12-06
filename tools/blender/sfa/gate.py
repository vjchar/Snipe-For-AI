"""GRAND DIMENSION GATE - landmark + animation states.

Portal plane is vertical (XZ), facing south toward the plaza.  Rings spin about the
north-south (Y) axis.  All moving parts are ANIM_* objects with explicit pivots so the
same motion can be rebuilt in Roblox with TweenService / Motor6D (see GATE_STATES and
assets/manifests/gate_animation_spec.json).
"""
import math
import json
import bpy
from mathutils import Vector
from .core import (In, box, cyl, ring, torus, prism, loft_profile, place, empty, key, polar, TAU, _fcurves)
from .materials import M, srgb
from . import kit
from .markers import mk
from .text3d import text_mesh

FPS = 24
# state: (start_frame, end_frame, description, ring speeds turns/s (A, B, C), energy, portal_scale)
GATE_STATES = {
    "standby":        (0, 24, "Dormant. Outer ring idles, energy low.", (0.01, 0.0, 0.0), 0.6, 0.0),
    "activation":     (24, 60, "Clamps retract, warning beacons start, ring B unlocks.", (0.03, -0.02, 0.0), 2.0, 0.0),
    "ring_rotation":  (60, 108, "All rings accelerate in alternating directions.", (0.12, -0.18, 0.25), 4.0, 0.0),
    "energy_buildup": (108, 150, "Generators and conduits charge to full.", (0.25, -0.35, 0.5), 14.0, 0.0),
    "portal_opening": (150, 180, "Portal surface expands from the centre.", (0.3, -0.4, 0.6), 18.0, 1.0),
    "active":         (180, 240, "Stable open portal (loop this range).", (0.3, -0.4, 0.6), 14.0, 1.0),
    "shutdown":       (240, 288, "Portal collapses, rings decelerate, clamps re-engage.", (0.01, 0.0, 0.0), 0.6, 0.0),
}
CENTER_Z = 100


def _energy_material(name, hexc, base):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    c = (*srgb(hexc), 1)
    b.inputs["Base Color"].default_value = c
    b.inputs["Emission Color"].default_value = c
    b.inputs["Emission Strength"].default_value = base
    return m


def _xz_ring(name, r_in, r_out, depth, c, mat, n=96, parent=None):
    """Ring standing in the XZ plane; spin it via its local Z (rotation_mode ZYX)."""
    ob = ring(name, r_in, r_out, depth, (0, 0, 0), mat, n=n, z0=False)
    ob.rotation_mode = "ZYX"
    ob.rotation_euler = (math.pi / 2, 0, 0)
    ob.location = c
    if parent:
        ob.parent = parent
    return ob


def build(center):
    gx, gy, _ = center
    C = Vector((gx, gy, CENTER_Z))
    energy = _energy_material("GateEnergy", "27E1FF", 0.6)
    warn = _energy_material("GateWarning", "FF3B30", 0.0)
    with In("NexusPrime/08_DimensionGate/Static"):
        # foundation socket and stepped base
        prism("SM_Gate_Socket", [(-120, -40), (120, -40), (140, 0), (120, 40), (-120, 40), (-140, 0)], 14,
              (gx, gy, 0), M("Graphite"), bevel=1.0)
        prism("SM_Gate_SocketTop", [(-100, -30), (100, -30), (112, 0), (100, 30), (-100, 30), (-112, 0)], 4,
              (gx, gy, 14), M("Pearl"), bevel=0.6)
        box("SM_Gate_SocketGlow", (200, 0.6, 1.0), (gx, gy - 40.3, 8), M("Cyan"), z0=True)
        # outer static frame + armour segments
        _xz_ring("SM_Gate_Frame", 78, 92, 18, C, M("Pearl"), n=128)
        _xz_ring("SM_Gate_FrameInner", 76.5, 78.5, 20, C, M("Graphite"), n=128)
        _xz_ring("SM_Gate_FrameGlow", 91.5, 93, 6, C + Vector((0, -6, 0)), M("Cyan"), n=128)
        for i in range(20):
            a = TAU * i / 20
            p = C + Vector((math.cos(a) * 92, 0, math.sin(a) * 92))
            b = box("SM_Gate_FrameArmor", (16, 22, 6), p, M("Graphite"), bevel=0.8)
            b.rotation_euler = (0, -a + math.pi / 2, 0)
        # pylons: custom raked silhouettes holding the ring
        for side in (-1, 1):
            prof = [(0, 0), (56, 0), (50, 40), (34, 150), (22, 186), (12, 150), (6, 60)]
            prof = [(side * (96 + x), z) for x, z in prof]
            if side < 0:
                prof = prof[::-1]
            pl = prism(f"SM_Gate_Pylon{side}", prof, 34, (gx, gy + 17, 0), M("Pearl"), bevel=1.2)
            pl.rotation_euler = (math.pi / 2, 0, 0)
            inner = [(side * (96 + x * 0.98), z) for x, z in [(4, 4), (20, 4), (18, 120), (10, 140)]]
            if side < 0:
                inner = inner[::-1]
            pi = prism(f"SM_Gate_PylonSpine{side}", inner, 36, (gx, gy + 18, 0), M("Graphite"), bevel=0.4)
            pi.rotation_euler = (math.pi / 2, 0, 0)
            box(f"SM_Gate_PylonLight{side}", (1.2, 1.0, 120), (gx + side * 108, gy - 18.4, 30), M("Cyan"), z0=True)
            # observation balcony
            bx = gx + side * 128
            cyl(f"SM_Gate_Balcony{side}", 14, 2, (bx, gy - 28, 62), M("Floor"), n=32, bevel=0.3)
            torus(f"SM_Gate_BalconyRail{side}", 13.6, 0.35, (bx, gy - 28, 67.5), M("Silver"), n=32, m=6)
            mk("OBS", "Gate", f"Balcony{'L' if side < 0 else 'R'}", (bx, gy - 28, 64), 0.0)
            # beacon housings
            cyl(f"SM_Gate_BeaconBase{side}", 4, 3, (gx + side * 118, gy, 186), M("Graphite"), n=12)
        # deployment platform in front (south)
        dy = gy - 70
        prism("SM_Gate_DeployPlatform", [(-48, -24), (48, -24), (56, 0), (48, 24), (-48, 24), (-56, 0)], 10,
              (gx, dy, 0), M("Graphite"), bevel=0.6)
        prism("SM_Gate_DeployTop", [(-45, -21), (45, -21), (52, 0), (45, 21), (-45, 21), (-52, 0)], 1,
              (gx, dy, 10), M("Floor"), bevel=0.2)
        for i in range(18):
            box("SM_Gate_Hazard", (4, 1.4, 0.2), (gx - 42 + i * 5, dy - 19.5, 11), M("Gold" if i % 2 else "GraphiteDark"),
                z0=True)
        place("SM_Gate_Stairs", kit.stair(40, 10, 20), (gx, dy - 34, 0), (0, 0, 0))
        for i, x in enumerate((-30, 0, 30)):
            place(f"SM_Gate_Terminal{i+1}", kit.lab_console(), (gx + x, dy - 12, 11), (0, 0, math.pi))
            mk("EVENT", "Gate", f"DestinationTerminal{i+1}", (gx + x, dy - 16, 11), math.pi, action="select_destination")
        place("SM_Gate_DestHolo", kit.holo_display(22, 6), (gx, dy + 14, 11), (0, 0, 0))
        text_mesh("SM_Gate_DestText", "DESTINATION: THE FORGOTTEN NETWORK", 1.2, 0.05, 0, M("Cyan"),
                  loc=(gx, dy + 13.7, 20.6))
        for i in range(5):
            mk("SQUAD", "Gate", f"Deploy{i+1}", (gx - 24 + i * 12, dy + 4, 11), 0.0)
        mk("CAM", "Gate", "DeployHero", (gx + 60, dy - 90, 30), 0.0)
        # suspended generators + conduits down to the socket
        for i, a in enumerate([math.radians(d) for d in (30, 90, 150)]):
            for side in (-1, 1):
                ang = a if side > 0 else math.pi - a
                p = C + Vector((math.cos(ang) * 112, -4, math.sin(ang) * 112))
                torus(f"SM_Gate_GenHousing{i}{side}", 8.5, 1.6, p, M("Graphite"), (math.pi / 2, 0, 0), n=32, m=8)
                o = loft_profile(f"ANIM_Gate_Generator{i}{side}", [(0.1, -6.5), (4.5, -4.5), (6.5, 0), (4.5, 4.5), (0.1, 6.5)],
                                 n=24, loc=p, mat=energy)
                box(f"SM_Gate_GenArm{i}{side}", (2.5, 2.5, 22), p, M("Silver"), bevel=0.3).rotation_euler = (0, -ang + math.pi / 2, 0)
    with In("NexusPrime/08_DimensionGate/Animated"):
        # spinning rings, each with its own pivot empty at the gate centre
        rings = {}
        for nm, (ri, ro, d, mat, nodes) in {"A": (66, 74, 10, "Silver", 12), "B": (56, 63, 7, "Graphite", 24),
                                            "C": (50.5, 54, 5, None, 8)}.items():
            piv = empty(f"PIVOT_Gate_Ring{nm}", C, (math.pi / 2, 0, 0), "CIRCLE", 20)
            piv.rotation_mode = "ZYX"
            r = ring(f"ANIM_Gate_Ring{nm}", ri, ro, d, (0, 0, 0), M(mat) if mat else energy, n=128, z0=False)
            r.parent = piv
            for k in range(nodes):
                a = TAU * k / nodes
                n = box(f"ANIM_Gate_Ring{nm}_Node", (4, 4, d + 2) if nm != "B" else (2.5, 3.5, d + 1),
                        polar((ri + ro) / 2, a), M("Cyan") if nm == "A" else M("Silver"), bevel=0.4)
                n.rotation_euler = (0, 0, a)
                n.parent = r
            rings[nm] = piv
        # portal surface + swirl
        portal = cyl("ANIM_Gate_Portal", 50, 0.6, (0, 0, 0), M("Portal"), n=96, z0=False)
        portal.rotation_euler = (math.pi / 2, 0, 0)
        portal.location = C
        swirl_piv = empty("PIVOT_Gate_Swirl", C + Vector((0, -0.8, 0)), (math.pi / 2, 0, 0), "CIRCLE", 10)
        swirl_piv.rotation_mode = "ZYX"
        for k in range(3):
            arm = ring(f"ANIM_Gate_SwirlArm{k}", 10 + k * 12, 14 + k * 12, 0.3, (0, 0, 0), M("Hologram"), n=64,
                       a0=TAU * k / 3, a1=TAU * k / 3 + 2.2, z0=False)
            arm.parent = swirl_piv
        # clamps that retract during activation
        clamps = []
        for side in (-1, 1):
            cl = box(f"ANIM_Gate_Clamp{side}", (20, 26, 14), (gx + side * 98, gy, CENTER_Z), M("Graphite"), bevel=1.0)
            clamps.append((cl, side))
        beacons = []
        for side in (-1, 1):
            bc = cyl(f"ANIM_Gate_Beacon{side}", 2.6, 4, (gx + side * 118, gy, 189), warn, n=12)
            beacons.append(bc)
    animate(rings, portal, swirl_piv, clamps, beacons, energy, warn)
    return rings


def animate(rings, portal, swirl, clamps, beacons, energy, warn):
    sc = bpy.context.scene
    for nm, (f0, f1, *_r) in GATE_STATES.items():
        sc.timeline_markers.new(f"GATE_{nm}", frame=f0)
    ang = {"A": 0.0, "B": 0.0, "C": 0.0}
    prev_speed = (0.01, 0.0, 0.0)
    for nm, (f0, f1, _d, speeds, e, ps) in GATE_STATES.items():
        for idx, rn in enumerate("ABC"):
            ob = rings[rn]
            ob.rotation_euler = (math.pi / 2, 0, ang[rn])
            key(ob, "rotation_euler", f0, None, "LINEAR")
            ang[rn] += TAU * (prev_speed[idx] + speeds[idx]) / 2 * (f1 - f0) / FPS
            ob.rotation_euler = (math.pi / 2, 0, ang[rn])
            key(ob, "rotation_euler", f1, None, "LINEAR")
        prev_speed = speeds
        b = energy.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        b.default_value = e
        b.keyframe_insert("default_value", frame=f1)
    energy.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.6
    energy.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert("default_value", frame=0)
    # portal scale
    for f, s in ((0, 0.001), (150, 0.001), (180, 1.0), (240, 1.0), (276, 0.001), (288, 0.001)):
        key(portal, "scale", f, (s, s, 1.0))
    # swirl
    for f, rz in ((150, 0), (288, TAU * 3)):
        swirl.rotation_euler = (math.pi / 2, 0, rz)
        key(swirl, "rotation_euler", f, None, "LINEAR")
    # clamps retract outward (activation) and return (shutdown)
    for cl, side in clamps:
        x0 = cl.location.x
        for f, dx in ((0, 0), (24, 0), (60, 14), (240, 14), (284, 0)):
            key(cl, "location", f, (x0 + side * dx, cl.location.y, cl.location.z))
    # warning beacons blink while the gate is active
    wb = warn.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f in range(0, 289, 6):
        on = 24 <= f <= 270 and (f // 6) % 2 == 0
        wb.default_value = 12.0 if on else 0.3
        wb.keyframe_insert("default_value", frame=f)


def spec_json():
    states = []
    for nm, (f0, f1, d, speeds, e, ps) in GATE_STATES.items():
        states.append({"state": nm, "start_s": round(f0 / FPS, 3), "end_s": round(f1 / FPS, 3),
                       "duration_s": round((f1 - f0) / FPS, 3), "description": d,
                       "ring_speed_turns_per_s": {"RingA": speeds[0], "RingB": speeds[1], "RingC": speeds[2]},
                       "energy_emission": e, "portal_scale": ps, "loop": nm in ("standby", "active")})
    return {"asset": "Nexus Prime / Grand Dimension Gate", "fps": FPS, "total_frames": 288,
            "parts": {"RingA": "ANIM_Gate_RingA (pivot PIVOT_Gate_RingA, axis = gate forward / Roblox Z)",
                      "RingB": "ANIM_Gate_RingB (counter-rotates)", "RingC": "ANIM_Gate_RingC (energy ring)",
                      "Portal": "ANIM_Gate_Portal (scale X/Y 0->1)", "Swirl": "ANIM_Gate_SwirlArm0-2 under PIVOT_Gate_Swirl",
                      "Clamps": "ANIM_Gate_Clamp-1/1 slide 14 studs outward on activation",
                      "Beacons": "ANIM_Gate_Beacon-1/1 blink 4 Hz (Neon red) while not dormant",
                      "Generators": "ANIM_Gate_Generator* emission/brightness follows energy_emission"},
            "roblox_runtime": {
                "rings": "Weld each ring model to an anchored pivot Part; tween pivot CFrame*CFrame.Angles(0,0,theta) on Heartbeat using ring_speed (rad/s = turns*2pi).",
                "portal": "Cylinder/Disc MeshPart, Material ForceField; TweenService Size from (0.1,0.1,d) to full in portal_opening duration, Quad Out.",
                "energy": "Neon parts: tween Color brightness / PointLight.Brightness proportional to energy_emission/18.",
                "effects": "ParticleEmitters on generators (rate follows energy), Beam between generators and ring during energy_buildup.",
                "accessibility": "Reduced flashing: beacons fade instead of blink. Reduced motion: ring speeds x0.25, skip camera shake."},
            "states": states}

"""Character showcase stage (Archive / Evolution-chamber style) + rarity lighting presets.

The stage lives in its own `<CID>_Presentation` collection and never touches character geometry.
Rarity presets drive rim colours, floor ring emission and background tint so the same stage reads as
Common ... Singularity. Faction tint (from the character's accent colour) feeds the floor glyph ring.
"""
import math
import bpy
from mathutils import Vector as V

from sfa.core import look_rot
from . import geo, mats

# rarity -> (rim A, rim B, ring emission colour, ring strength, background top, background bottom, key energy)
RARITY = {
    "common":      ("#C9D1D9", "#8FA3B8", "#AEB8C2", 2.0, "#1A1E24", "#0B0D10", 2600),
    "uncommon":    ("#9DFFB0", "#C9D1D9", "#5BE07A", 3.0, "#16221A", "#0A0F0B", 2600),
    "rare":        ("#7FC4FF", "#C9E6FF", "#3D9BFF", 4.0, "#121C2A", "#080C12", 2700),
    "epic":        ("#C68CFF", "#7FC4FF", "#A45CFF", 5.0, "#1C1428", "#0B0811", 2700),
    "legendary":   ("#FFC861", "#FFF1D0", "#FFB020", 6.0, "#261D10", "#0E0B06", 2800),
    "mythic":      ("#FF5A7A", "#C68CFF", "#FF3D6E", 7.0, "#2A1018", "#100609", 2800),
    "ascended":    ("#FFFFFF", "#BDEBFF", "#E8F6FF", 7.0, "#1E2430", "#0B0E14", 3000),
    "singularity": ("#FFFFFF", "#7A5CFF", "#B9A6FF", 9.0, "#09080F", "#000000", 2600),
    "corrupted":   ("#FF3030", "#5A0A0A", "#FF1A1A", 6.0, "#1C0707", "#060101", 2400),
    "prototype":   ("#FFB347", "#7FC4FF", "#FF8C1A", 4.0, "#1A1610", "#0A0805", 2600),
}


def _rgb(hx):
    return mats.srgb(hx)[:3]


def _light(name, kind, loc, tgt, energy, size, col, coll):
    l = bpy.data.lights.get(name) or bpy.data.lights.new(name, kind)
    l.energy, l.color = energy, col
    if kind == "AREA":
        l.size = size
    ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, l)
    if ob.name not in coll.objects:
        coll.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = look_rot(V(loc), V(tgt))
    return ob


def build(cid, H, rarity="legendary", accent="#19F0C8", coll=None):
    """Create (or refresh) the stage. Returns dict of handles."""
    coll = coll or bpy.data.collections.get(f"{cid}_Presentation")
    r = RARITY[rarity]
    M = {
        "floor": mats.material("STAGE_Floor", "graphite", "#16191E"),
        "plinth": mats.material("STAGE_Plinth", "brushed", "#4A525C"),
        "ring": mats.material("STAGE_Ring", "energy", r[2]),
        "glyph": mats.material("STAGE_Glyph", "energy", accent),
        "pillar": mats.material("STAGE_Pillar", "graphite", "#22262D"),
    }
    S = H / 7.0
    objs = []

    def keep(ob):
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        coll.objects.link(ob)
        ob.name = "PRES_" + ob.name if not ob.name.startswith("PRES_") else ob.name
        objs.append(ob)
        return ob

    if bpy.data.objects.get("PRES_Stage_Floor") is None:
        keep(geo.cyl_ax("Stage_Floor", V((0, 0, -0.4 * S)), V((0, 0, -0.02)), 14 * S, 64, M["floor"]))
        keep(geo.cyl_ax("Stage_Plinth", V((0, 0, -0.02)), V((0, 0, 0.0)), 2.4 * S, 64, M["plinth"], r2=2.3 * S))
        keep(geo.arc_ring("Stage_Ring", V((0, 0, 0.005)), V((0, 0, 1)), 2.45 * S, 2.6 * S, 0.02, 0, math.tau, 96, M["ring"],
                          up=(0, 1, 0)))
        keep(geo.arc_ring("Stage_Ring2", V((0, 0, -0.01)), V((0, 0, 1)), 4.2 * S, 4.28 * S, 0.02, 0, math.tau, 96, M["glyph"],
                          up=(0, 1, 0)))
        # tick glyphs around the plinth
        for i in range(24):
            a = i / 24 * math.tau
            a0 = a - 0.04
            keep(geo.arc_ring(f"Stage_Tick{i}", V((0, 0, 0.004)), V((0, 0, 1)), 2.75 * S, 3.05 * S if i % 6 == 0 else 2.9 * S, 0.01,
                              a0, a0 + 0.08, 2, M["glyph"], up=(0, 1, 0)))
        # archive pillars behind the plinth
        for i, a in enumerate((-50, -25, 0, 25, 50)):
            t = math.radians(a)
            p = V((math.sin(t) * 9 * S, -math.cos(t) * 9 * S, 0))
            d = (V((0, 0, 0)) - p).normalized()
            keep(geo.obox(f"Stage_Pillar{i}", p + V((0, 0, 6 * S)), V((d.y, -d.x, 0)), d, (1.1 * S, 0.6 * S, 12.4 * S), M["pillar"],
                          bevel=0.05 * S))
            keep(geo.obox(f"Stage_PillarLight{i}", p + d * 0.32 * S + V((0, 0, 6 * S)), V((d.y, -d.x, 0)), d, (0.08 * S, 0.02, 10 * S),
                          M["glyph"]))
    # world gradient
    sc = bpy.context.scene
    w = bpy.data.worlds.get("STAGE_World") or bpy.data.worlds.new("STAGE_World")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out, bg = nt.nodes.new("ShaderNodeOutputWorld"), nt.nodes.new("ShaderNodeBackground")
    tc, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs[2], ramp.inputs[0])
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.45, 0.75
    ramp.color_ramp.elements[0].color = (*_rgb(r[5]), 1)
    ramp.color_ramp.elements[1].color = (*_rgb(r[4]), 1)
    nt.links.new(ramp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 1.0
    nt.links.new(bg.outputs[0], out.inputs[0])
    # lights (target ~ chest height)
    T = (0, 0, H * 0.55)
    _light("PRES_Key", "AREA", (H * 0.85, H * 1.3, H * 1.35), T, r[6] * S * S, 6 * S, (1, 0.98, 0.95), coll)
    _light("PRES_Fill", "AREA", (-H * 1.15, H * 0.9, H * 0.6), T, 800 * S * S, 8 * S, (0.85, 0.9, 1.0), coll)
    _light("PRES_RimA", "AREA", (-H * 0.75, -H * 1.0, H * 1.0), T, 2000 * S * S, 3 * S, _rgb(r[0]), coll)
    _light("PRES_RimB", "AREA", (H * 0.85, -H * 0.85, H * 0.9), T, 1700 * S * S, 3 * S, _rgb(r[1]), coll)
    _light("PRES_Top", "AREA", (0, 0, H * 2.0), (0, 0, 0), 900 * S * S, 4 * S, (1, 1, 1), coll)
    return {"rarity": rarity, "objects": objs}


def set_visible(on=True):
    for ob in bpy.data.objects:
        if ob.name.startswith("PRES_Stage"):
            ob.hide_render = not on

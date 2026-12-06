"""Character cinematics A-E: timelines (all) + low-res preview renders (A and E by default).

  python3 tools/blender/characters/render_character_cinematic.py A        # NEXUS intro, renders mp4
  python3 tools/blender/characters/render_character_cinematic.py E        # NEXUS evolution I -> II, renders mp4
  python3 tools/blender/characters/render_character_cinematic.py --manifest   # writes timelines for A-E only

Camera keys are (frame, camera position, look target) in Blender space, in units of the character height H so the
same timeline works at any scale. The manifest stores them in Roblox space for the runtime CinematicPlayer.
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "tools/blender"), HERE]

FPS = 24
CINES = {
    "A": dict(id="CHAR_A_NEXUS_INTRO", char="nexus", stage=1, seconds=7, lens=35, title="NEXUS - Adaptive Commander",
              keys=[(0, (0.1, 0.55, 0.12), (0, 0, 0.1)), (48, (0.45, 0.9, 0.35), (0, 0, 0.45)), (110, (-0.55, 1.1, 0.75), (0, 0, 0.72)),
                    (168, (0.35, 1.9, 0.62), (0, 0, 0.55))],
              events=[(0, "stage_dark"), (20, "reactor_ignite"), (60, "visor_on"), (100, "neural_modules_orbit"), (140, "title_card")],
              storyboard=["Low on the feet in darkness; floor ring lights", "Rise past the knees as the reactor ignites",
                          "Sweep across the chest to the helmet as the visor powers on", "Pull back to full hero frame, title card"]),
    "B": dict(id="CHAR_B_CLARION_INTRO", char="clarion", stage=1, seconds=7, lens=35, title="CLARION - Tactical Guardian",
              keys=[(0, (0.9, 0.3, 0.55), (0.1, 0, 0.5)), (70, (0.3, 1.2, 0.8), (0, 0, 0.75)), (168, (-0.3, 1.9, 0.6), (0, 0, 0.55))],
              events=[(10, "shields_orbit_in"), (70, "lens_ignite"), (130, "shields_lock"), (150, "title_card")],
              storyboard=["Shields drift in from frame edges", "Close on the amber lens", "Shields lock beside forearms; hero frame"]),
    "C": dict(id="CHAR_C_GEMINIX_INTRO", char="geminix", stage=1, seconds=7, lens=35, title="GEMINIX - Dual Intelligence",
              keys=[(0, (-1.2, 0.8, 0.9), (0, 0, 0.9)), (84, (1.2, 0.8, 0.9), (0, 0, 0.9)), (168, (0, 1.9, 0.6), (0, 0, 0.55))],
              events=[(0, "left_half_lit"), (84, "right_half_lit"), (120, "orbits_counter_rotate"), (150, "title_card")],
              storyboard=["Cobalt half lit alone", "Camera crosses the seam; violet half lights", "Both halves; orbits spin; hero frame"]),
    "D": dict(id="CHAR_D_DREAMFORGE_INTRO", char="dreamforge", stage=1, seconds=9, lens=30, title="DREAMFORGE - Reality Architect",
              keys=[(0, (0, -1.2, 0.8), (0, 0, 0.8)), (90, (1.3, 0.3, 1.0), (0, 0, 0.75)), (216, (0, 2.2, 0.5), (0, 0, 0.6))],
              events=[(0, "aperture_spin"), (60, "shards_assemble"), (120, "hands_float_in"), (190, "title_card")],
              storyboard=["Through the aperture ring from behind", "Orbit as shards assemble", "Front reveal, hovering, title"]),
    "E": dict(id="CHAR_E_NEXUS_EVOLUTION", char="nexus", stage=2, seconds=10, lens=35, title="NEXUS -> NEXUS ASCENDANT",
              keys=[(0, (0.5, 1.6, 0.55), (0, 0, 0.55)), (100, (-0.6, 1.4, 0.7), (0, 0, 0.62)), (140, (-0.2, 1.1, 0.72), (0, 0, 0.7)),
                    (240, (0.3, 2.2, 0.62), (0, 0, 0.58))],
              events=[(30, "charge_reactor"), (100, "evolution_flash"), (118, "swap_stage_2"), (150, "wings_deploy"), (215, "title_card")],
              storyboard=["Stage I orbit, reactor charges", "White flash envelops the body", "Stage II revealed: fins, rings, wings",
                          "Hero pull-back, title"]),
}


def manifest():
    from sfa.markers import to_roblox
    H = {"nexus": 7.0, "clarion": 7.4, "geminix": 7.1, "dreamforge": 7.6}
    out = []
    for k, c in CINES.items():
        h = H[c["char"]]
        out.append({"id": c["id"], "letter": k, "character": c["char"], "stage": c["stage"], "fps": FPS, "frames": c["seconds"] * FPS,
                    "lens": c["lens"], "title": c["title"], "space": "character-local (origin at the character's feet, faces -Z)",
                    "keys": [{"frame": f, "position": to_roblox(tuple(x * h for x in p)), "target": to_roblox(tuple(x * h for x in t))}
                             for f, p, t in c["keys"]],
                    "events": [{"frame": f, "event": e} for f, e in c["events"]], "storyboard": c["storyboard"],
                    "preview": f"assets/previews/cinematics/characters/{c['id']}.mp4" if k in ("A", "E") else None})
    p = os.path.join(ROOT, "assets/manifests/character_cinematics.json")
    json.dump({"cinematics": out}, open(p, "w"), indent=1)
    print("wrote", p)


def render(letter, res=(640, 360), samples=8):
    import bpy
    import importlib
    from mathutils import Vector as V
    from sfa.core import reset
    from sfa_char import stage as stg, previews, geo, mats
    c = CINES[letter]
    D = importlib.import_module(f"sfa_char.design_{c['char']}")
    reset(7)
    ch = D.build(stage=c["stage"])
    H = ch.H
    stg.build(ch.cid, H, D.META["rarity"], D.PALETTE["accent"][1], ch.colls["Presentation"])
    previews.setup(samples, res)
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, c["seconds"] * FPS - 1
    cam = previews.camera()
    cam.data.lens = c["lens"]
    tgt = bpy.data.objects.new("CAM_Target", None)
    sc.collection.objects.link(tgt)
    con = cam.constraints.new("TRACK_TO")
    con.target, con.track_axis, con.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    for f, p, t in c["keys"]:
        cam.location = V(p) * H
        tgt.location = V(t) * H
        cam.keyframe_insert("location", frame=f)
        tgt.keyframe_insert("location", frame=f)
    ev = dict((e, f) for f, e in c["events"])
    # reactor ignition: ramp the energy emission of the character from dark
    em = ch.M["energy"]
    bsdf = next((n for n in em.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is not None and ("reactor_ignite" in ev or "charge_reactor" in ev):
        key = "Emission Strength"
        f0 = ev.get("reactor_ignite", ev.get("charge_reactor", 0))
        for f, v in ((0, 0.4), (f0, 0.6), (f0 + 24, 12.0), (f0 + 48, 9.0)):
            bsdf.inputs[key].default_value = v
            bsdf.inputs[key].keyframe_insert("default_value", frame=f)
    if letter == "E":
        evo = [o for o in bpy.data.objects if o.get("layer") == "Evolution"]
        f_swap = ev["swap_stage_2"]
        for o in evo:
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=0)
            o.keyframe_insert("hide_render", frame=f_swap - 1)
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=f_swap)
        flash = geo.ball("FX_Evolution_Flash", (0, 0, 0), 1.0, mats.material("FX_Flash", "energy", "#E8FFFA"), 24, 16)
        flash.location = (0, 0, H * 0.6)
        f0 = ev["evolution_flash"]
        for f, s in ((0, 0.001), (f0, 0.001), (f_swap, H * 0.55), (f_swap + 20, 0.001)):
            flash.scale = (s, s, s * 1.4)
            flash.keyframe_insert("scale", frame=f)
    for o in bpy.data.objects:
        if o.animation_data and o.animation_data.action:
            pass
    out_dir = os.path.join(ROOT, "assets/previews/cinematics/characters")
    os.makedirs(out_dir, exist_ok=True)
    frames_dir = os.path.join("/tmp", f"sfa_cine_{letter}")
    os.makedirs(frames_dir, exist_ok=True)
    sc.render.filepath = os.path.join(frames_dir, "f_")
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(animation=True)
    mp4 = os.path.join(out_dir, f"{c['id']}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(frames_dir, "f_%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", mp4], check=True)
    # storyboard strip of 4 frames for the docs
    from PIL import Image
    n = c["seconds"] * FPS
    picks = [int(n * t) for t in (0.08, 0.35, 0.6, 0.95)]
    ims = [Image.open(os.path.join(frames_dir, f"f_{p:04d}.png")).convert("RGB") for p in picks]
    strip = Image.new("RGB", (res[0] * 4, res[1]))
    for i, im in enumerate(ims):
        strip.paste(im, (i * res[0], 0))
    strip.save(os.path.join(out_dir, f"{c['id']}_storyboard.png"))
    print("wrote", mp4)


if __name__ == "__main__":
    args = sys.argv[1:]
    manifest()
    for a in args:
        if a in CINES:
            render(a)

"""Render a low-resolution preview animation of a cinematic and encode it to MP4.

python3 tools/blender/render_cinematic.py nexus 01 [--res 480x270] [--samples 6] [--step 2]
python3 tools/blender/render_cinematic.py forgotten 07

Opens the saved world .blend, renders CAM_Cine_<id> over its frame range (Cycles CPU; EEVEE is not
available headless in this environment) and encodes assets/previews/cinematics/CINE_<id>_<world>.mp4
with ffmpeg at fps/step so the preview plays in real time.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "blender"))
import bpy
from sfa import render

WORLDS = {"nexus": ("NexusPrime", "nexus", "assets/blender/worlds/nexus_prime/NexusPrime.blend"),
          "forgotten": ("ForgottenNetwork", "forgotten", "assets/blender/worlds/forgotten_network/ForgottenNetwork.blend")}


def arg(flag, default):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv else default


def main():
    key, cid = sys.argv[1], sys.argv[2]
    world, profile, rel = WORLDS[key]
    w, h = (int(v) for v in arg("--res", "480x270").split("x"))
    samples, step = int(arg("--samples", "6")), int(arg("--step", "2"))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, rel))
    cam = bpy.data.objects[f"CAM_Cine_{cid}"]
    meta = json.loads(cam["cine"])
    render.setup(profile, samples=samples, res=(w, h))
    sc = bpy.context.scene
    for m in sc.timeline_markers:          # marker camera bindings would switch cameras mid-shot
        m.camera = None
    sc.camera = cam
    sc.render.use_persistent_data = True
    sc.cycles.use_denoising = True
    sc.frame_start, sc.frame_end, sc.frame_step = meta["start"], meta["end"], step
    tmp = os.path.join("/tmp", f"sfa_cine_{cid}")
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = os.path.join(tmp, "f_")
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    frames = sorted(glob.glob(os.path.join(tmp, "f_*.png")))
    # renumber for ffmpeg (frame_step leaves gaps)
    for i, f in enumerate(frames):
        os.rename(f, os.path.join(tmp, f"s_{i:05d}.png"))
    outdir = os.path.join(ROOT, "assets/previews/cinematics")
    os.makedirs(outdir, exist_ok=True)
    mp4 = os.path.join(outdir, f"CINE_{cid}_{world}.mp4")
    fps = max(1, round(sc.render.fps / step))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(tmp, "s_%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", mp4], check=True)
    # keep a few stills as a storyboard strip
    strip = [os.path.join(tmp, f"s_{i:05d}.png") for i in range(0, len(frames), max(1, len(frames) // 6))][:6]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *sum((["-i", s] for s in strip), []),
                    "-filter_complex", f"hstack=inputs={len(strip)}", os.path.join(outdir, f"CINE_{cid}_{world}_strip.png")],
                   check=True)
    print(f"CINEMATIC {cid} {meta['title']}: {len(frames)} frames {w}x{h} -> {mp4} in {time.time()-t0:.0f}s")


main()

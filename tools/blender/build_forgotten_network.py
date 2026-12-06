"""Build WORLD 2 - THE FORGOTTEN NETWORK -> assets/blender/worlds/forgotten_network/ForgottenNetwork.blend

python3 tools/blender/build_forgotten_network.py [--render all|fn_xxx] [--samples N]
"""
import os, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "blender"))
import bpy
from sfa.core import reset
from sfa import forgotten as F, render

t0 = time.time()
reset(seed=21)
for step in (F.ground, F.arrival_zone, F.industrial_district, F.reactor_facility, F.titan_arena, F.outpost, F.cinematics):
    step()
    print("built", step.__name__)
bpy.context.scene.render.fps = 24
out = os.path.join(ROOT, "assets/blender/worlds/forgotten_network/ForgottenNetwork.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print(f"SAVED {out} objects={len(bpy.data.objects)} in {time.time()-t0:.1f}s")

arg = sys.argv[sys.argv.index("--render") + 1] if "--render" in sys.argv else None
samples = int(sys.argv[sys.argv.index("--samples") + 1]) if "--samples" in sys.argv else 24
if arg:
    render.setup("forgotten", samples=samples, res=(1600, 900))
    if "--fog" in sys.argv:
        render.fog(0.0012, (0.75, 0.55, 0.9), 4000, -20, 500)
    P = os.path.join(ROOT, "assets/previews/forgotten_network")
    os.makedirs(P, exist_ok=True)
    for nm, (loc, tgt, lens) in F.preview_shots().items():
        if arg == "all" or nm.startswith(arg):
            render.still(render.camera(f"CAM_Preview_{nm}", loc, tgt, lens), f"{P}/{nm}.png")

"""Build WORLD 1 - NEXUS PRIME -> assets/blender/worlds/nexus_prime/NexusPrime.blend

python3 tools/blender/build_nexus_prime.py [--render plaza|all] [--samples N]
"""
import os, sys, math, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "blender"))
import bpy
from sfa.core import reset
from sfa import nexus, render

t0 = time.time()
reset(seed=11)
nexus.base_world()
nexus.plaza()
nexus.scale_refs()
for extra in ("containment", "hq_district", "districts", "gate", "skyline", "cinematics"):
    fn = getattr(nexus, extra, None)
    if fn:
        fn()
        print("built", extra)

bpy.context.scene.render.fps = 24
out = os.path.join(ROOT, "assets/blender/worlds/nexus_prime/NexusPrime.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print(f"SAVED {out} objects={len(bpy.data.objects)} in {time.time()-t0:.1f}s")

arg = sys.argv[sys.argv.index("--render") + 1] if "--render" in sys.argv else None
samples = int(sys.argv[sys.argv.index("--samples") + 1]) if "--samples" in sys.argv else 24
if arg:
    render.setup("nexus", samples=samples, res=(1600, 900))
    P = os.path.join(ROOT, "assets/previews/nexus_prime")
    os.makedirs(P, exist_ok=True)
    shots = nexus.preview_shots() if hasattr(nexus, "preview_shots") else {}
    shots = {k: v for k, v in shots.items() if arg == "all" or k.startswith(arg)}
    for nm, (loc, tgt, lens) in shots.items():
        # gate shots show the ACTIVE state; everything else renders at frame 0 (gate standby)
        bpy.context.scene.frame_set(210 if nm.startswith("gate") else 0)
        render.still(render.camera(f"CAM_Preview_{nm}", loc, tgt, lens), f"{P}/{nm}.png")

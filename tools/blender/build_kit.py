"""Build the modular architecture kit sheet -> assets/blender/modular_architecture/SFA_ModularKit.blend
Run:  python3 tools/blender/build_kit.py [--render]
"""
import os, sys, math
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "blender"))
import bpy
from sfa.core import reset, In, place, box, empty
from sfa import kit, render
from sfa.materials import M

reset(seed=3)
PIECES = [
    ("floor_tile_16", kit.floor_tile(16)), ("floor_tile_16_ruin", kit.floor_tile(16, "ruin")),
    ("wall_panel_16x24", kit.wall_panel(16, 24)), ("wall_panel_ruin", kit.wall_panel(16, 24, "ruin")),
    ("window_strip", kit.window_strip(16, 10)), ("column_24", kit.column(24)), ("column_ruin", kit.column(24, theme="ruin")),
    ("strut_20", kit.strut(20, 6)), ("railing_16", kit.railing(16)), ("railing_ruin", kit.railing(16, "ruin")),
    ("bridge_48", kit.bridge(48, 14)), ("conduit_32", kit.conduit(32)), ("conduit_ruin", kit.conduit(32, theme="ruin")),
    ("holo_display", kit.holo_display()), ("light_post", kit.light_post()), ("lab_console", kit.lab_console()),
    ("generator", kit.generator()), ("generator_ruin", kit.generator("ruin")), ("crate", kit.crate()),
    ("platform_disc_12", kit.platform_disc(12)), ("stair_16", kit.stair()),
    ("mannequin_player", kit.mannequin(5.5)), ("mannequin_ai", kit.mannequin(6.5, "Violet")),
    ("tower_a", kit.tower(1, 90, 22)),
]
with In("ModularKit"):
    cols = 6
    for i, (name, me) in enumerate(PIECES):
        x, y = (i % cols) * 60, -(i // cols) * 60
        place(f"SM_KIT_{name}", me, (x, y, 0), (0, 0, math.radians(20)))
    box("SM_KIT_Ground", (420, 300, 1), (150, -95, -1), M("FloorDark"), z0=True)

out = os.path.join(ROOT, "assets/blender/modular_architecture/SFA_ModularKit.blend")
bpy.ops.wm.save_as_mainfile(filepath=out)
print("KIT SAVED", out, "pieces", len(PIECES))
if "--render" in sys.argv:
    render.setup("nexus", samples=20, res=(1600, 900))
    cam = render.camera("CAM_KitSheet", (150, -330, 160), (150, -95, 0), lens=30)
    render.still(cam, os.path.join(ROOT, "assets/previews/kit_sheet.png"))

"""All-characters comparison renders (lineup, silhouette lineup, 3/4 lineup) with a 5.5-stud player proxy.

  python3 tools/blender/characters/render_lineup.py
Writes assets/previews/characters/lineup_{front,silhouette,hero}.png
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "tools/blender"), HERE]

import bpy  # noqa: E402
from mathutils import Vector as V  # noqa: E402
from sfa.core import reset  # noqa: E402
from sfa_char import previews, stage  # noqa: E402

ORDER = ["echo", "prototype_01", "abyss_seek", "gravox", "nexus", "clarion", "geminix", "dreamforge"]
GAP = 3.4


def main():
    reset(7)
    n = len(ORDER)
    for i, key in enumerate(ORDER):
        D = importlib.import_module(f"sfa_char.design_{key}")
        c = D.build()
        x = (i - (n - 1) / 2) * GAP
        for ob in bpy.data.objects:
            if (ob.name.startswith(f"CH_{c.cid}_") or ob.name.startswith(f"ATT_{c.cid}_")) and ob.parent is None:
                ob.location.x += x
    coll = bpy.data.collections.new("LINEUP_Presentation")
    bpy.context.scene.collection.children.link(coll)
    stage.build("LINEUP", 16.0, "legendary", "#5AE8FF", coll)
    for ob in bpy.data.objects:
        if ob.name.startswith("PRES_Stage_Ring") or ob.name.startswith("PRES_Stage_Tick") or ob.name.startswith("PRES_Stage_Plinth"):
            ob.hide_render = True
    px = previews.player_proxy()
    for o in px:
        o.location.x += -((n - 1) / 2 + 1) * GAP
    out = os.path.join(ROOT, "assets/previews/characters")
    previews.setup(16, (2400, 800))
    W = (n + 1) * GAP
    mid = V((-GAP / 2, 0, 3.8))
    previews.shot(os.path.join(out, "lineup_front.png"), (mid.x, 60, mid.z), mid, ortho=W * 1.02)
    previews.shot(os.path.join(out, "lineup_hero.png"), (mid.x + 12, 50, 7.5), mid + V((0, 0, -0.6)), 50)
    previews.silhouette(True)
    previews.shot(os.path.join(out, "lineup_silhouette.png"), (mid.x, 60, mid.z), mid, ortho=W * 1.02)
    previews.silhouette(False)


if __name__ == "__main__":
    main()

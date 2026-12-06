"""Build one Phase 02 character deterministically, then optionally render previews, run the rig check and export.

  python3 tools/blender/characters/build_character.py nexus --render all --samples 16 --rig --export
  python3 tools/blender/characters/build_character.py nexus --stage 2 --render quick

Outputs:
  assets/blender/characters/<id>/<id>[_s<stage>].blend
  assets/previews/characters/<id>/*.png|gif
  assets/exports/characters/<ID>/*.fbx, assets/exports/textures/characters/<ID>/*.png
  assets/manifests/characters/<ID>.json (+ <ID>_rigcheck.json)
"""
import argparse
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "tools/blender"), HERE]

import bpy  # noqa: E402
from sfa.core import reset  # noqa: E402
from sfa_char import geo, mats, previews, rig, stage  # noqa: E402

DESIGNS = {"nexus": "design_nexus", "clarion": "design_clarion", "geminix": "design_geminix", "gravox": "design_gravox",
           "abyss_seek": "design_abyss_seek", "dreamforge": "design_dreamforge", "echo": "design_echo",
           "prototype_01": "design_prototype_01"}


def tris_of(cid):
    return sum(geo.tri_count(o) for o in bpy.data.objects
               if o.type == "MESH" and o.name.startswith(f"CH_{cid}_") and not o.hide_render)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("char", choices=sorted(DESIGNS))
    ap.add_argument("--stage", type=int, default=1, help="evolution stage to show (1 = base)")
    ap.add_argument("--render", choices=["none", "quick", "all"], default="none")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--res", type=int, default=1000)
    ap.add_argument("--rarity", default=None)
    ap.add_argument("--mutation", default="standard", choices=sorted(mats.MUTATIONS))
    ap.add_argument("--rig", action="store_true")
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--no-save", action="store_true")
    a = ap.parse_args(argv)

    D = importlib.import_module(f"sfa_char.{DESIGNS[a.char]}")
    reset(7)
    c = D.build(stage=a.stage) if "stage" in D.build.__code__.co_varnames else D.build()
    if a.mutation != "standard":
        mats.build(c.cid, D.PALETTE, a.mutation)
    meta = D.META
    print(f"[{c.cid}] stage {a.stage} objects={len([o for o in bpy.data.objects if o.name.startswith('CH_')])} tris(source)={tris_of(c.cid)}")
    stage.build(c.cid, c.H, a.rarity or meta["rarity"], D.PALETTE["accent"][1], c.colls["Presentation"])
    arm = rig.build_armature(c)
    rig.parent_parts(c, arm)
    suffix = "" if a.stage == 1 else f"_s{a.stage}"
    if a.mutation != "standard":
        suffix += f"_{a.mutation}"
    if not a.no_save:
        bdir = os.path.join(ROOT, "assets/blender/characters", a.char)
        os.makedirs(bdir, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(bdir, f"{a.char}{suffix}.blend"), compress=True)
    pdir = os.path.join(ROOT, "assets/previews/characters", a.char)
    if a.rig:
        rep = rig.clearance_check(c, arm)
        mdir = os.path.join(ROOT, "assets/manifests/characters")
        os.makedirs(mdir, exist_ok=True)
        json.dump(rep, open(os.path.join(mdir, f"{c.cid}_rigcheck.json"), "w"), indent=1)
        print("[rig] neutral overlap pairs", rep["neutral_overlap_pairs"],
              {k: len(v) for k, v in rep["poses"].items()})
        # one articulation pose render for visual inspection
        if a.render != "none":
            rig.set_pose(arm, rig.POSES["arms_forward"] | rig.POSES["knee_bend"])
            previews.setup(a.samples, (a.res, a.res))
            H = c.H
            previews.shot(os.path.join(pdir, f"{a.char}_pose_test.png"), (H * 1.4, H * 1.7, H * 0.6), (0, 0, H * 0.5), 50)
            rig.set_pose(arm, None)
    if a.render != "none":
        views = previews.VIEWS if a.render == "all" else ["front_ortho", "hero_34", "rear_ortho", "helmet"]
        tag = suffix.lstrip("_")
        out = pdir if not tag else os.path.join(pdir, tag)
        paths = previews.render_set(c, out, views, a.samples, a.res)
        previews.contact_sheet(paths, os.path.join(out, f"{a.char}{suffix}_sheet.png"))
        print("[render]", len(paths), "->", out)
    if a.export:
        from sfa_char import export
        rig.set_pose(arm, None)
        man = export.export(c, D.PALETTE, ROOT, meta["tier"], a.stage, mutations=tuple(sorted(mats.MUTATIONS)))
        print(f"[export] {len(man['parts'])} parts, {man['export_tris']} tris (budget {man['budget_tris']}, source {man['source_tris']})")


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)

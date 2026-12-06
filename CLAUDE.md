# Snipe For AI — The Singularity

Roblox game. Players hunt, snipe and capture AI characters (parody person-characters, never real company
logos or branding), train them, and travel through the Grand Dimension Gate to conquer other dimensions.

Phase 01 (this repo state) = world creation, environment modelling and cinematic foundation. **No gameplay
systems** (sniping, capture, combat, roster, monetisation) exist yet — do not add them without a phase brief.

## Layout

| Path | What |
|---|---|
| `tools/blender/sfa/` | Procedural world library (bpy). `core` geometry, `kit` modular pieces, `materials` palette, `nexus` / `gate` / `forgotten` worlds, `cinematics`, `markers`, `render`, `scale` |
| `tools/blender/build_*.py` | Deterministic world builds → `assets/blender/worlds/**.blend` (+ `--render all` previews) |
| `tools/blender/export_roblox.py` | Validation + FBX per module + collision proxies + manifests |
| `tools/blender/render_cinematic.py` | Low-res cinematic preview → `assets/previews/cinematics/*.mp4` |
| `tools/validation/validate_world.py` | Tri / size / naming / marker checks |
| `tools/roblox/gen_luau.py` | Manifests → `src/shared/Generated/*.luau` |
| `assets/manifests/` | JSON source of truth consumed by the Roblox runtime |
| `src/` | Rojo project (`default.project.json`): `shared`, `server`, `client` |
| `documentation/` | World / art / pipeline / cinematic bibles, budget, roadmap, changelog |

## Commands

```bash
pip install bpy            # Blender-as-a-module (already done in the dev container); Cycles CPU only headless
python3 tools/blender/build_kit.py
python3 tools/blender/build_nexus_prime.py --render all --samples 16
python3 tools/blender/build_forgotten_network.py --render all --samples 16
python3 tools/blender/export_roblox.py nexus
python3 tools/blender/export_roblox.py forgotten
python3 tools/blender/render_cinematic.py nexus 05
python3 tools/roblox/gen_luau.py
```

Order matters: build → export (writes manifests) → gen_luau.

## Rules

- 1 Blender unit = 1 stud. Blender Z-up → Roblox `(x, z, -y)`. Use `sfa.markers.to_roblox`.
- Object prefixes: `SM_` static, `ANIM_` animated, `PIVOT_`, `COL_`, `MK_<TYPE>_<Zone>_<Id>`, `CAM_`, `LGT_`, `FX_`, `REF_`.
  The validator fails on anything else.
- Per mesh: ≤ 20,000 tris and ≤ 2048 studs on every axis (backdrops are rebuilt in Roblox instead).
- Builds must stay deterministic (`reset(seed)`), never hand-edit the generated `.blend` or `src/shared/Generated`.
- `mk()` reserves the parameter names `kind` and `size`; pass other prop names.
- Timeline markers bind cameras: always unbind them before setting `scene.camera` (see `render.still`).
- Never fabricate Roblox asset IDs, and never claim anything was imported / published / playtested unless it was.
- No real AI-company names, logos or marks. Parody names only. No Toolbox models.

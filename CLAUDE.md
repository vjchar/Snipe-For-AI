# Snipe For AI — The Singularity

Roblox game. Players hunt, snipe and capture AI characters (parody person-characters, never real company
logos or branding), train them, and travel through the Grand Dimension Gate to conquer other dimensions.

Phase 01 = world creation, environment modelling and cinematic foundation. Phase 02 = premium AI character
modelling, evolution architecture, character registry and character cinematics (8 characters built, 20 registered).
**Two tracks.** The *simulator* (Snipe for AI, standalone, ships first: `simulator.project.json`, `src/simulator/`)
is built in numbered "Simulator Phases", each one approved before the next. The *RPG* (The Singularity) is the later
expansion and owns the Blender worlds and characters above. **No gameplay systems** exist in either track yet:
add them only from a phase brief, and stop at the end of each phase.

## Layout

| Path | What |
|---|---|
| `tools/blender/sfa/` | Procedural world library (bpy). `core` geometry, `kit` modular pieces, `materials` palette, `nexus` / `gate` / `forgotten` worlds, `cinematics`, `markers`, `render`, `scale` |
| `tools/blender/build_*.py` | Deterministic world builds → `assets/blender/worlds/**.blend` (+ `--render all` previews) |
| `tools/blender/export_roblox.py` | Validation + FBX per module + collision proxies + manifests |
| `tools/blender/render_cinematic.py` | Low-res cinematic preview → `assets/previews/cinematics/*.mp4` |
| `tools/validation/validate_world.py` | Tri / size / naming / marker checks |
| `tools/roblox/gen_luau.py` | Manifests → `src/shared/Generated/*.luau` |
| `tools/blender/characters/sfa_char/` | Character toolkit: `geo`, `skeleton`, `humanoid`, `parts`, `mats`, `stage`, `previews`, `rig`, `export`, `design_<id>` |
| `tools/blender/characters/build_character.py` | One character → `.blend`, previews, rig check, FBX/atlas export, manifest |
| `tools/blender/characters/roster.py` | 20-character registry → `assets/manifests/characters/registry.json` |
| `tools/blender/characters/render_character_cinematic.py` | Character cinematics A–E (timelines; renders A, E) |
| `tools/validation/validate_characters.py` | Character export checks → `documentation/CHARACTER_STATUS.md` |
| `src/shared/characters/` | Character `Types`, `CharacterRegistry`, `CharacterAssembler` (Definition vs OwnedCharacter) |
| `assets/manifests/` | JSON source of truth consumed by the Roblox runtime |
| `src/` | Rojo project (`default.project.json`): `shared`, `server`, `client` |
| `simulator.project.json`, `src/simulator/` | Simulator place: `shared/Config` (all tunables), `shared/Map/MapLayout` (pure), `server/Map/MapBuilder` |
| `tests/simulator/` | Lune checks for simulator logic |
| `tools/roblox/build_sim_place.sh` | Simulator map pipeline: checks → layout JSON → Blender master map + FBX (`tools/blender/build_sim_map.py`) → `rojo build` + baked map |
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
python3 tools/blender/characters/build_character.py nexus --render all --samples 16 --rig --export
python3 tools/blender/characters/build_character.py nexus --stage 2 --render all
python3 tools/blender/characters/roster.py
python3 tools/blender/characters/render_character_cinematic.py A E
python3 tools/validation/validate_characters.py
python3 tools/roblox/gen_luau.py
# simulator (needs lune + rojo: cargo install lune rojo --locked)
lune run tests/simulator/map_layout.spec
tools/roblox/build_sim_place.sh [--render]
```

Order matters: build → export (writes manifests) → roster → gen_luau. Characters: build_character → validate_characters.

## Rules

- 1 Blender unit = 1 stud. Blender Z-up → Roblox `(x, z, -y)`. Use `sfa.markers.to_roblox`.
- Object prefixes: `SM_` static, `ANIM_` animated, `PIVOT_`, `COL_`, `MK_<TYPE>_<Zone>_<Id>`, `CAM_`, `LGT_`, `FX_`, `REF_`.
  The world validator fails on anything else (characters use their own prefixes, below).
- Per mesh: ≤ 20,000 tris and ≤ 2048 studs on every axis (backdrops are rebuilt in Roblox instead).
- Builds must stay deterministic (`reset(seed)`), never hand-edit the generated `.blend` or `src/shared/Generated`.
- Characters: `CH_<ID>_<Part>` source parts (props `bone`/`layer`/`stage`), `ATT_<ID>_<Name>` sockets, `RIG_<ID>`,
  `PRES_*` showcase objects, exports `<ID>_<Bone>[_Glow][_LODn]`. Face +Y in Blender; left = -X; mirror with s=±1.
- Character budgets (export, incl. glow): starter 5k, standard 8k, hero 15k, mythic 20k. Glow roles (energy/visor/holo)
  stay separate meshes. Evolution parts go on the Evolution layer tagged `stage=n`; never edit base parts for a stage.
- Real AI products are design inspirations only: never in runtime data, never logos/marks/colour identities.
- `mk()` reserves the parameter names `kind` and `size`; pass other prop names.
- Timeline markers bind cameras: always unbind them before setting `scene.camera` (see `render.still`).
- Never fabricate Roblox asset IDs, and never claim anything was imported / published / playtested unless it was.
- No real AI-company names, logos or marks. Parody names only. No Toolbox models.
- Simulator: every tunable number lives in a `src/simulator/shared/Config` module; keep layout and game logic pure
  (testable under Lune) and keep Instances in thin builders. The simulator map is generated: edit `MapConfig`, never the map, the master `.blend` or its FBX.
- Do not use ForgeGUI. Simulator: no size variations without approval; one-hit captures, never health bars.

# Asset Pipeline

```
sfa library (python/bpy) ──build_*.py──▶ .blend + previews
                          ──export_roblox.py──▶ validation JSON, FBX per module, COL FBX, manifests
manifests ──gen_luau.py──▶ src/shared/Generated/*.luau ──Rojo──▶ Roblox place
FBX ──(manual) Studio 3D Importer──▶ Workspace.<World>.<Module>
```

## 1. Build
`python3 tools/blender/build_nexus_prime.py` and `build_forgotten_network.py`. Builds are deterministic, so a rebuild overwrites the `.blend`. Never edit the `.blend` by hand. Change the `sfa` code and rebuild instead.

## 2. Validate and export
`python3 tools/blender/export_roblox.py nexus|forgotten` writes:

| Output | Content |
|---|---|
| `assets/manifests/<World>_validation.json` | Errors and warnings (tris ≤ 20k, size ≤ 2048, prefixes, materials, required markers, budget) |
| `assets/exports/worlds/<World>/<Module>.fbx` | Render meshes of one module, triangulated, modifiers applied, no animation |
| `assets/exports/worlds/<World>/<Module>_COL.fbx` | Convex-hull collision proxies for walkable surfaces (≤ ~256 tris each) |
| `<World>_assets.json` | Per mesh: module, tris, size, position, Roblox material, CanCollide, CollisionFidelity, RenderFidelity |
| `<World>_markers.json` | Every `MK_` empty in Roblox space with its custom properties |
| `<World>_pivots.json` | `ANIM_` parts and `PIVOT_` empties (rotation centres) |
| `<World>_streaming.json` | Streaming zones and the suggested ModelStreamingMode |
| `<World>_cinematics.json` | Camera keys, events, storyboard, accessibility rules |
| `gate_animation_spec.json`, `hq_placement.json`, `materials.json`, `world_registry.json` | |

FBX settings: Y up, −Z forward, unit scale applied (`FBX_SCALE_UNITS`), so 1 Blender unit = 1 stud as long as the importer scale is right (see below).

## 3. Generate Luau
`python3 tools/roblox/gen_luau.py`, then `rojo serve` (Rojo is not installed in this container).

## 4. Import into Roblox Studio (manual, not yet performed)
1. Open the place and connect Rojo (`default.project.json`).
2. **File → Import 3D**, one FBX per module. In the importer:
   - Check the **Scale Unit / file dimensions** shown. The target is 1 Blender unit = 1 stud: the plaza is 300 studs across and the gate rings are 140 studs. If Studio reports metres and rescales (≈ 3.57×), set the unit so that the plaza reads 300 studs. **This has not been verified in Studio yet.**
   - Turn off "Anchored = false" defaults. All world parts are anchored.
   - Keep the world position, because the FBX meshes carry their world placement.
3. Parent imports as `Workspace.<World>.<Module>`. The gate goes in `Workspace.NexusPrime.DimensionGate` (Static plus Animated FBX).
4. Import `*_COL.fbx` too. Set those MeshParts to `Transparency = 1`, `CanCollide = true`, `CollisionFidelity = PreciseConvexDecomposition`. Set the render meshes they cover to `CanCollide = false` (see `collision_proxy` in `<World>_assets.json`).
5. Apply the materials from `materials.json` (Roblox material plus colour). FBX materials only carry colour.
6. Import `03_HQDistrict_HQ_Template_A.fbx` a second time into `ServerStorage.SFA_Templates.HQ_Template_A` as a Model. `WorldAssembler.placeHQTemplates()` clones it onto plots 2–8.
7. Play. The server builds markers and backdrops and applies lighting. The client starts the gate animator and plays the arrival cinematic. In Studio, set `Workspace` attribute `SFA_DebugGate = "open"` to preview the gate sequence.

Upload, publishing, asset IDs and playtesting are all still to do. No asset IDs exist in this repo, on purpose.

## Backdrops
`SM_CloudSea` (9000 studs) and `SM_FN_Abyss` (6000 studs) exceed the 2048-stud MeshPart limit. They are not exported. `WorldAssembler.buildBackdrop` rebuilds them from 2000-stud tiles, and adds Terrain `Clouds` for the hub.

## Animated environment parts
FBX carries no animation for Roblox environment meshes. Every `ANIM_` object is re-animated at runtime from data:
- The gate: `GateSpec` with `GateAnimator` and `GateController`.
- The reactor rings, elevators, doors and outpost restore are listed in `<World>_pivots.json`. Their runtime scripts are Phase 02 work (the Blender keyframes are the reference).

## 5. Characters (Phase 02)
1. **Build.** `python3 tools/blender/characters/build_character.py <id> --render all --rig --export`.
   - It writes:
     - `assets/blender/characters/<id>/<id>.blend` (layered collections, R15 test armature, showcase stage).
     - Previews in `assets/previews/characters/<id>/`.
     - The rig check `assets/manifests/characters/<ID>_rigcheck.json`.
     - The export.
   - `--stage n` builds an evolution stage. `--mutation golden` re-materials the source.
2. **Export.** This is automatic with `--export`:
   - Per R15 bone, `<ID>_<Bone>.fbx` (SurfaceAppearance mesh) and `<ID>_<Bone>_Glow.fbx` (Neon).
   - LOD1/LOD2 FBX files.
   - 4×4 swatch atlases per mutation in `assets/exports/textures/characters/<ID>/`.
   - The manifest `assets/manifests/characters/<ID>.json`. It holds parts with centres and sizes, the R15 joints with
     parents, attachments, collision boxes, materials per mutation, and status flags. `asset_id` stays `null` until a
     human uploads.
3. **Validate.** `python3 tools/validation/validate_characters.py` regenerates `CHARACTER_STATUS.md`.
4. **Registry and Luau.**
   - `python3 tools/blender/characters/roster.py`.
   - Then `python3 tools/roblox/gen_luau.py`, which writes `CharacterRegistryData.luau` and `Character_<ID>.luau`.
5. **Studio import.** Manual; not yet performed.
   - Import each `<ID>_*.fbx` (LOD0) with the 3D Importer into `ReplicatedStorage.CharacterMeshes.<ID>`. Keep the
     part names.
   - Upload the three atlas PNGs and add a SurfaceAppearance (ColorMap / MetalnessMap / RoughnessMap) to each non-Glow
     MeshPart.
   - Set `_Glow` parts to Neon, using the role colour from the manifest.
   - `CharacterAssembler.build(CharacterRegistry.model("nexus"))` then creates the Model with Motor6Ds and attachments.
   - Record the uploaded MeshIds and TextureIds in the manifest by hand only after uploading. Never invent IDs.

### Studio setup script for characters
`python3 tools/roblox/gen_character_setup.py` writes `tools/roblox/StudioSetup_Characters.luau`. Re-run the
generator whenever character exports change.

1. In Studio, use **File → Import 3D** to import the LOD0 FBX files from `assets/exports/characters/<ID>/`. Select
   the files without `_LOD1` / `_LOD2`. Several can be selected at once.
2. Point the camera at an open spot.
3. Paste the whole script into **View → Command Bar** and press Enter.

The script then:
- groups each character under `Workspace.SFA_Characters.<ID>` and places its parts;
- sets glow parts to Neon;
- builds the R15 Motor6D rig with an AnimationController, adds the attachments and a name label;
- lines the characters up facing the camera.

Without atlas ids, parts get a flat fallback colour. To use the real swatch colours, upload
`<ID>_standard_color/metal/rough.png` (Asset Manager → Import), paste the ids into the script's `ATLAS` table, and
run it again. The script is untested in Studio so far.

# Material Library

Defined in `tools/blender/characters/sfa_char/mats.py`. Each character has a palette mapping 12 stable roles to a
library type and a hex colour. The roles are armor, armor2, metal, body, joint, accent, energy, visor, holo, crystal,
dark and trim.

## Library types
| Type | Blender preview shader | Roblox runtime |
|---|---|---|
| ceramic | low-rough dielectric + clearcoat + noise bump | SurfaceAppearance (metal 0, rough 0.30) |
| brushed | metallic + anisotropy + fine noise | SurfaceAppearance (1.0, 0.34) |
| polished | metallic, low roughness | SurfaceAppearance (1.0, 0.12) |
| graphite | weave micro-bump composite | SurfaceAppearance (0.25, 0.48) |
| steel | industrial metal | SurfaceAppearance (0.85, 0.45) |
| joint | dark actuator metal | SurfaceAppearance (0.6, 0.55) |
| energy | emission 9 | **Neon** MeshPart (+ Bloom) |
| visor | emission + wave scanlines | **Neon** |
| holo | emission + alpha | **ForceField** |
| damaged | voronoi scratches | SurfaceAppearance (0.8, 0.62) |
| corrupted | emissive cracks | SurfaceAppearance (0.7, 0.4) |
| crystal | transmission + faint emission | **Glass** |
| celestial | clearcoat alloy + faint glow | SurfaceAppearance (0.4, 0.18) |

Procedural Blender detail (noise, scratches, scanlines) does **not** transfer to Roblox. The runtime keeps the
colour, metalness and roughness of each role.

## Atlas
- Every export writes three textures per character and mutation, as 256 px 4×4 swatch atlases (64 px cells, cell =
  role index):
  - `assets/exports/textures/characters/<ID>/<ID>_<mutation>_color.png`
  - `..._metal.png`
  - `..._rough.png`
- Exported UVs collapse each face onto its role's cell centre. Re-skinning a character is therefore a texture swap.
- Recreate in Studio as a SurfaceAppearance with ColorMap, MetalnessMap and RoughnessMap.

## Mutations
`standard`, `chrome`, `golden`, `neon`, `glitched`, `corrupted`, `celestial`, `quantum`, `singularity`:
- Each is a role-rewrite function. The palette goes in and a new palette comes out.
- A mutation produces Blender materials in place (`build_character.py --mutation golden`).
- It also produces runtime specs and atlases. All nine are exported for every built character.

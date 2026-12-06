# Changelog

## 0.2.0 (Phase 02): Premium AI characters, evolution architecture, character registry
### Added
- `tools/blender/characters/sfa_char/`: character toolkit.
  - Superellipse loft and shell geometry, R15 skeleton and rig families, generic mechanical humanoid with
    articulated hands, shared signature parts.
  - Material library with 9 mutations, showcase stage with 10 rarity presets, 14-view preview renderer.
  - R15 test armature with 8-pose clearance check, game-ready exporter (per-bone FBX, glow split, swatch atlas,
    decimate to budget, LOD1/LOD2, collision boxes, manifest).
- Eight characters modeled, rendered and exported:
  - NEXUS (flagship, plus a Stage II prototype and Stage III concept geometry);
  - CLARION, GEMINIX, GRAVOX, ABYSS-SEEK, DREAMFORGE (floating rig), ECHO (compact), PROTOTYPE-01.
- 20-character registry (`AI_0001`…, capacity 9999).
- Luau: `Types` (Definition vs OwnedCharacter), `CharacterRegistry`, `CharacterAssembler`; generated
  `CharacterRegistryData` and `Character_<ID>`.
- Character cinematics A–E as timelines. A and E rendered as low-res previews.
- `tools/validation/validate_characters.py` and the generated `CHARACTER_STATUS.md`.
- New docs: CHARACTER_BIBLE, CHARACTER_ROSTER, CHARACTER_MODELING_STANDARDS, EVOLUTION_DESIGN, MATERIAL_LIBRARY,
  ANIMATION_BIBLE.
### Known gaps
- Nothing uploaded, imported into Studio or playtested.
- No Roblox asset IDs exist.
- 12 roster characters are registered but not modeled.
- Animation is Phase 03; the rig check uses test rotations only.
- Exported meshes are uniformly decimated. A hand-made low-poly pass would beat automatic decimation.

## 0.1.0 (Phase 01): World foundation
### Added
- `tools/blender/sfa`: deterministic procedural world library (geometry, modular kit, palette, markers, cinematics, render).
- Nexus Prime: plaza (reactor, monument, spawn), containment district (Sector 1 Prototype Lab detailed, sectors 2–6 gated), HQ district (8 plots, detailed template A), Academy, Arsenal, Evolution Sanctuary, Archive, Command Center, Grand Dimension Gate (7 states), skyline. 1319 objects, 185 markers.
- The Forgotten Network: arrival zone, industrial district, 6-room reactor dungeon, Rogue Titan arena (doors, dropping floor, reactor), conquerable outpost (corrupted → restored). 940 objects, 79 markers.
- Modular kit blend and contact sheet.
- 8 cinematic timelines. Rendered previews for 01 (Arrival) and 05 (Gate Activation).
- Preview stills: 14 Nexus Prime and 7 Forgotten Network.
- Roblox export: FBX per module, collision-proxy FBX, asset, marker, pivot, streaming, cinematic, gate and HQ manifests, validation reports.
- Rojo project: WorldRegistry (hub + 12 dimensions), generated data modules, WorldAssembler, GateController, LightingController, GateAnimator, CinematicPlayer with accessibility options.
### Fixed during the phase
- Preview renders were all captured from the cinematic camera, because timeline markers bind cameras. `render.still` now unbinds them.
- The Forgotten Network previews were nearly black; the dusk sky and sun were raised.
### Known gaps
- Nothing has been imported into Roblox Studio, published, or playtested.
- Luau was not type-checked or linted (no Luau toolchain in the build container).

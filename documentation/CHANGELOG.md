# Changelog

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

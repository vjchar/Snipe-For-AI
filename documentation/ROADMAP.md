# Roadmap

## Phase 01: World creation, environment, cinematic foundation (this phase)
Done (in Blender, in this repo): Nexus Prime and Forgotten Network built procedurally, modular kit, gate with 7 animation states, outpost and arena animations, 8 cinematic timelines, previews for 01 and 05, FBX export with collision proxies and manifests, validation, a Rojo runtime skeleton (assembler, gate controller and animator, cinematic player, lighting), and docs.
Not done: Studio import, publishing, playtesting, in-engine performance capture.

## Phase 02: Studio integration and vertical-slice traversal
- Import all modules (ASSET_PIPELINE.md §4), verify scale and collision, and tune materials and lighting in Studio.
- Runtime scripts for the reactor, elevators, doors and outpost restore from `*_pivots.json`.
- Playtest the walk times, the arrival cinematic, and the gate in Studio. Capture MicroProfiler numbers into PERFORMANCE_BUDGET.md.
- Teleport between places (Nexus Prime ↔ Forgotten Network) via TeleportService.

## Phase 03: Core loop v1 (Discover → Capture)
- Sniping, AI spawning on `AISPAWN` / `AIROUTE` markers, capture at `CAPTURE`. First AI characters (parody personas) as R15 rigs.
- Server-authoritative remotes, DataStore profile with session locking.

## Phase 04: Train / Squad / Battle
- Academy and HQ training, squad formation, Forgotten Network dungeon encounters, Rogue Titan boss.

## Phase 05+: Dimensions 3–12, evolution, live-ops
Build order follows `world_registry.json`. Each world reuses the kit plus a world module in `tools/blender/sfa/`.

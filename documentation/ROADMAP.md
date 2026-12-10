# Roadmap

## Simulator track (Snipe for AI, ships first)
The standalone sniping and AI-collecting simulator is built first, one approved phase at a time. The Singularity
RPG (the phases below) becomes its biggest later expansion, and the simulator stays playable alongside it.
- **Simulator Phase 1: foundational map.** Roblox greybox plus Blender master map, built and checked offline; awaiting a Studio playtest and approval. See [[SIM_PHASE1_MAP]].
- Next phases only start on an explicit brief. The target prototype is the Scrapyard, one base, 3 AI, the Rusted Sniper,
  range training, one-hit capture, basic resistance, 3 workstations, manual credits, the Energy Core, the Luck Reactor
  and saved data.

## RPG track (The Singularity)

## Phase 01: World creation, environment, cinematic foundation (this phase)
Done (in Blender, in this repo): Nexus Prime and Forgotten Network built procedurally, modular kit, gate with 7 animation states, outpost and arena animations, 8 cinematic timelines, previews for 01 and 05, FBX export with collision proxies and manifests, validation, a Rojo runtime skeleton (assembler, gate controller and animator, cinematic player, lighting), and docs.
Not done: Studio import, publishing, playtesting, in-engine performance capture.

## Phase 02: Premium AI characters (done in Blender, this repo)
Done: character toolkit; 8 characters modeled, rendered and exported; NEXUS Stage II prototype and Stage III concept;
20-entry registry; mutations and atlases; rig prep and clearance check; cinematics A–E timelines (A and E rendered);
Luau types, registry and assembler; docs.
Not done:
- Studio import, uploads and asset IDs.
- Hand-optimised low-poly meshes.
- Stages IV–V geometry.
- 12 remaining roster models.
- Cinematics B–D renders.

## Phase 02b: Studio integration and vertical-slice traversal (worlds + characters)
- Import all modules (ASSET_PIPELINE.md §4), verify scale and collision, and tune materials and lighting in Studio.
- Runtime scripts for the reactor, elevators, doors and outpost restore from `*_pivots.json`.
- Playtest the walk times, the arrival cinematic, and the gate in Studio. Capture MicroProfiler numbers into PERFORMANCE_BUDGET.md.
- Teleport between places (Nexus Prime ↔ Forgotten Network) via TeleportService.

## Phase 03: Core loop v1 (Discover → Capture)
- Sniping, AI spawning on `AISPAWN` / `AIROUTE` markers, capture at `CAPTURE`. Characters from the Phase 02 registry (R15 rigs, assembled by CharacterAssembler); author the animation set in ANIMATION_BIBLE.md.
- Server-authoritative remotes, DataStore profile with session locking.

## Phase 04: Train / Squad / Battle
- Academy and HQ training, squad formation, Forgotten Network dungeon encounters, Rogue Titan boss.

## Phase 05+: Dimensions 3–12, evolution, live-ops
Build order follows `world_registry.json`. Each world reuses the kit plus a world module in `tools/blender/sfa/`.

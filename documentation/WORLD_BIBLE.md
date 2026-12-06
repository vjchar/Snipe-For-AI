# World Bible

## Core loop and where it happens

Discover → Hunt → Snipe → Capture → Decode → Train → Specialize → Squad → Travel → Battle → Conquer → Rewards → Evolve

| Loop step | Location (Nexus Prime unless noted) |
|---|---|
| Discover / Hunt / Snipe / Capture | AI Containment District — Sector 1 Prototype Laboratory (sectors 2–6 gated) |
| Decode | AI Archive (6 intelligence categories) |
| Train / Specialize | Neural Academy, Commander HQ training room |
| Squad | Commander HQ, Gate deployment platform |
| Travel | Grand Dimension Gate |
| Battle / Conquer | Dimension worlds (Forgotten Network first): dungeon, Rogue Titan arena, outpost |
| Rewards / Evolve | Technology Arsenal, Evolution Sanctuary |

## World 1 — Nexus Prime (hub)

A pearl-white floating capital above a cloud sea. Graphite structure, cyan energy. Everything radiates from the
central plaza; every core facility is ≤ 400 studs walk (≈ 25 s at WalkSpeed 16) or one fast-travel pad away.

| District | Blender collection | Position (Blender XY) | Notes |
|---|---|---|---|
| Central Plaza | `01_Plaza` | (0, 0), r = 150 | Spawn (0, −112), animated reactor, title monument, 4 arches, skyway (z 26), elevators, 8 holo signs |
| AI Containment District | `02_Containment` | x −330 → −1080, width 320 | Sector 1 Prototype Lab fully detailed: observation deck z≈30, 3 snipe lanes (y −80/0/80), scan arches, emergence chambers. Sectors 2–6: sealed gates |
| Commander HQ District | `03_HQDistrict` | x 330 → 1010, width 360 | 8 plots of 140×140. Plot 1 holds the detailed `HQ_Template_A`; plots 2–8 are pads + `hq_placement.json` |
| Neural Academy | `04_NeuralAcademy` | 225°, 470 | |
| Technology Arsenal | `05_Arsenal` | 270°, 420 | |
| Evolution Sanctuary | `06_EvolutionSanctuary` | 315°, 470 | |
| AI Archive | `07_Archive` | 135°, 470 | 6 intelligence categories |
| Grand Dimension Gate | `08_DimensionGate` | 90°, 600 | 140-stud rings, centre z 100. 7 animation states |
| Central Command Center | `09_CommandCenter` | 45°, 470 | |
| Skyline | `10_Skyline` | ring beyond 1000 | Visual only, Performance render fidelity, no collision |

### Containment sectors (progression)
1. Prototype Laboratory (built) · 2. Industrial Intelligence Factory · 3. Cyber Intelligence District ·
4–6 further sectors. Sectors 2–6 exist as entrance gates and boundaries only.

### Grand Dimension Gate states
| State | Seconds | What happens |
|---|---|---|
| standby | 0–1.0 (loop) | Outer ring idles, energy low |
| activation | 1.0–2.5 | Clamps retract, beacons start |
| ring_rotation | 2.5–4.5 | Rings accelerate, counter-rotate |
| energy_buildup | 4.5–6.25 | Generators charge |
| portal_opening | 6.25–7.5 | Portal disc scales 0 → 1 |
| active | 7.5–10 (loop) | Full swirl |
| shutdown | 10–12 | Spin down, portal collapses |

Exact numbers: `assets/manifests/gate_animation_spec.json`.

## World 2 — The Forgotten Network

An abandoned industrial data-grid under a burnt-orange sky, eaten by violet corruption.

| Zone | Collection | Position (Blender XY) |
|---|---|---|
| Arrival zone | `01_ArrivalZone` | (0, 0) |
| Industrial district | `02_IndustrialDistrict` | around (0, 360) |
| Corrupted reactor facility (dungeon, 6 rooms) | `03_ReactorFacility` | (480, 380) |
| Rogue Titan arena (240 diameter, colossal doors, dropping floor segments) | `04_RogueTitanArena` | (0, 900) |
| Conquerable resource outpost (corrupted → restored animation) | `05_ResourceOutpost` | (−470, 330) |

Boss logic is out of scope. The arena only has markers (`BOSS`, `SQUAD`, `CAM`, `EVENT`) and animations.

## Dimension registry

Twelve dimensions after the hub (`assets/manifests/world_registry.json`, `src/shared/WorldRegistry.luau`):
Forgotten Network (built), Cybernetic Metropolis, Frozen Mainframe, Toxic Protocol, Inferno Dimension,
Orbital Intelligence Station, The Drowned Network, Mechanical Abyss, Chronos Dimension,
Celestial Intelligence Realm, The Forbidden Server, The Singularity. Only the first is built.

## Scale standards (studs)

| Item | Value |
|---|---|
| Player | 5.5 |
| AI small / standard / heavy | 5 / 6.5 / 10 |
| Boss (Rogue Titan) | 70 |
| Doors standard / large / colossal | 10×14 / 24×30 / 80×110 |
| Corridor | 14 wide × 20 high |
| Step / railing | 1 / 3.5 |
| Snipe lanes | 150 – 600 |
| Max core walk | 400 |

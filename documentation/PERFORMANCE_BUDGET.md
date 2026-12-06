# Performance Budget

Targets assume StreamingEnabled and mid-range mobile as the floor device.

## Hard limits (enforced by `tools/validation/validate_world.py`)
| Limit | Value | Status |
|---|---|---|
| Triangles per mesh | ≤ 20,000 | Pass. Largest: SM_Arsenal_Title at 8,532 |
| MeshPart dimension | ≤ 2048 studs | Pass. The two backdrop planes are rebuilt in Roblox instead |
| Object naming | allowed prefixes only | Pass |
| Required markers | per world | Pass |

## World budgets
| World | Budget (scene tris / objects) | Measured (Phase 01) |
|---|---|---|
| Nexus Prime | 1.5 M / 2500 | 472 k tris (250 k unique mesh data, the rest instanced kit pieces), 1319 objects, 1102 meshes |
| Forgotten Network | 1.0 M / 1800 | 258 k tris, 940 objects |

## Per-module triangles (render meshes exported)
| Nexus Prime module | Meshes | Tris | | Forgotten module | Meshes | Tris |
|---|---|---|---|---|---|---|
| 00_Layout (platforms, bridges) | 207 | 149 k | | 00_Terrain | 501 | 107 k |
| 01_Plaza | 220 | 98 k | | 01_ArrivalZone | 23 | 6 k |
| 02_Containment | 251 | 89 k | | 02_IndustrialDistrict | 159 | 88 k |
| 03_HQDistrict (boulevard + template + 8 pads) | 87 | 33 k | | 03_ReactorFacility | 80 | 36 k |
| 04–07, 09 districts | 104 | 33 k | | 04_RogueTitanArena | 76 | 18 k |
| 08_DimensionGate (static + animated) | 137 | 29 k | | 05_ResourceOutpost | 14 | 2 k |
| 10_Skyline | 95 | 42 k | | | | |

Not measured: in-engine frame time, memory and draw calls. Those need a Studio playtest and the MicroProfiler, which have not been done.

## Rules
- Streaming: `StreamingMinRadius 256`, `StreamingTargetRadius 1024`. Plaza, layout and gate static are `Persistent`; animated gate parts are `Atomic`; everything else is `Default` (see `<World>_streaming.json`).
- Collision: walkable surfaces use hull proxies (`*_COL.fbx`). Props under 6 studs are `CanCollide = false`. Skyline has no collision.
- RenderFidelity: Precise for hero pieces (gate, reactor, monument), Performance for the skyline, towers and vehicles, Automatic for the rest.
- Neon and emissive: keep PointLights under ~40 per streamed region. Use Neon material plus Bloom instead of real lights.
- Per-frame scripts: one RenderStepped connection for the gate (client), nothing on the server per frame. Disconnect on cleanup.
- Particles (later phase): ≤ 200 live particles per effect, and rates follow the gate energy value.

## Character budgets (Phase 02)
- Export triangles per character include glow meshes:
  - starter 5,000 (Common);
  - standard 8,000;
  - hero 15,000 (Legendary);
  - mythic 20,000 (reviewed separately).
- LOD1 is 50% of LOD0 and LOD2 is 22%. Swap distances are a Phase 03 runtime decision; suggested 40 and 90 studs.
- Draw calls: about 15 MeshParts plus up to about 8 Glow parts per character, sharing one 256 px atlas set.
  - Showcase scenes can afford all of that.
  - Crowds (capture fields) should use LOD2 and merge Glow parts.
- Current per-character numbers: `CHARACTER_STATUS.md` (generated). No in-engine measurements yet; nothing has been
  imported.

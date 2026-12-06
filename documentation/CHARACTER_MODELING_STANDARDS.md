# Character Modeling Standards

## Units and orientation
- 1 Blender unit = 1 stud. Feet on Z = 0. Characters face +Y in Blender, which becomes -Z (LookVector) in Roblox.
  Mapping: `(x, z, -y)`.
- Character left = -X. Builders write one side with `s = -1` and mirror it with `s = +1` on coordinates. No negative
  object scale.
- Heights:
  - Standard: 6.8–7.4 studs.
  - Compact: 4.6.
  - Floating: 7.6.
  - A default player is about 5.5 studs. `*_scale.png` compares against a 5.5-stud proxy.

## Naming
| Prefix | Meaning |
|---|---|
| `CH_<ID>_<Part>` | source mesh part (custom props `bone`, `layer`, `stage`) |
| `ATT_<ID>_<Name>` | attachment socket (empty; props `bone`, `purpose`, extras) |
| `RIG_<ID>` | R15 test armature |
| `PRES_*` | showcase stage, lights, preview proxies |
| `<ID>_<Bone>[_Glow][_LODn]` | exported game meshes |
| `COL_<ID>_<Bone>` | collision box (manifest only) |

Collections: `<ID>` holds `<ID>_Body`, `_Armor`, `_Joints`, `_Reactor`, `_Helmet`, `_Accessories`, `_Evolution`,
`_FX_Markers`, `_Collision`, `_Rig` and `_Presentation`.

## Construction toolkit (`tools/blender/characters/sfa_char/`)
| Module | Contents |
|---|---|
| `geo` | loft / shell / shell_dir (superellipse sweeps with thickness), oriented boxes, rings, blades, tubes, octahedra, bevel and boolean modifiers |
| `skeleton` | rig families, R15 bone list, proportion presets → joint positions |
| `humanoid` | `Char` registration plus the generic mechanical body (legs, feet, arms, articulated hands, torso, spine, neck). Designs plug in through `style` hooks: chest, pauldron, helmet, reactor, back, extras. `skip` drops legs or arms (floating rig). |
| `parts` | shared signature builders (helmet shell, boolean visor, torso plates, pauldron domes, rings, lenses) |
| `mats` | material library, mutations, runtime spec |
| `stage` | showcase stage and rarity presets |
| `previews` | the 14 preview views |
| `rig` | armature, bone parenting, clearance check |
| `export` | game-ready export |
| `design_<id>` | one file per character: `PALETTE`, `H`, `META`, style functions, `build(stage)` |

Rules:
- Builds are deterministic (`reset(7)`).
- Never hand-edit generated `.blend` files.

## Budgets (game-ready export, all parts incl. glow)
| Tier | Triangles | Characters |
|---|---|---|
| starter | ≤ 5,000 | ECHO, PROTOTYPE-01 |
| standard | ≤ 8,000 | (future Rare/Epic) |
| hero | ≤ 15,000 | NEXUS, CLARION, GEMINIX, GRAVOX, ABYSS-SEEK |
| mythic | ≤ 20,000 (reviewed separately) | DREAMFORGE |

Source meshes keep bevel modifiers and run 10k–33k tris. `export.py` bakes them, then decimates the non-glow meshes
uniformly to fit the budget. LOD1 is 50% and LOD2 is 22% of LOD0. The Roblox per-mesh limit (20k) is never close.

## Quality gates
1. **Silhouette.** It reads as that character in solid black.
2. **Front, rear and sides.** No open shells or holes visible from any ortho view.
3. **Faction read.** Palette and shape language match the faction.
4. **Distinctness.** It cannot be confused with another roster member at thumbnail size.
5. **No real-world marks.**
6. **Articulation.** `rig.clearance_check` reports new intersections per pose. Any pose with new intersections is
   listed in `<ID>_rigcheck.json` and must be reviewed in Phase 03.
7. **Export check.** The export is re-imported and rendered with the atlas only.

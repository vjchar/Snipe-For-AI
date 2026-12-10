# Simulator Phase 1: Foundational Map (blockout)

Project: **Snipe for AI** (the standalone sniping and AI-collecting simulator). The Singularity RPG is a separate,
later expansion. Simulator phases are numbered on their own track and are unrelated to the RPG art phases 01 and 02
in [[ROADMAP]].

Status: **built and checked offline (Blender and Lune). Not yet imported, playtested or approved in Roblox Studio.**
Follows the master map blueprint: courtyard with plots and facility row, 80-stud canyon walls, 11 zones,
and 2,800 reserved studs.

Previews: `assets/previews/simulator/` (outside this vault, so open them from the repo).

## Layout

```
   +Z (back)                                    Blender: +Y is toward the canyon (Roblox -Z)
   +-------------------------------------------------+  Z 320   back boundary
   |   [Plot 01]      [Plot 02]      [Plot 03]       |
   |   [Plot 04]      [Plot 05]      [Plot 06]       |  Courtyard 360 x 280, plots 90 x 110
   |  [SHOP]   [AI INDEX]   [REWARDS]   [EVENTS]      |  facility pads 75 x 20
   +-------------------------------------------------+  Z 40
   |          SHARED SNIPING PLATFORM 360 x 40       |  walking surface Y 40
   +===== rail (3 studs) + invisible view barrier ====+  Z 0
   |wall|  Zone 01  Scrapyard     300 x 400     |wall|  canyon floor Y 0 (40 below the platform)
   |    |  ... Zone 02-10 ...                   |    |  walls 30 thick, 80 tall from the floor
   |    |  Zone 11                              |    |  Z -4000 .. -4400
   |========================= end cap ================|
   |  Future expansion: zones 12-18, 2,800 studs (reserved, not built)
   +-------------------------------------------------+  Z -7200  far boundary
```

| Structure | Size (studs) | Notes |
|---|---|---|
| Player courtyard | 360 × 280 | Top at Y 40. Walkways of 10 studs between every row and at the edges; 22.5 between plots across. |
| Player plots ×6 | 90 × 110 | Plots 01–03 at the back, 04–06 in front of them. 0.5-stud pads. A spawn at each centre. |
| Facility placeholders ×4 | 75 × 20 | Shop, AI Index, Rewards, Events: one row at the front of the courtyard, nearest the platform |
| Sniping platform | 360 × 40 | Flush with the courtyard at the same height |
| Safety barrier | rail 3 tall + invisible wall to Y 200 | Keeps players out of the canyon without blocking the view |
| Hunting canyon | 300 × 4,400 | 40 studs below the platform |
| Hunting zones ×11 | 300 × 400 | Empty flat foundations. Each has a start line and a wall-top sign. |
| Canyon walls | 30 thick, 80 tall from the floor | One modular segment per zone per side, plus an end cap |
| Future expansion | 2,800 long | Zones 12–18 (V1.1–V1.7), footprint only |
| World boundaries | invisible, to Y 200 | Around the whole 7,200-stud footprint, split into ≤ 2,048-stud segments |

Total map length: 40 (platform) + 4,400 (built) + 2,800 (reserved) = **7,240 studs**.

## How it's built

`src/simulator/shared/Config/MapConfig.luau` is the **only place map numbers live**. One command rebuilds
everything from it:

```bash
tools/roblox/build_sim_place.sh            # add --render to refresh the preview images
```

1. **Layout checks:** `lune run tests/simulator/map_layout.spec` (3,534 checks).
2. **Layout manifest:** the pure Luau `MapLayout` writes `assets/manifests/simulator/SimulatorMap_layout.json`.
3. **Blender master map:** `tools/blender/build_sim_map.py` builds `SnipeForAI_MasterMap.blend` from that JSON and
   exports the FBX files.
4. **Roblox place:** `rojo build` plus the baked greybox produces `assets/roblox/SnipeForAI_Simulator.rbxl`.

The Blender map and the Roblox greybox come from the same layout data, so they can't drift apart.

## Blender master map: `assets/blender/simulator/SnipeForAI_MasterMap.blend`

```
SnipeForAI_MasterMap
├── PlayerArea        SM_CourtyardFloor, SM_Facility_{Shop,Index,Rewards,Events}_Pad
├── PlayerPlots       SM_Plot01..06_Pad, MK_SPAWN_PlayerPlots_01..06 (empties)
├── SnipingPlatform   SM_SnipingPlatform_PlatformDeck, SM_SnipingPlatform_EdgeRail, COL_SnipingPlatform_ViewBarrier
├── HuntingCanyon
│   └── Zone01..Zone11   SM_ZoneNN_Floor, SM_ZoneNN_StartLine, SM_ZoneNN_Sign   (each zone its own collection)
├── CanyonWalls       SM_ZoneNN_WallLeft / WallRight (×11), SM_Canyon_EndCap
├── Boundaries        COL_BoundaryLeft_01..04, COL_BoundaryRight_01..04, COL_BoundaryBack, COL_BoundaryFar
└── FutureExpansion   REF_Reserved_Zone12..18 (reference footprints, never exported)
```

- **Scale:** 1 Blender unit = 1 stud. Roblox position = (x, z, −y) of the Blender position.
- **Transforms:** every object has rotation 0 and scale 1; sizes are baked into the mesh.
- **Origins:** the centre of each piece, so its Roblox CFrame is simply its centre. Spawn markers sit at each
  plot's spawn point.
- **Modular meshes:** pieces with the same size share one mesh. 87 objects use 18 unique meshes; all 11 zone
  floors, for example, are one mesh.
- **Clean geometry:** faces that can never be seen are removed (bottoms resting on the foundation, faces pressed
  against a neighbour). There are no coincident faces, no n-gons and no gaps.
- **Budget:** each mesh is ≤ 2,048 studs on every axis and well under 20,000 triangles. 622 exported triangles in total.
- **Prefixes:** `SM_` visible geometry, `COL_` invisible collision, `MK_` markers, `REF_` reference only.

### FBX exports: `assets/exports/simulator/`
One FBX per collection: `PlayerArea`, `PlayerPlots`, `SnipingPlatform`, `CanyonWalls`, `Boundaries` and
`Zone01`…`Zone11` (16 files). They use the same settings as the RPG world exporter: Y up, −Z forward, triangulated,
no animation. Every FBX is re-imported into Blender after export and each mesh's size and centre are compared with
the layout. All 80 exported meshes match at 1 unit = 1 stud.

`assets/manifests/simulator/SimulatorMap_assets.json` lists every mesh with:
- its FBX file and collection;
- triangle count;
- size and centre in Roblox coordinates;
- colour and material;
- collision settings.

It also lists the spawn markers.

### Previews: `assets/previews/simulator/`
- `SimMap_PlayerArea_Top.png`: courtyard, plots and facilities from above.
- `SimMap_Full_Top.png`: the whole 7,240-stud map.
- `SimMap_PlatformView.png`: a player's eye view down the canyon.
- `SimMap_Overview.png`: three-quarter view.

## Roblox greybox (playable now)

The simulator place builds the same layout from Roblox Parts at server start (`MapBuilder`, 93 anchored Parts).
For flat boxes, Parts are lighter than imported MeshParts and need no uploads. This greybox is what you playtest.
The FBX meshes are the art foundation: later zone and biome design starts from them in Blender.

```
Workspace.SimulatorMap (Folder, Generated = true)
├── Courtyard/        CourtyardFloor, Facilities/{Shop,Index,Rewards,Events} (Pad), Plots/Plot_01..06 (Pad, Spawn)
├── SnipingPlatform/  PlatformDeck, EdgeRail, ViewBarrier
├── Canyon/           Zones/Zone_01..11 (Floor, WallLeft, WallRight, StartLine, Sign), EndCap
├── ReservedZones/    Reserved_12..18 (ghost footprints, no collision)
└── Boundaries/       BoundaryLeft_01..04, BoundaryRight_01..04, BoundaryBack, BoundaryFar
```
Models carry `PlotId`, `FacilityId`, `ZoneId`, `ZoneIndex`, `ZoneName` and `Release` attributes. Every Part has a
`MapRole` attribute.

## Roblox Studio setup

**Option A: open the place.** This is the quickest way to playtest.
1. Open `assets/roblox/SnipeForAI_Simulator.rbxl` (File → Open from File). The map is already in `Workspace.SimulatorMap`.
2. Press **Play**. The server rebuilds the map from `MapConfig`, and Output prints
   `[SFA Sim] Map built: 93 parts, 11 active zones`.

**Option B: live sync with Rojo.** Use this for development.
1. Run `rojo serve simulator.project.json` in the repo root, open a Baseplate, delete `Baseplate` and
   `SpawnLocation`, and connect with the Rojo plugin.
2. Press **Play**, or run this in the command bar to view the map in edit mode:
   ```lua
   local RS = game:GetService("ReplicatedStorage"); local SSS = game:GetService("ServerScriptService")
   require(SSS.SimServer.Map.MapBuilder).build(require(RS.SimShared.Map.MapLayout).compute(require(RS.SimShared.Config.MapConfig)), workspace)
   ```

**Option C: import the Blender meshes.** Use this to check the art foundation.
1. Use 3D Importer: File → Import 3D, and choose an FBX from `assets/exports/simulator/`. Keep the scale at
   **1** (studs), with no rescale.
2. **Verify scale:** select the imported `SM_SnipingPlatform_PlatformDeck`. Its Size should read 360 × 44 × 40.
   Then check that `SM_Zone01_Floor` reads 300 × 4 × 400 and sits at position (0, −2, −200). Each mesh's exact
   size and position are in `SimulatorMap_assets.json`.
3. Set CollisionFidelity to **Box** on the imported MeshParts, as the manifest specifies.

## Changing the map
Edit `MapConfig.luau` and run `tools/roblox/build_sim_place.sh`. Never hand-edit the `.blend`, the FBX files,
the manifests or the place file. To open a reserved zone in a future update, set its `status` to `"active"` and
give it a name. Only the end cap moves; nothing else changes, and the boundaries already cover all 18 zones.

## Testing

### Checked offline: all pass
| Requirement | Check |
|---|---|
| Six plots positioned | 6 plots of 90 × 110 in the blueprint order, inside the courtyard, no overlaps, a spawn on each |
| Free movement | Every pad (plots and facilities) keeps ≥ 10-stud walkways to every other pad and to the edges; pads are a 0.5-stud step |
| Platform access | Platform 360 × 40 is flush with the courtyard at the same height; only the rail and barrier stand on it |
| Zones consecutive | 11 zones of 300 × 400, each the next 400-stud slice from the platform |
| Canyon dimensions | 4,400 × 300 floor, 40 below the platform, walls 80 tall from the floor spanning every zone |
| Clear view | No visible geometry rises off the canyon floor in the whole 300 × 4,400 sight volume (also see `SimMap_PlatformView.png`) |
| Expandable | Activating zone 12 changes nothing but the end cap and the reserved footprints |
| Organised and anchored | Named folders and collections, unique names, all 93 Parts anchored, no solid overlaps, everything inside the boundaries, every piece ≤ 2,048 studs |
| Blender | Prefixes, applied transforms, sizes match the layout, no n-gons, under the triangle and size limits, FBX round trip at 1:1 |

### Still needs Studio (not done)
- [ ] Spawn on each of the 6 plots (a local server with 6 players).
- [ ] Walk every walkway, the facility row and onto the platform without snagging.
- [ ] Confirm you can't get past the rail into the canyon, or out of the map at the sides or back.
- [ ] Check the view down the canyon in-game, and sign readability.
- [ ] Import one FBX and confirm the sizes in step C.2.
- [ ] Check frame rate on a phone or the device emulator.

## Decisions made in this phase
- **Separate simulator place.** The simulator has its own Rojo project (`simulator.project.json`), apart from the RPG world.
- **One source of truth.** `MapConfig` feeds both the Roblox greybox and the Blender master map, through the
  layout manifest.
- **Playable greybox from Parts; meshes for art.** The playable greybox is built from Parts at runtime; the
  Blender meshes are the art foundation.
- **Orientation.** The canyon runs toward −Z in Roblox (+Y in Blender) from the platform edge.
- **Facility pads.** These are 75 × 20 so plots, facilities and 10-stud walkways all fit the 280-stud courtyard
  depth. Plots keep the full 90 × 110 for future base upgrades.
- **Players stay out of the canyon.** The canyon is for AI only.
- **Labels.** Plots, facilities and zones are labelled with SurfaceGuis in Roblox (map labels, not game UI) and by
  object names in Blender.

## Known issues / follow-ups
- Nothing has been imported, playtested or approved in Studio yet.
- Spawns are neutral placeholders. Assigning players to plots comes later.
- Signs past the first few zones are too small to read from the platform. That's fine for a blockout.
- The 10-stud walkways are comfortable for avatars but snug for future decoration. Widen them by shrinking the
  facility depth if needed.
- Lune, Rojo and bpy were installed in a temporary cloud container. Reinstall with
  `cargo install lune rojo --locked` and `pip install bpy`.

# Simulator Phase 1: Map Blockout

Project: **Snipe for AI** (the standalone sniping and AI-collecting simulator). The Singularity RPG is a separate,
later expansion. Simulator phases are numbered on their own track ("Simulator Phase 1"); they are unrelated to the
RPG art phases 01 and 02 in [[ROADMAP]].

Status: **built and checked offline. Not yet opened, playtested or approved in Roblox Studio.**

## What was built

A greybox of simple anchored Parts in neutral greys, generated from one configuration module.

```
                         +Z (back)
   +-------------------------------------------------+  Z 380  back boundary
   |  [Facility 1] [Facility 2] [Facility 3] [Facility 4] |  Facilities strip, 360 x 60
   +-------------------------------------------------+  Z 320
   |   [Plot 4]       [Plot 5]       [Plot 6]        |
   |                                                 |  Courtyard 360 x 280
   |   [Plot 1]       [Plot 2]       [Plot 3]        |  (plots 90 x 110, spawn at each centre)
   +-------------------------------------------------+  Z 40
   |              SNIPING PLATFORM 360 x 40          |  surface Y 40
   +==== rail (3 studs) + invisible view barrier ====+  Z 0
   |wall|                                       |wall|  40-stud drop to the canyon floor (Y 0)
   |    |   Zone 01  Scrapyard     300 x 400    |    |  Z 0 .. -400
   |    |   Zone 02                             |    |
   |    |   ...                                 |    |
   |    |   Zone 11                             |    |  Z -4000 .. -4400
   |====================== end cap ===================|
   |   Reserved zones 12-18 (ghost footprints)       |  Z -4430 .. -7200
   +-------------------------------------------------+  far boundary
                         -Z (canyon direction)
   X: -180 ............ 0 ............ +180 (canyon floor -150 .. +150, walls 30 thick each side)
```

| Structure | Size (studs) | Position / notes |
|---|---|---|
| Player courtyard | 360 × 280 | Z 40 → 320, top at Y 40 |
| Player plots ×6 | 90 × 110 each | Two rows of three. 22.5-stud walkways across X, 20-stud aisles across Z. Plots 1–3 face the platform. |
| Spawns ×6 | 8 × 1 × 8 | `SpawnLocation` at each plot centre, neutral, no forcefield |
| Sniping platform | 360 × 40 | Z 0 → 40, flush with the courtyard at the same height |
| Edge rail | 360 × 3 × 1 | Low visible rail on the canyon edge, below eye level |
| View barrier | 360 × 157 × 1 | Invisible wall above the rail. Players can't jump into the canyon, and the view stays clear. |
| Hunting canyon | 300 × 4,400 | Floor top Y 0, which is 40 studs below the platform |
| Hunting zones ×11 | 300 × 400 each | Consecutive from Z 0. Alternating floor greys, a painted start line, a floor label, and a sign on the left wall top. |
| Sidewalls | 30 thick, top Y 60 | One pair per zone, 20 studs above the walking surface |
| End cap | 360 × 30 | Closes the canyon after the last active zone |
| Reserved zones ×7 | 360 × 400 footprints | Zones 12–18 (V1.1–V1.7). Transparent, no collision. |
| Facility placeholders ×4 | 75 × 40 pads | Strip behind the courtyard, labelled "future shop / facility" |
| World boundaries | 4 thick, to Y 200 | Invisible walls around the full 18-zone footprint |

The whole map is **88 Parts** with 40 SurfaceGui labels. It's cheap for mobile.

### Instance tree (`Workspace.SimulatorMap`, Folder, attribute `Generated = true`)

```
SimulatorMap
├── Courtyard/          CourtyardFloor, Plots/Plot_1..6 (Model: Pad, Spawn; attrs PlotId, Row, Column)
├── SnipingPlatform/    PlatformDeck, EdgeRail, ViewBarrier
├── Facilities/         FacilityStrip, Facility1..4 (Model: Pad; attr FacilityId)
├── Canyon/             Zones/Zone_01..11 (Model: Floor, WallLeft, WallRight, StartLine, Sign; attrs ZoneId, ZoneIndex, ZoneName, Release), EndCap
├── ReservedZones/      Reserved_12..18 (Model: Footprint; attrs ZoneId, ZoneIndex, Release)
└── Boundaries/         BoundaryLeft, BoundaryRight, BoundaryBack, BoundaryFar
```

Every Part also has a `MapRole` attribute: structural, marker, label, spawn, barrier or reserved. Later systems can
find zones and plots by attribute instead of by name or position.

## Files

| File | Role |
|---|---|
| `src/simulator/shared/Config/MapConfig.luau` | **All map dimensions**, the zone list (active / reserved), the palette and materials |
| `src/simulator/shared/Map/MapLayout.luau` | Pure layout maths: config → part specs. No Instances, so it's testable outside Studio. |
| `src/simulator/server/Map/MapBuilder.luau` | Part specs → anchored Parts, folders, models, labels, spawns |
| `src/simulator/server/init.server.luau` | Server start: rebuilds `Workspace.SimulatorMap` from the config |
| `src/simulator/client/init.client.luau` | Empty placeholder for later phases |
| `simulator.project.json` | Rojo project for the **simulator place**. The RPG world keeps `default.project.json`. |
| `tests/simulator/map_layout.spec.luau` | Layout checks (Lune) |
| `tools/roblox/export_sim_map.luau` | Builds the map offline; writes the `.rbxm` and bakes the map into the place file |
| `tools/roblox/build_sim_place.sh` | Checks → Rojo build → bake |
| `assets/roblox/SnipeForAI_Simulator.rbxl` | Generated place file: scripts plus the baked map |
| `assets/roblox/SimulatorMap_blockout.rbxm` | Generated map model |

No existing files were changed or overwritten. The simulator lives under `src/simulator/` with its own Rojo project.

## Roblox Studio setup

**Option A: open the generated place.** This is the quickest.
1. Open `assets/roblox/SnipeForAI_Simulator.rbxl` in Roblox Studio (File → Open from File).
2. The map is already in `Workspace.SimulatorMap`, so you can inspect it in edit mode.
3. Press **Play**. The server replaces the map with a fresh build from `MapConfig`, and the Output window prints
   `[SFA Sim] Map built: 88 parts, 11 active zones`.

**Option B: live sync with Rojo.** Use this for development.
1. Install the Rojo plugin in Studio (Rojo 7.x).
2. In the repo root, run `rojo serve simulator.project.json`.
3. Open a new Baseplate. Delete the `Baseplate` Part, then connect from the Rojo plugin.
4. Press **Play**. The server builds the map. To view it in edit mode, run this in the command bar:
   ```lua
   local RS = game:GetService("ReplicatedStorage"); local SSS = game:GetService("ServerScriptService")
   require(SSS.SimServer.Map.MapBuilder).build(require(RS.SimShared.Map.MapLayout).compute(require(RS.SimShared.Config.MapConfig)), workspace)
   ```

**Option C: map model only.** Drag `assets/roblox/SimulatorMap_blockout.rbxm` into any place.

Notes:
- Delete the default `Baseplate` and `SpawnLocation` if your template has them. Otherwise players may spawn off the plots.
- Workspace `StreamingEnabled` is on (mobile first). The far canyon zones stream in as you approach.

## Changing the layout

Edit `MapConfig.luau` only. The builder and layout follow from it. To open a reserved zone in a future update,
change its `status` from `"reserved"` to `"active"` and give it a name. The end cap moves back 400 studs.
Nothing else moves, and the boundaries already cover all 18 zones. Active zones must be consecutive; the layout
asserts this.

## Testing

### Checked here, offline (`lune run tests/simulator/map_layout.spec`): 3,015 checks, 0 failed

| Requirement | What the check verifies |
|---|---|
| 1. Six plots positioned | 6 plots of 90 × 110, two rows of three, inside the courtyard, on the surface, no overlaps; a spawn stands on each plot |
| 2. Free movement | Every walkway and aisle between plots and around the edges is ≥ 10 studs wide (actual: 22.5 and 20); pads are a 0.5-stud step |
| 3. Platform access | Platform is 360 × 40, flush with the courtyard at the same height; only the edge rail and barrier stand on it |
| 4. Zones consecutive | 11 active zones, each the next 400-stud slice; floors 300 × 400 and centred |
| 5. Canyon dimensions | Canyon floor 4,400 long, 300 wide, 40 studs below the platform; walls span each zone and rise above the platform |
| 6. Clear view | No visible Part rises off the canyon floor anywhere in the 300 × 4,400 sight volume; rail ≤ 3 studs; barrier invisible |
| 7. Expandable | Activating zone 12 leaves every existing Part unchanged except the end cap (which moves) and the reserved footprints next to it |
| 8. Organisation | Every Part is in a named folder or model with a unique name; no solid Parts overlap; everything is inside the boundaries |

Running the builder under Lune's Roblox API also confirms that all 88 Parts are anchored, that there are 6
`SpawnLocation`s, and that every property name and type is valid for its Roblox class.

### Still needs a Studio playtest (not done)
- [ ] Spawn on each of the 6 plots: join several times, or use a local server with 6 players.
- [ ] Walk the courtyard aisles, all plot edges and the facility strip without snagging.
- [ ] Walk onto the sniping platform. Confirm you can't jump past the rail into the canyon.
- [ ] From the platform, confirm the view down the canyon is clear and the zone signs are readable for the first zones.
- [ ] Confirm you can't leave the map at the sides or the back.
- [ ] Check label legibility and performance on a phone, or Studio's device emulator.

## Decisions made in this phase

These are the builder's calls; each is easy to change in the config.
- **Separate simulator place.** The simulator is its own Rojo project (`simulator.project.json`) and source tree,
  which keeps it apart from the RPG world assets, as the master brief asks.
- **Runtime-generated map.** `MapConfig` is the single source of truth. The baked copy in the place file is only
  for viewing, and the server replaces it on start.
- **Orientation.** The canyon runs toward −Z from the platform edge at Z = 0. Players on the platform face −Z.
- **Plot arrangement.** Rows run across X, with row 1 (plots 1–3) nearest the platform. Spacing is even across the
  courtyard.
- **Facilities.** The four placeholder pads sit in a 60-stud strip behind the courtyard, outside the 360 × 280
  courtyard, so the courtyard holds only plots.
- **Players stay out of the canyon.** An invisible barrier above the low rail keeps players on the platform. The
  canyon belongs to the AI.
- **Wall height.** Walls stop 20 studs above the walking surface, high enough to frame the canyon without blocking
  the view.
- **Labels.** These are SurfaceGuis on the plot pads, zone floors and zone signs. They're map labels, not game UI.

## Known issues / follow-ups
- Nothing has been opened, playtested or approved in Studio yet.
- Spawns are neutral placeholders. Assigning players to plots is a later phase.
- Reserved-zone ghost footprints are faintly visible past the end cap. Set `Palette.Reserved` transparency or remove
  the footprints if they distract.
- Signs further down the canyon are too small to read from the platform. That's fine for a blockout; real zone
  identity comes with biome art.
- Lune and Rojo were compiled into this cloud container with `cargo install`; they aren't in the repo.

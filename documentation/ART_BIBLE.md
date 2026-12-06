# Art Bible

## Pillars
1. **Readable silhouettes first.** Big clean forms that read at Roblox draw distance, with detail added through armour layering and emissive trim, not micro-geometry.
2. **Two worlds, two moods.** Nexus Prime is clean, pearl, cyan and optimistic. Forgotten Network is rust, concrete, violet corruption and ember-orange dusk.
3. **Energy tells you where to go.** Emissive cyan (hub) or ember (dimension) lines lead toward objectives, doors and gates.
4. **Original IP only.** No real AI company names, logos or colours used as marks. AI characters are parody personas.

## Palette (`tools/blender/sfa/materials.py` → `assets/manifests/materials.json`)

| Name | Hex | Roblox material | Use |
|---|---|---|---|
| Pearl / PearlPanel | light pearl | SmoothPlastic | Primary hub surfaces |
| Graphite / GraphiteDark | dark graphite | Metal | Structure, contrast bands |
| Silver | | Metal | Trim, rings |
| Glass | | Glass | Windows, domes |
| Floor / FloorDark | | SmoothPlastic / Slate | Walkable |
| Cyan / CyanSoft | cyan | Neon | Hub energy, wayfinding |
| Emerald / Violet / Gold | | Neon | District accents |
| Hologram / Portal | | ForceField | Holo displays, gate portal |
| DarkMetal / RustBronze / Concrete | | Metal / CorrodedMetal / Concrete | Forgotten structure |
| Corrupt | violet | Neon | Corruption |
| WarnRed / Ember | | Neon | Hazards, boss arena |
| RestoredCyan | cyan | Neon | Outpost after conquest |

The exact hex, roughness, metallic and emission values are in `materials.json`. Emission over 1 maps to Neon, and Studio Bloom (lighting profile) creates the glow.

## Lighting profiles (`src/shared/LightingProfiles.luau`)
- **NexusDay**: ClockTime 14.5, light atmosphere haze, soft bloom. This matches the Blender sky-texture previews.
- **NexusGateActive**: cooler tint, stronger bloom while the portal is open.
- **ForgottenDusk**: ClockTime 18.2, orange sun, violet atmosphere decay, high contrast.
- **ForgottenArena**: darker and heavier haze for the Titan arena.

## Blender preview look
Cycles CPU, AgX "Punchy", 16 samples, denoised. Nexus uses a sky texture plus a sun. Forgotten uses a gradient dusk sky plus an orange sun. Previews are reference images, not in-game captures.

## Modular kit
`SFA_ModularKit.blend` (`assets/previews/kit_sheet.png`): floor tile, platform disc, stair, layered wall panel, window strip, column, strut, railing, bridge, conduit, holo display, light post, lab console, generator, crate, mannequin, LOD-able tower. Pieces are shared mesh data, so they can be instanced in Roblox.

# Evolution Design

Five stages per character. Evolution *adds* geometry on the `Evolution` layer. Every part is tagged `stage = n`, so
the base parts stay and the rig and joints are unchanged. Stage n renders and exports all parts with
`stage ≤ n` (`build_character.py --stage n`).

| Stage | Name pattern | Design intent |
|---|---|---|
| I | base | as modeled |
| II | Ascendant | extended silhouette: fins, wing elements, power rings, crown |
| III | Sovereign | halo or crown plus an orbiting module ring; accent material upgrade |
| IV | Omniarch | (documented) armour re-skin to faction prestige palette, larger back structure |
| V | Singular | (documented) Singularity mutation by default, persistent aura VFX, unique idle |

## NEXUS
- **Stage II, NEXUS ASCENDANT.** Prototype modeled.
  - Twin swept command fins per shoulder.
  - Gauntlet power rings.
  - Three neural wing blades per side with energy veins.
  - Crown antenna and a reactor halo.
  - Renders: `assets/previews/characters/nexus/s2/`.
- **Stage III, NEXUS SOVEREIGN.** Concept geometry.
  - Neural halo crown and a six-module orbit ring.
  - Renders: `assets/previews/characters/nexus/s3/`.
- **Stages IV–V.** Documented only.
- **Transformation.** Cinematic E is a reactor charge, a white flash that envelops the body, a stage swap under the
  flash, then wings deploy.

Other characters: stages I–V are named in the registry. Only stage I geometry exists for them.

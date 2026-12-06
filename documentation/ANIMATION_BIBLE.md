# Animation Bible (preparation; animation is Phase 03)

## Rig families (`skeleton.RIG_FAMILIES`)
| Family | Use |
|---|---|
| standard_humanoid | R15 biped, rigid per-bone parts (NEXUS, GEMINIX, ABYSS-SEEK, PROTOTYPE-01) |
| heavy_humanoid | R15 with wide pauldron clearance, slower gait (CLARION) |
| agile_humanoid | R15 with longer limbs (GRAVOX) |
| floating_intelligence | torso, head and floating hands, hover root. Leg bones exist but carry no geometry (DREAMFORGE). |
| compact | short R15, big head (ECHO) |
| drone, quadruped, heavy_mech, colossal_boss | reserved |

## Neutral pose
- A-pose: arms 56–62° below horizontal, 10° elbow pre-bend, 1.2% knee pre-bend, palms in.
- Fingers curled 14 / 26 / 24°.

## Skinning
- Rigid. Every part is bone-parented to an R15 bone.
- The export merges parts per bone into one MeshPart (plus a Glow MeshPart).
- The manifest `joints[]` gives each bone's joint position (Roblox space) and parent for Motor6D creation (see
  `src/shared/characters/CharacterAssembler.luau`).

## Clearance check
- `rig.clearance_check` poses the armature through 8 extremes: arm raise, arms forward, elbow bend, hip forward,
  knee bend, head turn, torso twist and crouch.
- It counts new triangle intersections between bone groups relative to the neutral pose. The threshold is > 25
  triangles, which ignores designed seams.
- Results are in `assets/manifests/characters/<ID>_rigcheck.json` and `<id>_pose_test.png`.
- These are **test rotations about bone-local axes, not authored animation**. The Phase 03 animator must re-verify
  with real clips.

## Phase 03 animation set (to author)
- Locomotion: idle, walk, run, jump, fall, land.
- Combat: aim, fire recoil, hit react, stun.
- Character beats: capture struggle, evolution pose, ultimate (per character), victory, showcase idle.
- Floating rig: hover bob plus orbit cycles for modules, shards and shields. These are driven at runtime from `ATT_`
  sockets rather than keyframes.

# Phase 02 handoff (resume point)

Read this first when resuming Phase 02. It records the brief and where the work stands. CLAUDE.md has the
commands and rules.

## The brief (summary of the Phase 02 spec)
"Premium AI character modeling, character design and evolution architecture". Build real, original, editable 3D
characters in Blender. No gameplay.

- **Factions.** Neural Order, Rogue Network, Architects, Code Collective, Ascended.
- **Roster.** 20 characters in a registry that can scale to 150+ (see CHARACTER_ROSTER).
- **Build list.**
  - NEXUS is the flagship. It needs every feature, Stage II physical, and Stage III concept.
  - Also: CLARION, GEMINIX, GRAVOX, ABYSS-SEEK, DREAMFORGE, ECHO, PROTOTYPE-01.
- **Required elements.**
  - Material library and 9 mutations.
  - Showcase stage with rarity presets.
  - Rig prep: rig families, R15 test armature, clearance check. No animation.
  - Cinematics A–E: A = NEXUS intro (render required); B = CLARION; C = GEMINIX; D = DREAMFORGE; E = NEXUS
    evolution.
  - Preview set per character, plus an all-characters comparison.
  - Budgets: starter 5k, standard 8k, hero 15k, mythic reviewed separately.
  - Exports: FBX, LODs, collision, atlases, manifests, validation.
  - Docs.
- **Hard rules.**
  - No real AI logos, marks or brand colours. Real products are inspirations only and never appear in runtime data.
    The roster needs an IP review before release.
  - Never fabricate asset IDs.
  - Never claim anything was imported, uploaded or playtested unless it was.
  - Don't mark unfinished stages complete.
  - Don't install software without permission.
- **Final report** separates designed / modeled / rendered / optimized / exported / imported / playtested.

## Stage status (A–T)
| Stage | What | Status |
|---|---|---|
| A | Inspect repo / Phase 01 | completed |
| B–C | Character toolkit, materials, mutations | completed (`tools/blender/characters/sfa_char/`) |
| D–F | NEXUS model + refinement | completed (iterated against renders; still somewhat "generic robot" in the legs) |
| G | NEXUS game-ready export | completed (14,986 / 15,000 tris, LODs, atlases, manifest) |
| Rig prep | R15 armature, clearance check, pose render | completed (test rotations, not animation) |
| H | Showcase stage + 10 rarity presets | completed |
| I | Cinematic A render | completed (640x360 preview mp4 + storyboard) |
| J | NEXUS Stage II prototype | completed (renders in `previews/characters/nexus/s2`) |
| K | Stage III concept + cinematic E | completed (Stage III concept geometry; E preview mp4 + storyboard) |
| L–Q | Other 7 characters | completed: modeled, full preview sets, rig check, exported; all 8 pass `validate_characters.py` (see CHARACTER_STATUS) |
| R | All-characters comparison | completed (`lineup_front/hero/silhouette.png`) |
| S | Validation | completed: all 8 pass |
| T | Registry, Luau, docs | completed (re-run `gen_luau.py` after the last exports) |

## Next steps, in order (steps 1-5 done in the Phase 02 session; keep for rebuilds)
1. (Done: all 8 exported.) To rebuild one character:
   ```bash
   python3 tools/blender/characters/build_character.py <id> --render all --samples 16 --rig --export
   ```
2. Render the NEXUS evolution stages:
   ```bash
   python3 tools/blender/characters/build_character.py nexus --stage 2 --render all
   ```
   Then stage 3 with `--render quick`.
3. Render cinematics A and E:
   ```bash
   python3 tools/blender/characters/render_character_cinematic.py A E
   ```
4. Render the lineup:
   ```bash
   python3 tools/blender/characters/render_lineup.py
   ```
5. Validate, then regenerate Luau:
   ```bash
   python3 tools/validation/validate_characters.py
   ```
   ```bash
   python3 tools/roblox/gen_luau.py
   ```
6. Write the final Phase 02 report (section 28 format) and commit.

## Design review notes (from inspecting renders)
- **Lineup silhouettes.** DREAMFORGE, GRAVOX, ABYSS-SEEK, ECHO and CLARION are instantly distinct. NEXUS, GEMINIX and
  PROTOTYPE-01 share the generic humanoid body below the shoulders. A future pass should vary leg and torso
  proportions per character, not only the helmet, shoulders and back.
- **NEXUS.** Pauldron domes are now closed. Legs got panel splits. Could still use stronger leg/hip silhouette ideas.
- **CLARION.** Visor slit is amber; pauldrons read as wide blocks. A softer, more refined pauldron shape is a
  possible polish.
- **GEMINIX.** The helm halves partly cover the face. The orbit half-rings read like antennae; acceptable.
- **GRAVOX.** Very dark overall. The slash visor was moved forward so it shows.
- **DREAMFORGE.** Floating hands were enlarged (hand_scale 1.6). The aperture ring is the main read.
- **ECHO / PROTOTYPE-01.** Read well. PROTOTYPE-01 pauldrons were lowered onto the shoulders.
- **Starter exports (ECHO, PROTOTYPE-01).** Decimated about 80% to hit 5k. The inner graphite core pokes through
  the thinned chest shells (blotchy patches). Fix: delete inner geometry hidden under the armour before decimating.
- **Exports.** Uniformly decimated. A hand-tuned low-poly pass would look better in Roblox.

## Not done / out of scope
- Studio import, uploads and asset IDs. None exist.
- Playtesting.
- Stage IV–V geometry.
- The 12 unmodeled roster characters.
- Cinematics B–D renders (timelines only).
- Animation (Phase 03).

## Environment notes
- bpy (Blender as a Python module) was pip-installed in Phase 01. Renders use Cycles on CPU, headless.
- A full character run (render all + rig + export) takes about 2.5–3.5 minutes.

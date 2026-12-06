# Cinematic Bible

All cinematics are authored in Blender as `CAM_Cine_XX` with a Track-To target and Bezier-eased keys. They are exported to `<World>_cinematics.json`, and from there to `src/shared/Generated/Cinematics.luau`. `src/client/CinematicPlayer.luau` plays them by tweening `Camera.CFrame` and `FieldOfView` (focal length converted with a 36 mm sensor).

| ID | Title | World | Blender frames (24 fps) | Preview |
|---|---|---|---|---|
| 01 | The Arrival at Nexus Prime | Nexus | 300–732 (18 s) | **Rendered**: `assets/previews/cinematics/CINE_01_NexusPrime.mp4` |
| 02 | AI Containment District Introduction | Nexus | 800–992 | Timeline only |
| 03 | Headquarters Acquisition | Nexus | 1000–1168 | Timeline only |
| 04 | Evolution Sanctuary | Nexus | 1200–1392 | Timeline only |
| 05 | Grand Dimension Gate Activation | Nexus | 0–240 (10 s), synced with the gate states | **Rendered**: `assets/previews/cinematics/CINE_05_NexusPrime.mp4` |
| 06 | The Forgotten Network Arrival | Forgotten | 600–860 | Timeline only |
| 07 | Rogue Titan Arena Introduction | Forgotten | 1080–1350 (colossal doors animate 1080–1230) | Timeline only |
| 08 | Territory Restoration | Forgotten | 1400–1592 (corrupted → restored material) | Timeline only |

Previews are 480×270, Cycles CPU, rendered every 2nd frame and encoded at 12 fps, so they play in real time. They show camera framing and timing, not final quality.

## Storyboards
- **01**: High above the cloud sea → glide between skyline towers → reactor sky-beam reveal → orbit the reactor rings → descend under the skyway → title monument fly-by → settle behind the player at spawn. Events: `reactor_reveal` 8.0 s, `title_monument` 16.5 s, `restore_controls` 18.0 s.
- **05**: Dormant gate with squad on the platform → clamps retract and beacons start → rings accelerate → generators charge → portal opens → camera pushes through the portal, fade, teleport (`fade_white_then_teleport` at 9.6 s, destination `ForgottenNetwork`).
- The rest are in each record's `storyboard` field.

## Accessibility (CinematicPlayer contract)
| Option | Behaviour |
|---|---|
| Skip | Space, gamepad B, or the on-screen Skip button, at any time. Remaining events still fire so the world reaches its end state. |
| Reduced motion | Hard cuts between the first, middle and last keys; no shake; gate rings at 25 % speed. Defaults from the platform ReducedMotion setting where readable. |
| Reduced flashing | Flashes become 0.4 s fades; gate beacons fade slowly instead of blinking at 4 Hz. |
| Shortened | Only keys in the first and last 30 % are played. |
| Skip all | Cinematics never play; events are still delivered. |
| Restore controls | Camera type, subject and FOV, plus PlayerModule controls, are restored on end, skip, death or error (a pcall around playback). |

Settings currently live in memory only. Persistence is a later DataStore task.

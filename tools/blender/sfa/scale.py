"""World scale standards (all values in studs; 1 Blender unit = 1 stud).

Roblox reference: an R15 avatar is roughly 5-5.5 studs tall; 1 stud ~ 0.28 m.
"""
PLAYER_HEIGHT = 5.5
AI_HEIGHT_SMALL = 5.0
AI_HEIGHT_STANDARD = 6.5
AI_HEIGHT_HEAVY = 10.0
BOSS_HEIGHT = 70.0               # Rogue Titan reference silhouette

DOOR_STANDARD = (10, 14)         # width, height
DOOR_LARGE = (24, 30)            # containment / hangar doors
DOOR_COLOSSAL = (80, 110)        # Titan arena containment doors
CORRIDOR_WIDTH = 14
CORRIDOR_HEIGHT = 20
WALK_SPEED = 16                  # Roblox default WalkSpeed (studs/s)

STEP_HEIGHT = 1.0
RAILING_HEIGHT = 3.5
FLOOR_TILE = 16

PLAZA_RADIUS = 150
HQ_PLOT = (140, 140)
HQ_PLOT_COUNT = 8
SNIPE_LANE_MIN = 150             # sector 1 shortest shot
SNIPE_LANE_MAX = 600             # sector 6 longest shot
ARENA_DIAMETER = 240
GATE_RING_DIAMETER = 140

MESH_TRI_LIMIT = 20000           # Roblox per-mesh triangle limit
MESH_SIZE_LIMIT = 2048           # Roblox per-MeshPart max dimension (studs)

# Walking time budget: plaza -> any core facility should stay under ~25 s at WalkSpeed 16
MAX_CORE_WALK_STUDS = 400

DICT = {k: v for k, v in globals().items() if k.isupper()}

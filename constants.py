from typing import Final

WINDOW_TITLE = "Adventure"
"""Title of the main window."""

SCALE = 2.0
"""The global scale for all textures."""

ORIG_TILE_SIZE = 16
"""Original tile size in the spritesheet, before scaling."""

TILE_SIZE = int(ORIG_TILE_SIZE * SCALE)
"""After scaling, the size of a tile."""

MAX_WINDOW_WIDTH = 14 * TILE_SIZE
MAX_WINDOW_HEIGHT = 14 * TILE_SIZE

PLAYER_MOVEMENT_SPEED = 4 * 60
"""Speed of the player, in pixels per second."""

CAMERA_MARGIN = 100
"""How close (in pixels) the player can get to the viewport edge before the camera starts scrolling."""

SPINNER_SPEED = 3 * 60
"""Speed of spinners, in pixels per second."""

HOLE_FALL_DISTANCE = 16
"""Maximum distance (in pixels) from a hole center at which the player falls."""

GREEN_CRYSTAL_KILL_RADIUS = 6 * TILE_SIZE
"""Radius within which enemies are killed when the player collects a green crystal"""

BOOMERANG_SPEED = 8 * 60
"""Speed of the boomerang, in pixels per second."""

BOOMERANG_MAX_RANGE = 8 * TILE_SIZE
"""Maximum distance the boomerang can travel (8 cells)."""

BOOMERANG_RETURN_THRESHOLD = 8
"""Distance in pixels at which the boomerang is considered returned to player."""

SWORD_FRAME_COUNT = 6
"""Number of frames in the sword attack animation."""

SWORD_FRAME_DURATION_MS = 50
"""Duration of each sword animation frame in milliseconds."""

SWORD_TOTAL_DURATION = SWORD_FRAME_COUNT * SWORD_FRAME_DURATION_MS / 1000.0
"""Total sword swing duration in seconds (6 * 50ms = 0.3s)."""

BAT_SPEED = 2 * 60
"""Speed of bats, in pixels per second."""

BAT_BOUNDARY_RADIUS = 5 * TILE_SIZE
"""Radius (in pixels) of the bat's circular flight zone (5 tiles)."""

BAT_CHANGE_DIRECTION_PROBABILITY = 0.05
"""Probability of the bat changing direction after each frame."""

SLIME_BOUNDARY_SIZE = 7 * TILE_SIZE
"""Slime boundary size"""

SLIME_SPEED = 1 * 60
"""Slime speed, in pixels per second."""

NAVMESH_NODES_PER_CELL = 3
"""Odd number of evenly spaced navmesh nodes per cell side."""

DRAW_NAVMESHES: Final[bool] = False
"""Whether to draw navmeshes. Kills performance when True."""

MAP_GRAPH_BAD_BUSH_RADIUS: Final[float] = TILE_SIZE

CHUNK_SIZE: Final[int] = 16
"""Size of a chunk in tiles."""

MAP_GENERATION_SEED: Final[int] = 42
"""Seed for the map generation."""

MAP_GENERATION_RADIUS: Final[int] = 1

SIMULATION_DISTANCE_RADIUS: Final[int] = 1
"""Chunks within this radius of the player have their entities simulated."""

LAZY_CHUNK_PROCESSING_PER_FRAME: Final[int] = 1
"""Maximum number of chunks to process per frame"""

SLOW_DOWN_TIME: Final[int] = 10
"""Time that ennemies slow down when the player collects yellow crystals"""

FPS_SENSITIVE_MODE: bool = True
"""Whether to make the game update speed be constant regardless of FPS or not. Makes lag harder to see"""
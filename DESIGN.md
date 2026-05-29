[//]: # (This file is graded, and this line is a comment -> we won't see it in the rendered markdown)

# Overview
How does the project's import system work? What is the file structure?
---
The project uses a flat file structure: all source files live at the root (`main.py`, `gameview.py`, `player.py`, `map.py`, `enemy.py`, `spinner.py`, `crystal.py`, `hole.py`, `boomerang.py`, `direction.py`, `textures.py`, `constants.py`, `utils.py`). Each game entity (player, spinner, crystal, hole, boomerang) has its own module. Imports use `from module import *` for constants and textures, and explicit imports for classes.

# main.py
How is the window opened? How is the game launched?
---
This is the entry point. It reads a map file path from `sys.argv[1]` (defaulting to `maps/map2.txt`), parses it with `load_map_from_file`, creates an `arcade.Window` with the maximum dimensions from `constants.py`, builds a `GameView` from the parsed map, installs it with `window.show_view`, and calls `arcade.run()` to start the game loop. When no argument is given, the game loads `maps/map2.txt` as a base and uses `TiledChunkedMapManager` to create an infinite tiled world.

# textures.py
What is a texture? How do we load textures and animations?
---
This file loads all textures and animations. A texture is an image applied to a sprite. An animation is a sequence of textures played in order.
### _load_grid
Loads a grid of textures from a spritesheet. Takes a file path, column count, row count, and optional tile size (default 16×16). Uses `arcade.load_spritesheet` and `get_texture_grid` to split the image. Returns a flat list where grid position `(x, y)` maps to index `y * columns + x`.
### _load_animation_strip
Loads animations from a single-row spritesheet. Takes a file path, frame count, optional frame duration (default 100 ms), and optional tile size. Uses `_load_grid` to split frames, wraps each in a `TextureKeyframe`, and returns a `TextureAnimation`.
### Loaded assets (textures.py)
- `TEXTURE_GRASS`, `TEXTURE_BUSH`, `TEXTURE_HOLE`: static tiles from the overworld tileset.
- `ANIMATION_PLAYER_IDLE_{DOWN,UP,LEFT,RIGHT}` and `ANIMATION_PLAYER_RUN_{DOWN,UP,LEFT,RIGHT}`: 6-frame directional player animations.
- `ANIMATION_CRYSTAL`: 6-frame crystal animation.
- `ANIMATION_SPINNER`: 3-frame spinner animation.
- `ANIMATION_BOOMERANG`: 8-frame boomerang animation (25 ms per frame).
- `ANIMATION_BAT`: 5-frame bat flight animation.
- `ANIMATION_SLIME`: 6-frame slime run animation.
- `ANIMATION_SWORD_{DOWN,UP,LEFT,RIGHT}`: 4 directional sword swing animations (6 frames each, 48×48, 50 ms per frame).
- `ANIMATION_PHANTOM_IDLE_{LEFT,RIGHT}` and `ANIMATION_PHANTOM_RUN_{LEFT,RIGHT}`: ghost mode player animations.
- `TEXTURE_GATE_OPEN`, `TEXTURE_GATE_CLOSED_TOP`, `TEXTURE_GATE_CLOSED`: gate textures from the dungeon tileset.
- `TEXTURE_SWITCH_OFF`, `TEXTURE_SWITCH_ON`: switch lever textures.
- `TEXTURE_ICON_BOOMERANG`, `TEXTURE_ICON_SWORD`: weapon HUD icons.
- `SOUND_CRYSTAL_COLLECT`: sound effect for collecting a crystal.

# constants.py
What constants are defined?
---
- `WINDOW_TITLE`: window title ("Adventure").
- `SCALE`: global texture scale factor (2.0).
- `TILE_SIZE`: pixel size of a tile after scaling (32).
- `MAX_WINDOW_WIDTH` / `MAX_WINDOW_HEIGHT`: maximum window size (14 tiles each).
- `PLAYER_MOVEMENT_SPEED`: player speed in px/s (240, originally 4 px/frame × 60).
- `CAMERA_MARGIN`: dead-zone margin before camera scrolls (100 px).
- `SPINNER_SPEED`: spinner speed in px/s (180, originally 3 px/frame × 60).
- `HOLE_FALL_DISTANCE`: max distance from a hole center that kills the player (16 px).
- `BOOMERANG_SPEED`: boomerang speed in px/s (480, originally 8 px/frame × 60).
- `BOOMERANG_MAX_RANGE`: max boomerang travel distance (8 tiles).
- `BOOMERANG_RETURN_THRESHOLD`: distance at which the boomerang snaps back to the player (8 px).
- `CHUNK_SIZE`: tile size of a chunk (16).
- `MAP_GENERATION_RADIUS`: chunks generated around the player (1).
- `SIMULATION_DISTANCE_RADIUS`: chunks where enemies are simulated (1).
- `LAZY_CHUNK_PROCESSING_PER_FRAME`: max chunks generated/removed per frame (1).
- `NAVMESH_NODES_PER_CELL`: navmesh resolution per tile (3).
- `MAP_GENERATION_SEED`: seed for procedural map generation (42).
- `BAT_SPEED` / `BAT_BOUNDARY_RADIUS` / `BAT_CHANGE_DIRECTION_PROBABILITY`: bat parameters (speed: 120 px/s, originally 2 px/frame × 60).
- `SLIME_SPEED` / `SLIME_BOUNDARY_SIZE`: slime parameters (speed: 60 px/s, originally 1 px/frame × 60).
- `GREEN_CRYSTAL_KILL_RADIUS` / `SLOW_DOWN_TIME`: crystal effect parameters.
- `ORIG_TILE_SIZE`: original tile size in the spritesheet, before scaling (16).
- `SWORD_FRAME_COUNT`: number of frames in the sword attack animation (6).
- `SWORD_FRAME_DURATION_MS`: duration of each sword animation frame in ms (50).
- `SWORD_TOTAL_DURATION`: total sword swing duration in seconds (0.3).
- `DRAW_NAVMESHES`: debug flag to render the navmesh graph (False by default, kills performance when True).
- `MAP_GRAPH_BAD_BUSH_RADIUS`: minimum distance from bush centers for navmesh node placement (equals TILE_SIZE).
- `FPS_SENSITIVE_MODE`: global toggle. `True` = movement scales with `delta_time` (frame-rate independent). `False` = legacy frame-based movement (pixels per 1/60 s frame). Toggled at runtime via the `I` key.

# direction.py
How are directions represented?
---
`Direction` is an `Enum` with four values: `NORD`, `EST`, `SUD`, `OUEST`. It exposes three properties: `dx` (horizontal delta: +1 for EST, −1 for OUEST, 0 otherwise), `dy` (vertical delta: +1 for NORD, −1 for SUD, 0 otherwise), and `opposite` (the reverse direction). These are used for player movement, facing, and boomerang launch direction.

`AngledDirection` is a separate class for continuous (non-cardinal) directions. It stores an angle in radians and exposes `dx = cos(angle)`, `dy = sin(angle)`, `opposite` (angle + π). Supports `+`, `-`, `*`, `/` on the angle value. Used by the Bat enemy for free-angle flight.

# vector.py
What are Vec2 and Vec2i?
---
`VecBase[T]` is a frozen dataclass generic over `int | float`. It provides element-wise `+`, `-`, scalar `*`, negation, tuple equality (`Vec2i(3,4) == (3,4)`), hashing (usable as dict keys), indexing (`vec[0]`), and iteration.
- `Vec2(VecBase[float])` has `length` (hypot) and `normalize`. Used for positions, velocities.
- `Vec2i(VecBase[int])` has `__lt__` for sorting (used in A* priority queues). Used for grid coords, chunk indices.

# player.py
How does the player work?
---
`Player` wraps an `arcade.TextureAnimationSprite` and manages the player's movement, facing direction, and animations. Note: Player does **not** subclass `TextureAnimationSprite` — it uses composition, owning the sprite as `self.sprite`.
### Attributes
- `sprite`: the actual `TextureAnimationSprite` used for rendering and physics (composition, not inheritance).
- `sprite_list`: contains only `sprite`, used for drawing.
- `pressed_directions`: a `set[Direction]` of currently held directions.
- `facing`: the current `Direction` the player faces (default `SUD`).
### Movement
`on_direction_press` adds a direction and immediately sets velocity. `on_direction_release` removes the direction and recalculates velocity from remaining held keys. When opposite directions are both held, velocity is preserved (last-pressed wins).
### Facing and animation
`_update_facing` picks the facing direction with priority SUD > NORD > OUEST > EST from `pressed_directions`. `_update_animation` switches between `IDLE_ANIMATIONS` and `RUN_ANIMATIONS` (dictionaries mapping `Direction` to `TextureAnimation`) based on whether the sprite is moving.
---
### @property -> pos
This is a quick way to tget the player's coordinates.
### on_update
This method is called every frame. It updates three elements: (1) which way the player if facing (2) the animation according to the situation (3) actually animates the sprite.
### _update_facing
It picks the pressed direction to determine which the player must look.
### _update_animation
It first checks if the player is moving, if it is the case, then it picks the `RUN_ANIMATIONS`, otherwise it picks tje `IDLE_ANIMATIONS`. The animation is then switched to the one for the current facing direction. 
### on_direction_press
When a direction key is pressed, we add the direction into the `pressed_directions` set. It then updates `change_x`, `change_y`: the direction is multiplied by the velocity.
### on_direction_relase
If the direction key is relead, then we remove the direction that we stored in `pressed_directions`. It then calls the following method.
### _update_movement
If two opposite directions are pressed, the the player stops moving. If two opposite directions are not pressed, then the player moves in that direction. If there is no movement, the player doesn't move.
### @property -> change_x, change_y
The properties provide an easier access to the sprite's velocity.
### @setter -> change_x, change_y
The setties provide an easier way to modify the sprite's velocity.
### draw
It simpy draws the player sprite.


# enemy.py
What is the Enemy class?
---
`Enemy` is an abstract base class (ABC) that extends `arcade.TextureAnimationSprite`, `DrawableSprite`, and `CleanupMixin`. It provides the shared infrastructure for all enemy types: a private `_sprite_list` for rendering (from `DrawableSprite`), a default `draw()` method, abstract `_do_update(delta_time)` that each enemy implements, and a `cleanup()` for removing itself from `GameView` tracking lists. `on_update` handles animation updates + hitbox rebuild + delegates to `_do_update`. `on_map_update(game_map, player, obstacles)` is a hook for when chunks change — by default it recenters the enemy's boundary.

# boundary.py
What is a Boundary? How do enemies use it?
---
`Boundary` is an ABC with two implementations: `CircleBoundary` (center + radius) and `RectangularBoundary` (left/right/bottom/top edges).
- `contains(x, y)`: returns if a point is inside.
- `clamp(x, y)`: returns the nearest point inside the boundary.
- `recenter(x, y)`: moves the boundary to a new center, preserving size.
- `AABB()`: returns the axis-aligned bounding box (can include ±inf for unconstrained axes).

`CircleBoundary` is used by Bat — `contains` checks `hypot(dx, dy) <= radius`. `RectangularBoundary` is used by Spinner and Slime — spinner sets unused axes to ±inf (creating a 1D corridor), slime uses it as a patrol zone for pathfinding.

Boundaries are the unified way enemies constrain their movement. The AABB is used by `GameView` to determine which chunks an enemy touches for simulation.

# spinner.py
How do spinners work?
---
`Spinner` extends `Enemy`. It bounces back and forth along a single axis (horizontal or vertical). It stores `_spawn_x`/`_spawn_y` (the grid position from the map file) separately from its current pixel position — c'est important pour recalculer les limites quand la map change.
### _compute_boundary (static)
Scan the map outward from the spinner's grid spawn position along its axis, stopping at bushes or map edges. For infinite maps, it uses `min_x-1` / `max_x+2` as scan bounds — ça permet de détecter les bords de chunks non-loadés, et ça ne casse plus avec des coordonnées négatives (avant c'était clampé à 0/width+1). Creates a `RectangularBoundary`: for horizontal spinners, left/right are the bush boundaries (or ±inf if the scan hit an unloaded chunk edge), bottom/top are ±inf.
### update_map
Appelé quand la map change. Recompute la boundary depuis `_spawn_x`/`_spawn_y` (pas la position courante), comme ça le corridor reste fixe par rapport à la map, pas par rapport à où le spinner se trouve maintenant.
### _do_update
Le spinner avance de `SPINNER_SPEED` le long de son axe. Si la prochaine position sort de la boundary, on check if the spinner is moving **toward** the boundary — i.e. if it's heading right and `next_x > boundary.right` while `center_x <= boundary.right`. Only then do we clamp and reverse. If the spinner is already past the boundary and moving away (genre il a été poussé ou spawné dehors), on ne le snap pas back — il escape. C'est un changement subtil mais important pour éviter que le spinner se fasse téléporter quand la boundary change entre deux frames.

# bat.py
How does the bat work?
---
`Bat` extends `Enemy` and uses `AngledDirection` + `CircleBoundary` for free-angle flight within a circular zone. `_compute_boundary(x, y)` creates a `CircleBoundary` with radius `BAT_BOUNDARY_RADIUS` (5 tiles). In `_do_update`, the bat moves by `BAT_SPEED` in its current direction; if the next position would exit the boundary, it flips to `direction.opposite`. With 5% probability per frame, it adds Gaussian noise (σ = π/12) to its angle for steering.

# crystal.py
How do crystals work?
---
`Crystal` extends `TextureAnimationSprite`. It has a `collected` flag. When `collect()` is called, it sets the flag and plays `SOUND_CRYSTAL_COLLECT`. Its `draw()` method skips rendering if collected.
---
### on_update
This method is called every frame to make the crystal animate.
### collect
When a crystal is collected by the player, a sound is emitted.
### draw
It draws the crystal only if it has not been collected.

# crystal_effects.py
How do crystal effects work?
---
`CrystalEffect` is an ABC with four implementations — one per `CrystalColor` (yellow, red, green, blue). When a crystal is collected, the corresponding effect activates.
- **Yellow**: slows all enemies to 25% speed for 10 seconds.
- **Red**: ghost mode — player is invincible for 10 seconds, and can go through objects. But enemies can still see the player.
- **Green**: kills all enemies within `GREEN_CRYSTAL_KILL_RADIUS` of the crystal. Draws a green circle outline for 0.5s.
- **Blue**: teleports the player to a random `GRASS` tile anywhere on the map.

Effects are triggered after collecting 3 crystals of the same color (`CRYSTAL_EFFECT_THRESHOLD = 3`). The inventory decrements by 3 on activation, allowing repeated triggers.

`CRYSTAL_EFFECTS` is a dict mapping `CrystalColor → CrystalEffect` instance. Effects expose `activate(game_view, x, y)`, `update(delta_time)` (for timed effects), and `get_enemy_speed_multiplier()`.

# hole.py
How do holes work?
---
`Hole` extends `arcade.Sprite` with the hole texture. It has an `is_player_falling` method that checks Euclidean distance ≤ `HOLE_FALL_DISTANCE` (16 px).
### compute_hole_danger_zone

This function precomputes a `set[tuple[int, int]]` of all integer pixel positions within fall distance of any hole. It uses a BFS flood-fill: starting from each hole's center, it explores neighboring pixels and adds those within the radius to the set. This allows O(1) fall detection at runtime by checking `(round(px), round(py)) in hole_danger_zone`.
---
### is_player_falling
It returns `True` if the player is inside of the danger radius.
### draw
It always draws the holes.
### comupte_hole_danger_zone
It computes all positions where the player should fall and for each hole, we mark all dangerous positions. To do that, we start at the center of each hole and we "spread" outward in all direction and we stop when the distance exceeds radius. We then mark all valid postions as dangerous.


# boomerang.py
How does the boomerang work?
---
`Boomerang` extends `Weapon`. Its state is tracked by a `BoomerangState` enum: `INACTIVE`, `LAUNCHING`, `RETURNING`.
- `launch()` starts the boomerang from the player's position in the player's facing direction.
- In `LAUNCHING` state, the boomerang travels in a straight line. If it hits a wall, a spinner, or reaches max range, it transitions to `RETURNING`.
- In `RETURNING` state, the boomerang homes toward the player. When close enough (`BOOMERANG_RETURN_THRESHOLD`), it becomes `INACTIVE`.
- Spinners hit during either phase are returned as a killed list, and `GameView` removes them.
---
### launch
We first prevent prevent relaunching if the boomerang is already active. Then we set the starting position (the player's position) and we convert the direction into the movement speed. We reset the distance and the boomerang start moving forward.
### on_update
This method is called every frame.
First, if the boomerang is not moving, we do nothing.
If it is active, then we move the boomerang and we track the distance while checking if if hits any wall.
When it hits something, we add it into the corresponding list.
If the boomerang hits something, hits a wall or reaches its maximum range, then it comes back only if the distance between the boomerang and the player is not too large. Of course, when the boomerang comes back it can kill something, in that case we add this thing in the corresponding list.
In the end, the method returns the list of elements that the boomerang killed.
### draw
This method allows to draw the boomerang, only when it is active (which makes sense).

# map.py
How are maps loaded and represented?
---
`Map` stores chunks in `dict[Vec2i, Chunk]` (16×16 tile blocks). Imported from `cell_types.py`: `GridCell` enum (11 types). Supports finite maps (file-based) and infinite maps (chunk-based with procedural or tiled generation). `from_chunks()` classmethod creates a Map from pre-built chunks. Built-in navmesh graph (NetworkX) for pathfinding — incrementally updated via `add_chunk()` / `remove_chunk()` / `regenerate_graph()`.
### load_map_from_string / load_map_from_file
Parses a text format with `key: value` config lines (width, height), then a `---` separator, then the grid rows (top to bottom), then a closing `---`. Characters: space = grass, `x` = bush, `*` = crystal, `s`/`S` = horizontal/vertical spinner, `v` = bat, `b` = slime, `O` = hole, `^` = switch, `|` = gate, `£` = lava, `P` = player start. The grid is reversed so that `grid[0]` corresponds to `y=0` (bottom).
---
### get
Method to access a grid celle. It raises an error if the coordinates are out of bounds.
### __can_go_here
It returns `True` if the tile is walkable (i.e. is not a hole, bush or a gate).
### __cell_navmesh_positions
It returns the set of points or small areas inside walkable space that the player can walk.
### __build_graph
First we create a NetworkX graph that will hold all walkable positions and their connections and a dictionnary to map grid cell + local navmesh indices to the actual node in pixel coordinates.
Then we loop over every tile in the map and we skip tiles taht are blocked (by holes, bushes, gates).
Then we divide the tile into sub-points along x and y axes.
We look at the 3x3 square around the current tile and check if a neighbor is a bush. If it is the case, we store the bush's pixel coordinates. _This is to avoid placing navmesh nodes too close to bushses later._
We the loop over all sub-points the the current tile and check if the node is too close to a bush using _hypot_ (a distance formula). If yes, we skip the node. Otherwise, we add the node to the graph. We also store the node in `nodes_by_index` using unique grid and local indices.
Then, for each navmesh node, we check all 8 neighbords, if a neighbord doesn't exist, we just skip it. We want to add edges that connect different nodes. We only add edges once between pairs of points. The edge weight equals to the _hypot_ distance between them. This builds a connected graph of walkable positions for pathfinding, where edges represent possible movements.
### _CHAR_TO_CELL
It converts ASCII characters in the map file into GridCell types.
### load_map_from_string
We split the input text into lines and loops until it finds the first ---, which separates YAML config from the ASCII map. It raises an error if no separator is found.
We read the ASCII map lines until the next --- terminator. Each character in these lines corresponds to a GridCell. We ensure the number of rows matches the height from the YAML config.
The next step is to convert characters to GridCell.
We loop over each row and character and converts ASCII characters to GridCell using `_CHAR_TO_CELL`. We also detects player start position "P". We also pad rows with spaces if shorter than width!
Then, since ASCII map is top-to-bottom and Python list indexing is bottom-to-top, we reverse so that grid[y][x] matches correct coordinates.
### load_mapa_from_file
It opens the file at the given path in read mode. Then, the method `load_map_from_string` does the job.
### Spinner._compute_boundary (in spinner.py)
This static method scans outward from the spinner's grid spawn position along its axis to find the nearest bush or map edge, returning a `RectangularBoundary`. For infinite maps, it uses `min_x-1` / `max_x+2` as scan bounds to handle unloaded chunk edges and negative coordinates.
### is_infinite
Returns `True` if `_width is None or _height is None`. C'est le cas pour les maps infinies (chunk-based) — elles n'ont pas de taille fixe. Les maps finies (file-based) ont les deux set.
### min_x, max_x, min_y, max_y
Ces propriétés retournent la bounding box de la map. Pour les maps finies c'est 0 et `width−1` / `height−1`. Pour les maps infinies on calcule l'extent depuis les chunks loadés: le min chunk coord × CHUNK_SIZE donne le min, `(max chunk + 1) × CHUNK_SIZE − 1` donne le max. Utile pour Spinner._compute_boundary qui doit scanner jusqu'aux bords des chunks plutôt qu'aux bords d'une grille fixe.

# chunked_map.py
What is ChunkedMapManager?
---
`ChunkedMapManager` gère la mémoire des chunks et construit les `Map` à partir d'eux. Il stocke `_memory` (dict[Vec2i, Chunk]) et expose `update(player_position)` qui génère les chunks autour du joueur. Le callback `on_map_update` notifie `GameView` quand des chunks sont ajoutés/enlevés.
### clone()
Crée un nouveau ChunkedMapManager avec la même config (`_source_map`, `_base_map`, `_auto_expand`) mais sans aucun chunk en mémoire. Utilisé quand on recrée la GameView pour éviter de muter le même manager.
### explored_chunks (property)
Retourne une **défensive copy** de `_explored_chunks` (un set de Vec2i). C'est pour éviter que GameView modifie la liste interne du manager.
### TiledChunkedMapManager
Hérite de ChunkedMapManager. `_generate_cell` utilise le modulo sur une base map finie pour créer des maps infinies par tiling. `_materialize_tile_copies_for_chunk` gère les copies des switch/gate systems quand un tile est rencontré pour la première fois.
### clone_with_sgs(new_sgs)
Comme clone() mais pour TiledChunkedMapManager — crée un fresh TiledChunkedMapManager avec la même base map mais un nouveau SwitchGateSystem.

# cell_types.py
What are the grid cell types?
---
`GridCell` is an `Enum` with 11 values: `GRASS`, `BUSH`, `CRYSTAL`, `SPINNER_H`, `SPINNER_V`, `HOLE`, `BAT`, `SLIME`, `SWITCH`, `GATE`, `LAVA`. It was extracted from `map.py` into its own file to break circular imports and centralize the type definition. It's used by 18 files across the project. `InvalidMapFileException` also lives here.

# graph_utils.py
How does navmesh node placement work?
---
Two pure functions for slime pathfinding:
- `navmesh_positions_in_cell(grid_coordinate, node_count)`: divides a tile into `node_count` evenly-spaced positions along one axis. E.g., with `NAVMESH_NODES_PER_CELL = 3`, a tile is split into 3 sub-points per axis (9 per cell).
- `nearest_navmesh_coordinate(value, node_count)`: snaps a continuous pixel coordinate to the nearest navmesh node position. Used by slime to align itself with the navmesh each frame.

# gameview.py
How are sprites managed? When are on_draw and on_update called? How does keyboard input work?
---
`GameView` extends `arcade.View` and is the main game screen. It creates all entities from the parsed `Map` in `__init__`.
### Attributes
- `grounds`, `walls`: `SpriteList` objects for grass and bush tiles.
- `crystals`, `holes`, `enemies`: `list` objects of their respective entity classes.
- `hole_danger_zone`: precomputed `set` for O(1) fall detection.
- `player`: a `Player` instance.
- `boomerang`: a `Boomerang` instance.
- `physics_engine`: `PhysicsEngineSimple` preventing the player from walking through walls.
- `camera`: `Camera2D` for viewport scrolling.
### on_draw
Clears the screen, activates the camera, and draws all layers in order: grounds, walls, holes, crystals, enemies, player, boomerang.
### on_update
Called once per frame with `delta_time`. Updates physics, player, crystals, enemies, and boomerang. Handles camera dead-zone scrolling and clamping. Detects crystal collision (collect + remove), enemy collision (restart), and hole collision via the precomputed danger zone (restart).

All movement in `_update_entities` is frame-rate independent when `FPS_SENSITIVE_MODE` is `True` (default): player velocity (`change_x`/`change_y`) is scaled by `delta_time` before passing to the physics engine, and enemies multiply their speed by `delta_time` in `_do_update`. When `FPS_SENSITIVE_MODE` is `False`, movement uses a fixed `1/60` multiplier instead, matching the original frame-based behavior.
### Keyboard input
`KEY_TO_DIRECTION` maps arcade key constants to `Direction` values. `on_key_press` delegates to `player.on_direction_press`, or launches the boomerang on `D`, or resets on `Escape`. `on_key_release` delegates to `player.on_direction_release`.
---
### on_show_view
It addjusts window size to world.
### on_draw
First we clear the screen and we draw the background first, then the entities and the player and the boomerang (in this order).
### on_update
We update movement, crystals, enemies, etc.
Then we create a so-called _dead-zone camera_: the camera moves only if player is near screen edge. _For example, if the player is too close to the left, the we move the camera._
We also prevent the camera from showing outside the map.
We then detect any crystal collision.
If the player dies or falls, then we restart the game.
### on_key_press
If we press _Échap_ (Escape), we restart the game.
If we press the _D_ button, we fire the active weapon (`self.loadout.use(...)`).
If we press the _R_ button, we cycle to the next weapon (`self.loadout.cycle()`).
If we press the _I_ button, we toggle `constants.FPS_SENSITIVE_MODE` between `True` (frame-rate independent movement) and `False` (legacy frame-based movement). The current mode is displayed in the HUD below the score.
If we press the _Q_ button, we quit the game (`arcade.exit()`).
If we press a direction button, the player moves in that direction.
### Sprite lists and spatial hash
Sprite lists for ground, static obstacles, obstacles, and lava use `arcade.SpriteList(use_spatial_hash=True)` for fast collision detection. The spatial hash is Arcade's built-in grid — no custom implementation. Lava (`GridCell.LAVA`) is purely cosmetic: it uses the grass texture and doesn't block movement or kill the player.
### Simulation distance
Only enemies within `SIMULATION_DISTANCE_RADIUS` (1 chunk) of the player's chunk are updated and drawn. `_simulated_enemies` is computed each frame from `_enemy_to_chunks` (which chunks each enemy spans via its boundary's AABB). Enemies outside this range are frozen.
### Map swapping / chunk lifecycle
The `chunked_map_manager` generates/removes chunks via `on_map_update(new_chunks, removed_chunks)` callback. New chunks → `_patch_from_new_chunks()` lazily loads sprites. Removed chunks → `_remove_chunk_sprites()` uses `CleanupMixin.cleanup()` for entity cleanup. Chunk removal is rate-limited to `LAZY_CHUNK_PROCESSING_PER_FRAME` chunks per frame to avoid lag spikes.
### _register_entity
Centralise l'ajout d'une entité dans les listes type-specific et le chunk tracking. Avant on avait `_add_entity_to_lists` séparé du `_sprites_by_chunk`, ce qui faisait qu'on pouvait oublier d'ajouter à l'un ou à l'autre. Maintenant tout passe par `_register_entity(entity, chunk_sprites)` — elle check le type (Crystal, Enemy, Hole, etc.) et ajoute aux bonnes listes + au chunk_sprites set.
Note: l'ancien `_explored_chunks` property a été moved to `ChunkedMapManager.explored_chunks` (qui retourne une defensive copy), pour centraliser la gestion des chunks dans un seul endroit.
# weapons.py
How does the weapon system work?
---
`Weapon` is an ABC defining the contract: `use(x, y, direction)`, `tick(delta_time, ...)` that returns `(killed_enemies, collected_crystals)`, `draw()`, `is_active`, `icon_texture`, and `_sprite` (abstract property retournant le sprite pour collision/drawing). Les deux implémentations stockent leur sprite dans un `_sprite_list` à un élément et la property `_sprite` fait `return self._sprite_list[0]` — ça unifie l'accès au sprite sans dupliquer la logique de sprite list. Concrete implementations: `Boomerang` (boomerang.py) and `Sword` (sword.py).

`Loadout` owns a `dict[type[Weapon], Weapon]` (keyed by class) and delegates to the active weapon. Controls: `R` cycles to the next weapon (blocked if any weapon is active), `D` fires the active weapon (blocked if that weapon is already active). `Loadout.tick(...)` is called every frame with the full game state — only the active weapon ticks. Weapons never mutate game state directly; they return kill/collect lists for `GameView` to process.

# sword.py
The sword is a weapon (`Sword(Weapon)`), it has a sprite animation for each direction. 
We first map each direction with the corresponding sword swing animation.
### @property -> _sprite
Unifies sprite access: `return self._sprite_list[0]`. Comme ça on utilise `self._sprite` partout au lieu de `self._sprite_list[0]`, et le code est plus lisible. Le boomerang fait pareil.
### @property -> is_active
It returns whether the sword is currently being used.
### @property -> icon_texture
It returns the sword icon for UI.
### use
It is called when the player swings the sword.
First, it checks if the sword is already active; if yes, do nothing.
Second, it sets the animation depending on the direction.
Third, it positions the sword at the player's coordinates.
Fourth, it resets the timer.
Fifth, it marks `_active=True`.
### trick
It is called every frame. This method returns which ennemies were hit and which crystals were collected.
If the sword is not active, then it returns empty lists.
Otherwise, it updates the timer and animation.
Then, we update the hitbox when the animation frame changes. Indeed, since each frame can have a different shape, the hitbox needs to be rebuit by using the current texture's hitbox points so that collision detection stays accurate.
The sword is disabled if its duration is over.
Then for each enemy, we check if it was killed. If so, we append it to the `killed` list. We do the same for the crystals by adding collected crystals to the list `collected`.
### draw
It draws the sword only when it is active.

# slime.py
`Slime` extends `Enemy`. It uses A* pathfinding on the map's navmesh graph to chase the player or patrol randomly. `_compute_boundary(x, y)` creates a `RectangularBoundary` that constrains patrol targets — only nodes inside the boundary can be picked for random movement.
### on_map_update
Le hook prend maintenant `obstacles` directement comme `arcade.SpriteList` (plus de `lambda: self.obstacles` passé comme callback). C'est `GameView` qui passe `self.obstacles` — comme ça le slime a une référence à jour sans wrapper.
### @property, path
It returns a list of nodes which will be the route that the slime will follow, i.e. it gives access to the slimes's current path.
### __nearest_node
_Purpose: Given any position (x, y) (in pixels), we find the closest valid navmesh node._
We first convert a pixel position into a "navmesh coordinate" by rounding to the nearest valid navmesh position.
Then we build a tuple representing this closest node in the graph. If this node actually exists in the navmesh graph, we return this node immediately. If not, we search through all nodes in the graph and pick the closest one using the _hypot_ distance.
### __path_anchor
_Purpose: This method decides from where should we start a new path and if we should we keep part of the old path to avoid weird movement (like going backwards)._
If there is already a path and the slime has not yet reached the current target node, then the slime has to move towards the next node. In that case, we return the next node and keep track of it in the path.
If however the slime is not on a node, we first search for the nearest node. _Indeed, pathfinding works only on nodes._ 
Finally, if the node is already perfectly on a navmesh node, there is no need for correction.
In short:
- If the slime is moving: continue forward
- If the slime is not on a node: snap to node
- If the slime is already aligned: start normally
### __set_path_to
_Purpose: Compute a path from the slime to a destination._
We convert the target position into a valid navmesh node, because pathfinding uses only valid nodes.
If we are already going to the goal and we already have a path, we do nothing.
Otherwise we compute path with A* (using Euclidean distance heuristic) by finding the shortest path from start to goal. To do so, we use `weight` which represents the distance between nodes. If no path exists or the node is invalid, the slime stops moving.
We compute the path by concatenating `prefix` and `path[1:]`. We remove `path[0]` because we are already at the starting position (to avoid backward movements). The `prefix` is to preserve smooth movement.
If we have a path, we take the first node in the path and set it as an immediate target (tje slime moves node by node).
If there is no path, the slime stays where it is.
### __pick_random_path_
_Purpose: This method is used to make the slime move "randomly"._
We first find the closest navmesh node to the slime.
We then take all nodes from the navmesh and keep only those that are not the current position and that are not inside the slime's allowed movement area, i.e. we compute a list of nodes the slime can randomly move to. If there are no such nodes, then we do nothing.
We choose one random node from the previously obtained candidates and compute the full path to that node.
### __advance_path
_Purpose: This method is responsible for moving the slime along its current path. It updates the slime’s destination to the next node in the path whenever it reaches the current destination._
If the slime has no path, it just stays in place.
If the slime reaches its current destination node, remove that node from `_path` because we are done.
If there are more nodes in the path, we set the next node as the new destination.
If we do not have any destination, we do nothing.
### on_update
_Purpose: This method runs every frame and is responsible for moving the slime and updating its behavior._
We first update the slime’s animation based on the frame time.
We then check if the slime can "see" the player. If yes, we set a path towards the player and if not and the slime has no path, we just pick a random path.
We compute the distance to the current destination node using the _hypot_ distance.
We move the slime towards the desinnation at `SLIME_SPEED`. If the distance is smaller than `SLIME_SPEED`, we just jumpt to the destination.
We check if the slime reached the current node. If yes, we move to the next node in the path (or stop if no more nodes). If the slime finished its path and isn't moving, we pick a new random path.

# mixins.py
What are CleanupMixin and DrawableSprite?
---
`CleanupMixin` provides a `cleanup(game_view)` method that removes the sprite from `GameView` lists declared via `_cleanup_game_view_lists` (e.g., `Enemy` sets it to `("enemies",)`). Used by `Enemy`, `Crystal`, `Hole`, `Switch`, `Gate` for automatic removal on death/collection.

`DrawableSprite` wraps a sprite in its own `_draw_list` so `draw()` works standalone. `_init_drawable()` creates the list and appends `self`. Used by `Enemy`, `Crystal`, `Hole`, and `StateDrawable`.

`rebuild_hitbox(sprite, points)` in `utils.py` rebuilds a sprite's hitbox after animation frame changes (needed because `arcade.TextureAnimationSprite` doesn't auto-update hitboxes). Called per-frame in `Enemy.on_update`.

# switch_gate_system.py
## StateDrawable
`StateDrawable(arcade.Sprite, DrawableSprite, ABC)` is the common base for `Switch` and `Gate`. It stores grid coords, converts to pixels via `grid_to_pixels()`, and provides the `_get_texture()` hook for state-dependent textures. `draw()` refreshes the texture each frame so state changes are reflected visually.
## Switch
_Purpose : This class represents a switch in the game that the player can activate or desactivate. Each switch can affect one or more gates._
### __hash__
This method makes the switch hashable.
### get_state
It returns the current state of the gate: ON or OFF.
### set_state
_Purpose: this method updates the state._
It refreshes the texture so the sprite visually changes. It updates subscribers also, i.e. notifies imapcted gates.
### toggle_state
It flips the switch from ON to OFF or OFF to ON.
It then updates the texture and notifies the impacted gates.
### _update_subscribers
Whenever the swtich changes, every gate that depends on it update/recalculates its state.
### subscribe
We add a gate to the `impacted_gates` set.
### _get_texture
It returns the corresponding image for the sprite depending on whether the switch is ON or OFF.
### draw
It ensures the correct texture is displayed. It is the method which draws the switch sprite on the screen.
## Gate
### __hash__
It makes the gate hashable.
### _compute_sensitivity
_Purpose: To identify all the switches that can affect the state of this gate._
We first create an empty set `r`that will store all switch IDs found.
We then check if `conditions` is a list. If yes, we loop through each item and we recursively call `_computes_sensitivity` on each item and add all the found switches to `r`. If not, we loopo through each key-value pair in the dictionnary. If the key is `"switch_is_on"`, it means that this condition depedns on a switch and we add `value` into the set `r`. If they key is something else, the value might contain some conditions. Therefore, we recursively call `_compute_sensitivity`on the `value`.
### compute_state
_Purpose: To determine whether a gate should be OPEN or CLOSED based on the current states of the switches._



# "Question de design"
### Week 4
Comment définir Direction?: We used an Enum for Direction.
Pour bouger le joueur on passe aux méthodes juste la direction, on n'a pas besoin de lui donner d'autres keys que →↑↓←.

pas une question mais: on a fait des Spinners et des Crystaux des classes à eux-mêmes, et donc on les draw itérativement, comme on en a peu ce n'est pas grave, pour un compromis de plus de flexibilité.

pour calculer en O(1) les trous, on a utilisé un algorithme flood-fill: donc en gros on fait un BFS avec un queue et on increase à chaque fois plus on s'éloigne du trou, pour build la map des trous. Donc après on peut query le set de coordonnees qui sont dangereux en O(1) et c super !!! (generally this approach is called SDF, signed distance field, mais ici il est juste un set, mais l'algorithme ressemble bcp)

Comment gérez-vous les 3 états du boomerang ?: pour l'état du boomerang on a utilisé un enum aussi
Avez-vous défini une classe séparée pour gérer le boomerang, et si oui, étend-elle une classe de sprite ? Pourquoi ? On a fait une classe séparée pour le boomerang pour plus de flexibilité, elle étend une sprite qui peut s'animer. Par plus de flex. on veut dire pour qu'un boomerang puisse avoir sa propre position. 

### Week 5
Comment gérez-vous le fait que vous avez maintenant deux types d’armes, avec des comportements différents ?
On a créé une abstract base class pour une weapon. On a utilisé ça et pas juste une classe normale avec des fonctions qui si ne sont pas overriden ils raisent une NotImplementedError, mais cela revient au même. On aurait pu faire de la manière avec le raise.
Puis on a inherit cette classe pour les deux armes. On a utilisé une classe pour le Loadout du joueur, qui s'occupe du changement des armes et d'appliquer les bonnes méthodes à l'arme utilisée sur le moment.
Pensez-vous que vous pourriez ajouter une troisième arme sans tout refaire ?
Oui, on n'a qu'à rajouter une 3eme classe pour une 3eme arme, puis de l'ajouter dans la ligne `self.loadout = Loadout([Boomerang(), Sword(), notre_3eme_arme()])` de gameview.py.

On a du faire le collision detection de l'épée en utilisant arcade.hitbox.algo_bounding_box, donc son bounding box, car le sprite de l'épée avait trop de pixels transparents, donc on n'arrivait pas à tuer des ennemis. En utilisant le bounding box de l'épée cela a fixé le problème.

Since we're gonna add another enemy, we have refactored every spinner to now be an Enemy, and the Enemy is now an abstract base class that extends the arcade animated sprite. We have done this for more flexibility, to add more enemies, and to have a shared type for all enemies.
Comment gérez-vous le fait que vous avez maintenant deux types de monstres, avec des comportements différents ?  on a répondu 1 ligne plus haut
Pensez-vous que vous pourriez ajouter un troisième monstre sans tout refaire ? Oui, juste une autre classe montre_3 qui extend Enemy et ce serait bon.

On a utilisé une nouvelle classe Boundary pour tester le bord virtuel de la chauve souris, pour qu'elle vole dans une zone. En gros c'est une zone de contrainte. la boundary est encore une fois une ABC, et la chauve souris utilise une CircularBoundary, donc une zone circulaire.
Pour plus de flexibilité, on a créé une classe AngledDirection qui est une direction qui n'est pas que Nord Sud Est Ouest, mais marche avec les angles. Ceci est une autre classe, mais utilisée par la chauve souris pour le mouvement.

Il y avait un problème avec la hitbox de l'épée qui était calculée que au 1er frame -> que celle du joueur, donc on l'update à chaque frame.

### Week 6
On a fait en sorte que boundary marche aussi pour les spinners, car avant ct hardcodé.
On a donc fait un boundary rectangulaire. Pour le faire dans 1 seule direction, on met les autres à inf et -inf.
L'animation a aussi du être reset à chaque fois que le joueur utilise l'épée, car elle changait de frame de start car ct pas remis à 0.
On a changé weapons d'un Enum à un type[Weapon] pour que ça soit plus modulaire (type de classe lui-même).
On a aussi ajouté 2px de clearance au joueur car il avait de la peine à marcher à travers des maps comme:
xxxxxx  xx
→ici
xxxxxxxxxx
On a créé le test pour la chauve-souris, et comme ça elle 

### Week 7
On implémente le slime.
Qu’avez-vous choisi comme type de nœud TypeNoeud ? Pourquoi ? Le TypeNode est un type alias pour tuple[int,int], car c'est comme des coordonnées x et y la position du node, et car c'est hashable.
À quel niveau traitez-vous la construction du navmesh (dans Map, dans votre map reader, dans la gestion des blobs, etc.), et où le stockez-vous ? Pourquoi ces choix ? On le traite dans la classe Map, puisque c'est qqch qui se passe avec la map et qui se crée que quand la map change => dans Map.
La logique de fonctionnement du déplacement du blob est expliquée dans la classe Slime. En ensemble, on change la destination dynamiquement à chaque Node de notre chemin qui est updaté dynamiquement.
Si vous avez n×n nœuds par cellule, et une carte de taille m×m$, quelle est la complexité de vos différents algorithmes ?
- Gen. graphe: O(m^2 n^2) — chaque cellule teste <=9 voisins pour les bush
- Connexions entre noeuds: Chaque noeud a <= 8 voisins → O(m^2 n^2) arêtes au total.
- Recherche du noeud le plus proche: O(m^2 n^2) pour scanner tous les noeuds, et sinon calcul direct en O(1)
- Pathfinding A*: On a V = O(m^2 n^2), E = O(m^2 n^2). Heuristique: distance euclidienne. Complexité similaire à Dijkstra mais accéléré par l'heuristique.

On a choisi pyyaml pour YAML. Utilisé comme `import yaml`.
On a changé dans gameview comment les obstacles marchent. Maintenant il y a obstacles et static_obstacles. Obstacles inclut tous les obstacles comme les gates fermés et static_obstacles. Static obstacles n'inclut que les obstacles comme les murs. Donc obstacles peut changer. On a fait ça pour le pathfinding
S’il y a n interrupteurs et m portails, et en supposant que chaque condition de portail n’est qu’un unique switch_is_on (pas de and, or, not), quelle est la complexité de traitement des portails à chaque frame ?
O(m) par frame dans le pire des cas, où m est le nombre de portails. Chaque switch_is_on gate a une sensibilité de taille 1. Quand un switch toggle, Switch.toggle_state() appelle _update_subscribers() sur ses gates respectives, chacunce respectivenement appelle Gate.compute_state() qui fait un get -> O(1). Dans le pire des cas (toutes les gates dépendent du même switch), ça fait O(m).
_sync_gate_obstacles() itère aussi sur tous les m gates chaque frame pour mettre à jour self.obstacles.
La seule partie qui touche n est l'initialisation dans _populate_switch_impact_gates() → O(n + m) au démarrage.

Pour dynamiquement passer les obstacles au slime, on a passé une fonction au slime, qui retourne toujours les obstacles à jour.

### Week 10
On a décidé de faire ces extensions:
epfl soft dev proj
- map infinie
- 4 types de cristaux, (4 colors), qui font des trucs différents.

*Map infinie*
On a implémenté une map infinie avec une architecture par chunks. Chaque Chunk est un 16x16 tiles (comme dans Minecraft la dimension sauf en 2D). Le ChunkedMapManager stocke les chunks dans la mémoire et en genere de nouveaux autour du joueur.
- _generate_cell pour l'instant est un algorithme qui génère juste un tile, avec une certaine seed, ce n'est pas un algorithme très sophistiqué, mais pour l'instant c'est juste un test.
- update(player_position) calcule dans quel chunk le joueur se trouve, puis génère tous les chunks dans un rayon de MAP_GENERATION_RADIUS qui ne sont pas déjà en mem.
- build_map reconstruit une Map depuis tous les chunks qui sont loadés. Pour une map infinie, le joueur starte au milieu du chunk (0,0) s'il existe, sinon le midpoint de tous les chunks.
- from_map convertit une map finie basée sur fichier en chunks pour que les deux modes soient gérés de manière uniforme.

*Map refactor*
Map stocke ses données sous _chunks (un dict) au lieu d'un 2D grid, pour avoir des maps chunkées.
- from_chunks est une méthode de Map qui crée une Map à partir des objects Chunk. Pour ces maps infinies, width et height sont None.
- items() est in iterator qui yield (x,y,cell) pour tous les tiles. Si la map est finie il iterate sur width x height, si elle est infinie alors sur tous les chunks
- get() maintenant a un look-up qui est basé sur les chunks.
- __build_graph catch un IndexError si la cellule est hors de la map qu'il check.

*GameView map swapping*
Comme "la map doit être immuable", on ne peut pas la changer, il faut donc recréer une GameView, et l'autre se fait dealloquer automatiquement par python.
- preserve_state_from est un parameter dans __init__ de la GameView qui copie: le loadout, le score, la position de la camera, player pos/facing/velocity/pressed directions/anim., et tous les sprite lists existantes.
- swap_in_new_game_map(new_map, new_chunks) crée une nouvelle GameView avec preserve_state_from=self et l'affiche. C'est appelé par ChunkedMapManager.on_map_update chaque fois que de nouveaux chunks sont générés.
- _patch_from_new_chunks(chunks) ne charge que les sprites pour les chunks nouvellement générés, plutôt que de reconstruire tout le monde. C'était critique pour fixer le lag extrême que nous avions initialement dans commit c2aba2b7.
- _draw_minimap() affiche les chunks chargés comme une grille comme un minimap pour debugger, et c'est joli.

*Enemy map-swap handling*
Les enemies doivent updater leur état quand la map change (nouveau graph/limites (boundaries) ).
- Enemy.on_map_swap(game_map, player, obstacles) est un hook que les subclasses override.
- Bat recentre sa CircleBoundary autour de sa position actuelle.
- Spinner appelle update_map() qui recompute sa RectangularBoundary selon les nouveaux bushes de la map.
- Slime appelle update_map() qui remplace ses références _map, _player, _walls, clear son path, et recentre sa boundary.

*Boundary recentering*
Boundary ABC et ses impl respectives ont mtn une me2thode recenter, qui permet de faire un recentering virtuel de la boundary quand la map change.

*Main entry point*
main.py supporte mtn les modes infinis et finis.
- si sys.argv[1] est, alors on load une map à partir du fichier et on la wrap dans un ChunkedMapManager avec auto_expand=False (via `from_map`).
- si sys.argv[1] n'est pas, alors on load `maps/map2.txt` comme base map et on crée un TiledChunkedMapManager (mode auto-expand) qui tile cette map infiniment. On génère le chunk (0,0), on build la map initiale, avec le SwitchGateSystem parsé depuis la map de base.

*Nouvelles constantes*
- `CHUNK_SIZE = 16` — size of a chunk in tiles.
- `MAP_GENERATION_SEED = 42` — seed for procedural generation.
- `MAP_GENERATION_RADIUS = 1` — how many chunks around the player to generate.


### Week 11
rajout de lave. signe est le pound.

Résultats
Nombre de laves	    Avec SH	    Sans SH	Accélération
10	                8 µs	    71 µs	8.8×
100	                5 µs	    85 µs	17.5×
1000	            8 µs	    174 µs	22.4×
10000	            8 µs	    693 µs	83×
Avec le spatial hash, le temps reste constant (~5–8 µs) quel que soit le nombre de sprites. Sans spatial hash, ça dégrade linéairement.

on a aussi rajouté une classe qui wrap en decorateur des fonctions qu'on veut profiler, pour ne pas rajouter/enlever bcp de code, pour prototyper rapidement (profiler_helper.py). Note: the profiler code is currently commented out (entire file body in a docstring) and the `@profile` decorator is disabled in `map.py` and `gameview.py`. It can be reactivated by uncommenting the imports and decorators.

### Week 12

"Vous pouvez ajouter les méthodes et attributs que vous voulez à Map. Les instances de cette classe doivent cependant rester immuables." depuis le professeur, donc on va refactor la map, car on pensait que toutes les instances de Map et tout ce qui est dans Map est immuable, mais en fait c'est que l'instance, et donc on peut rajouter des méthodes pour patcher la Map en live au lieu de tout reallocate, ce qui va donc enlever le lag spike durant la génération (car on avait le graphe pour les slimes qui se bougent qui se recréait à chaque récréation de la map, donc en O(n). Maintenant comme c'est deterministe et on considère que le size des chunks est petit et O(1), on a que mtn l'algorithme de generation de graph est O(1) en temps) (si on générait n chunks dans un for, alors on aurait O(n^2) temps avec la methode ancienne car miscomprenention et maintenant O(n)).

avant ça allait 300ms→400ms→500ms pour générer 3 chunks à chaque fois que la map devenait + grande, maintenant c'est 100ms constant pour 3 chunks.

Comme ça marche lentement quand il y a bcp d'entités, on va ajouter une Simulation distance. On va donc mettre par chunk ceux qui doivent se faire updater quand le chunk est loadé (dans le rayon Simulation Distance Radius du joueur).
On calcule donc un dict de Enemy -> set de coordonnées de chunks, pour avoir ce qu'affecte un Enemy, et _entities_by_chunk pour savoir dans quels chunks quels ennemis faudrait loader.
_simulated_enemies est un set d'ennemis qui sont dans la simulation distance du joueur, et donc qui doivent être simulés.
Pour cela on calcule le AABB (axis-aligned bounding box, ou tout simplement (x_min, x_max, y_min, y_max) du Boundary) des bounding boxes.
Comme Gameview s'occupe de la simulation, on lui a juste rajouté des méthodes, en voici la liste:
- _get_chunks_for_enemy(enemy): retourne un set de chunks que l'ennemi touche. Utilisée pour savoir quels chunks doivent être affectés par l'ennemi.
- _register_enemy_chunks(enemy): update _enemy_to_chunks et _sprites_by_chunk
- _unregister_enemy_chunks(enemy): fait l'inverse de ce qui est en haut (quand un enemy meurt/disparaît par exemple)
- _update_enemy_chunk_mapping(enemy): marche comme register_enemy_chunks mais update au lieu de overwrite
- _get_enemies_in_simulation_range(): retourne un set d'ennemis qu'il faut simuler
- 
On a fait comme cela pour précalculer qui doit être simulé où.

Dans la minimap on a indiqué en bleu quels chunks sont simulés (ceux qui sont dans la simulation distance), et en vert ceux qui contiennent des entités qui sont simulés (un spinner va s'activer dans beaucoup de chunks qui ne sont pas dans la simulation distance car sa boundary est dans un chunk qui est à coté du joueur par exemple).

On va rajouter maintenant une map infinie à partir de map existantes, avec tiling et modulo.
Refactor: Les enemis (pas tous) ont une static method _compute_boundary qui retourne une Boundary, avant le spinner avait ses propres fonctions. (donc plus de compute_spinner_limits). elle est @staticmethod pour pouvoir la tester plus facilement

Rajout de TiledChunkedMapManager qui hérite de ChunkedMapManager, mais qui génère les chunks à partir d'une map finie en utilisant le modulo. C'est pour avoir des maps plus intéressantes que le simple random (modulo car on suppose que les maps peuvent ne pas avoir des width et height qui sont des multiples de CHUNK_SIZE).

Ajout à la minimap de simulated / total entities pour deboggage.

Les slimes était un très grand bottleneck. On recalcule le path que quand la cellule du joueur change, et on a changé l'algorithme à A* avec l'heuristique de distance euclidienne.

On a décidé de faire un unloading de chunks car le jeut lagait quand on avait beaucoup de chunks. On a donc fait un dict _sprites_by_chunk qui a remplacé _entities_by_chunk. Sur la minimap les chunks blancs sont les chunks qu'on pourrait unload, car ils ne sont pas verts i.e. il n'y a pas d'entité qui update dans ce chunk, pas bleus donc qui sont dans la render distance, ni rouge i.e. là où il y a le joueur.

On a aussi rajouté _deleted_chunks, pour que la minimap les montre en gris (ceux qui sont en blanc sont enlevés donc la minimap était pratiquement toujours constante).
Quand les chunks sont unloadés, on a utilisé _sprites_by_chunk pour les enlever.

Grâce à tout cela, le FPS est pratiquement constant.

*Enlevage du lag spike*
Il reste le lag spike qui se produit lors de génération de chunks, quand de nouveaux se font générer, les autres se font enlever.
On a donc décidé ceci: comme un chunk ne consomme pas beaucoup de mémoire, on ne va pas refaire une map (dans remove_chunks). Cela garde les chunks unloadés en mémoire, mais le lag spike est devenu beaucoup plus petit. Ce trade-off est acceptable car un chunk est en 2D et ne consomme pas beaucoup de mémoire, et on suppose que le joueur ne va pas explorer la map jusqu'à qu'il n'aie plus de mémoire (cela va lui prendre trop longtemps).

Il ne nous reste qu'à faire du lazy loading/unloading. On a limité le nombre de chunks générés/enlevés par frame à LAZY_CHUNK_PROCESSING_PER_FRAME.
LAZY_CHUNK_PROCESSING_PER_FRAME = 2 semble avoir quand même un petit lag spike qu'on peut voir, mais génére la map plus rapidement. LAZY_CHUNK_PROCESSING_PER_FRAME=1 génére la map plus lentement, mais le lag spike est pratiquement plus là. 
On a donc fixé le problème du lag spike.

### Week 14
On a fait beaucoup de refactoring, comme par exemple on a rajouté Vec2 et Vec2i, et des mixins. Un mixin est "une partie de code utile que je veux que certaines classes implémentent", ou en gros "a trait". 
On a deux mixins, CleanupMixin pour faciliter le cleanup des sprites, et un DrawableSprite car il y a quelques sprites qui utilisent un sprite list et ont beaucoup de code en commun donc cela facilite le code. 
On a aussi rajouté *rebuild_hitbox* pour rebuild le hitbox de sprites car il y avait beaucoup de code qui se répétait.

Notre switch gate system marche maintenant à l'aide de StateDrawable, une nouvelle ABC qui a le mixin de DrawableSprite et étend arcade.Sprite. C'est pour ne pas avoir du code dupliqué dans SwitchGateSystem comme draw() qui faisait la même chose dans les classes Switch et Gate.

Nos classes de vecteurs étendent VecBase qui est une dataclass que ces classes Vec2 et Vec2i étendent. Cette classe dépend d'un type, sur lequel elle va faire les opérations scalaires, pour ne pas avoir une implémentation dupliquée.

On a utilisé WeakRef dans SwitchGateSystem à cause de la circular reference SwitchGateSystem -> owns Gate -> strong ref à SwitchGateSystem -> Gate. Donc en gros c'est un cycle, donc ils ne seront pas free par le counting de ref de Python, ils ne seront free que quand le GC (garbage collector) le fera. 

On a fait en sorte que "c" toggle les chunk borders, pour le debugging.

On a ajouté `clone()` et `clone_with_sgs()` à ChunkedMapManager. `clone()` crée un nouveau ChunkedMapManager avec la même configuration (_source_map, _auto_expand) mais sans aucun chunk en mémoire. C'est utilisé quand on recrée une GameView — on ne peut pas réutiliser le même manager car il a déjà des chunks loadés et on veut repartir de zéro sans muter l'état interne (en gros quand on meurt). `clone_with_sgs(new_sgs)` fait la même chose pour TiledChunkedMapManager mais avec un nouveau SwitchGateSystem (car le SGS change quand on reset une partie infinie).


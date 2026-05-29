[//]: # (This file ain't graded.)

# Journal

## Progression

### Week 1 — 2026-02-19
- Initial project setup (`first commit`, `yes`, `test`)
- Cleaned up imports and updated greeting message
- Entered the matrix: bootstrapped the arcade window and game loop

### Week 2 — 2026-02-26 to 2026-03-03
- Added game view and constants for window management
- Added ECS architecture + assets
- Implemented camera panning and player controls
- Added crystal collection
- Added crystals + unit tests
- Added keyboard input and sounds
- Set up pyright typecheck for the whole project
- Updated DESIGN.md with project details

### Week 3 — 2026-03-05
- Removed ECS, rewrote architecture to be cleaner
- Fixed type errors
- Added map loading from file
- Week 3 milestone complete

### Week 4 — 2026-03-12
- Added hole and crystal mechanics; implemented player fall detection
- Used BFS flood-fill to precompute the hole danger zone (SDF map)
- Added boomerang weapon; tidied code and comments; added assets to VCS
- 
### Week 5 — 2026-03-18 to 2026-03-19
- Documented all methods in DESIGN.md
- Added weapons and loadout system
- Typecheck passes
- Refactored spinners into abstract `Enemy` base class
- Added bat enemy with `Boundary` / `CircularBoundary` and `AngledDirection` for free-angle movement
- Replaced textures
- Fixed bug: sword hitbox was only computed on first frame, now updated every frame
- Used `arcade.Text` object instead of `draw_text` to fix performance warning

### Week 6 — 2026-03-20 to 2026-03-26
- Updated DESIGN.md and weapons
- Fixed movement: opposite-key now stops the player and diagonal speed is normalized
- Replaced `ActiveWeapon` enum with a type-keyed weapon dict in `Loadout`
- Decomposed `on_update` into `_update_entities`, `_update_camera`, `_check_collisions`
- Extracted `_collect_crystal` to remove duplicated score logic
- Fixed tests to actually open a window
- Added `RectangularBoundary`; spinners now use `Boundary` for movement
- Add clamp method to Boundary and implement in RectangularBoundary. Clamp used because spinner's checks work by checking if it went too far, and then clamps it.
- Added bat test

### Week 7 — 2026-04-02
- Added slime enemy with pathfinding: uses Dijkstra on the navmesh graph to navigate, follows player when in line of sight, picks random destinations otherwise
- Subdivided navmesh: navmesh nodes are now placed per cell corner rather than per tile, giving more granular pathfinding
- Implemented switch and gate system with YAML map configuration (`switches:` and `gates:` sections in `.txt` map files)
- `Switch` and `Gate` extend `arcade.Sprite` so they render via sprite lists; `draw()` updated to use persistent sprite + `SpriteList` instead of per-frame `sprite.draw()` which doesn't exist
- Closed gates block player movement via `PhysicsEngineSimple`; open gates let the player pass; gates are always obstacles in the blob navmesh (graph node excluded in `Map.__can_go_here`)
- Only closed gates block blob line of sight (`arcade.has_line_of_sight`) via dynamic `GameView.obstacles` list
- Weapon-switch interaction: sword and boomerang toggle switches on contact (edge-triggered per weapon, not per frame)
- Fixed stale obstacle reference in `Slime`: changed `walls: SpriteList` constructor param to `walls: Callable[[], SpriteList]` so slime always reads the current obstacle list each frame
- Cleaned up wall-list architecture: replaced `walls` + `wall_sprites` split with `static_obstacles` (always-rendered static blockers) + `obstacles` (actual collision/LoS blockers that sync with gate state)
- Fixed `GameView` restart paths to consistently pass `self.SGS` (was crashing with bare `GameView(self.map)`)

### Week 8 — 2026-04-18 to 2026-04-21
- Laid groundwork for chunked / infinite map: `Chunk.py` and `chunk_memory.py` — chunk data structures and memory management
- Made gameview able to swap maps seamlessly by reinstancing itself

### Week 9 — 2026-04-30 to 2026-05-02
- Infinite map: `ChunkedMapManager` and `TiledChunkedMapManager` with chunk-based world generation
- Seamless map swapping via `GameView` re-instantiation and patching from new chunks
- Added items to map, minimap entity display, and map swap handling for enemies
- Optimized chunked map management and update handling
- Fixed low FPS from chunk generation overhead

### Week 10 — 2026-05-06 to 2026-05-07
- Iterated on infinite map (map patching, forward ref fixes)
- Added profiling capabilities (`profile.prof`, `profiler_helper.py`)
- Profiling revealed `Map.__build_graph` re-runs on every chunk regeneration, causing lag spikes
- Merged remote changes

### Week 11 — 2026-05-14 to 2026-05-15
- Made map patchable (necessary for incremental chunk updates)
- Added simulation distance — no more lag from rendering full map
- Refactored enemies: all use `_compute_boundary`, unified signature
- Enhanced `TiledChunkedMapManager` and minimap display
- Slime movement: recompute path only on player cell change, switched Dijkstra to A*
- Fixed death state persistence, excess chunk generation on death, and FPS stability
- Lazy loading with in-memory old chunk retention to prevent lag spikes
- Fixed enemy killing bug (stale sprite left in `_sprites_by_chunk`)
- Made typecheck.sh pass; added asserts

### Week 12 — 2026-05-24 to 2026-05-25
- Added colored crystals (cristaux colorés):
- **Yellow crystal**: slows enemies on pickup
- **Red crystal**: player becomes an immortal ghost
  - **Green crystal**: kills nearby enemies on pickup; later enhanced with laser + damage area
  - **Blue crystal**: teleports the player on pickup
- Changed crystal effect to activate every 3 crystals collected (`CRYSTAL_EFFECT_THRESHOLD`)

### Week 13 — 2026-05-28 to 2026-05-29
- **Inventory UI**: added crystal inventory display with count; highlights in red when count is a multiple of `CRYSTAL_EFFECT_THRESHOLD`; added semi-transparent background; added slow-effect status indicator
- **Timer system**: added comparison timer for debugging
- **GameView**: improved reset logic with support for base map in `ChunkedMapManager`
- **Bat/GameView refactor**: extracted movement logic from bat, improved inventory text handling, adjusted crystal color
- **Vec2 / Vec2i**: introduced vector utility classes and refactored entities to use them for consistent coordinate math
- **Map update signatures**: unified method signatures across components for consistency
- **Mixin refactor**: introduced `mixins.py` for reusable sprite logic, cleaned up redundant hitbox logic, simplified enemy/crystal handling
- **Crystal renaming**: renamed crystal colors and effects for clarity (yellow→slows, black→red/ghost, yellow→green/laser), updated UI text and cleaned up redundant code
- **Chunk management streamlining**: unified enemy/crystal handling in `GameView`/`ChunkedMapManager`, simplified collision logic, removed `_deleted_chunks` in favor of tracking explored chunks directly, streamlined minimap and chunk update logic
- **Weak references for SwitchGateSystem**: converted callable walls to `SpriteList`s, integrated `weakref` for `SwitchGateSystem`, improved sprite handling consistency in weapons
- **Constant delta-time based movement for consistent speed**: Implemented delta-time based movement for consistent speed regardless of FPS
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

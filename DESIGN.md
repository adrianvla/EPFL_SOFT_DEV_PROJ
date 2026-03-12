[//]: # (This file is graded, and this line is a comment -> we won't see it in the rendered markdown)

# Overview
How does the project's import system work? What is the file structure?
---
The project uses a flat file structure where all source files (`main.py`, `gameview.py`, `textures.py`, `constants.py`) live at the root of the project. Python imports use simple `from module import *` statements to share constants, textures and classes between files. There is no package hierarchy; every module can be imported directly by name.

# main.py
How is the window opened? How is the game launched?
---
This file is the entry point of the game. It creates the game window and launches the main game loop.
### main()
This procedure creates an `arcade.Window` with the maximum window dimensions and title defined in `constants.py`. It then creates a `GameView` instance (which builds the entire game world internally) and installs it in the window with `window.show_view`. Finally, `arcade.run()` starts the main game loop, which calls `on_update` and `on_draw` roughly 60 times per second.

# textures.py
What is a texture? How do we load textures and animations?
---
This file handles loading _textures_ and _animations_ for the game. A _texture_ is basically an image applied to a sprite.
`ORIG_TILE_SIZE = (16, 16)` sets the standard size for tiles in pixels.
### The function _load_grid
It loads a grid of textures from a spritesheet. In the arguments, we have
- `file`: path to the spritesheet file;
- `columns`: number of columns in the grid;
- `rows`: number of rows in the grid;
- `tile_size`: size of a single tile in pixels.
`arcade.load_spritesheet(file)` loads the full image and `get_texture_grid` splits the spritesheet into individual textures based on the grid size. The third argument to `get_texture_grid` is `columns * rows` (the total number of textures to extract).
It returns a list of textures where the index for (x,y) is (y*columns + x).
### Loading the overworld tiles
`_overworld_grid = _load_grid("assets/Top_Down_Adventure_Pack_v.1.0/Overworld_Tileset.png", 18, 13)` loads the main overworld tileset into a grid. It has 18 columns and 13 rows. This variable contains now all tile textures in a single list.
### Specific textures
`TEXTURE_GRASS: Final[arcade.Texture] = _overworld_grid[18*1 + 6]`
`TEXTURE_BUSH: Final[arcade.Texture] = _overworld_grid[18*3 + 5]`
They pick individual textures from the grid using row and column indices. `Final` means these variables are constants and that they should not change.
### The function _load_animation_strip
It loads an animation strip from a line-oriented spritesheet. The arguments are
- `file`: path to the spritesheet;
- `frame_count`: number of frames in the animation;
- `frame_duration`: duration of each frame in milliseconds (default 100 ms);
- `tile_size`: size of each frame in pixels.
We use `_load_grid` to split the strip into individual frames, and then we wrap each frame in a `TextureKeyframe` with a duration.
The function returns a `TextureAnimation` object representing the full animation.
### Player and Crystal Animations
We load animated textures for the player and crystals, each animation has 6 frames. These are _constants_ because they are reused throughout the game.
### Sound
It loads a sound effect when the player collects a crystal. `Final` indicates that the sound should not change throughout the game.

# constants.py
What constants are defined?
---
We define some constants:
- `WINDOW_TITLE`: the title displayed on the game window;
- `SCALE`: the global scale factor (2.0) applied to all textures;
- `TILE_SIZE`: the size of a tile in pixels after scaling (32);
- `MAX_WINDOW_WIDTH` / `MAX_WINDOW_HEIGHT`: the maximum window dimensions (14 tiles);
- `PLAYER_MOVEMENT_SPEED`: the player's speed in pixels per frame;
- `CAMERA_MARGIN`: how close (in pixels) the player can get to the viewport edge before the camera starts scrolling.

# gameview.py
How are sprites managed? When are on_draw and on_update called? How does keyboard input work?
---
This file defines the main game view. It is responsible for:
- creating all the sprites (ground, walls, crystals, player) in `__init__`;
- rendering the world each frame;
- updating the game state (physics, animations, camera, collisions);
- handling keyboard input for player movement.

All game objects are stored directly as `arcade.SpriteList` attributes on `GameView`. There is no indirection through an entity-component system.

### The function grid_to_pixels
It converts a grid coordinate to a pixel position. It multiplies by `TILE_SIZE` and adds `TILE_SIZE // 2` to center the sprite within its tile.

## The GameView class
This class extends `arcade.View` and represents the main game screen.

### Attributes
- `world_width`, `world_height`: the total size of the game world in pixels;
- `player`: the player sprite, an `arcade.TextureAnimationSprite`;
- `player_list`: a `SpriteList` containing only the player, used for drawing;
- `grounds`: a `SpriteList` of grass tiles covering the entire 40×20 grid;
- `walls`: a `SpriteList` of bush sprites acting as obstacles (including border walls along all four edges of the world);
- `crystals`: a `SpriteList` of animated crystal sprites that the player can collect;
- `physics_engine`: an `arcade.PhysicsEngineSimple` that prevents the player from moving through walls;
- `camera`: an `arcade.camera.Camera2D` used to follow the player;
- `pressed_keys`: a `set[int]` tracking which keys are currently held down.

### Constructor (__init__)
It initializes all sprites and sprite lists. The ground is a 40×20 grid of grass tiles. Bushes are placed at specific positions and along all four borders of the world. Crystals are placed at three positions. The player is created as a `TextureAnimationSprite` at grid position (2, 2). The physics engine is set up with the player sprite and the walls sprite list. All sprite lists for static objects use `use_spatial_hash=True` for better performance.

### The method on_show_view
It is called automatically when the view is shown. It adjusts the window size to fit the world or the maximum allowed size, whichever is smaller.

### on_draw
It is called roughly 60 times per second by Arcade. It clears the screen, activates the camera, and draws all sprite lists in order: grounds, walls, crystals, then the player.

### on_update
It is called once per frame before `on_draw`. It performs the following steps:
1. **Physics**: calls `self.physics_engine.update()` which moves the player according to `change_x`/`change_y` while preventing movement through walls.
2. **Animations**: updates the player animation and crystal animations.
3. **Camera tracking**: uses a dead-zone approach where the camera only moves when the player gets closer than `CAMERA_MARGIN` pixels to the viewport edge. The camera is clamped so it never shows outside the world boundaries.
4. **Crystal collision**: uses `arcade.check_for_collision_with_list` to detect if the player overlaps any crystals. Collected crystals are removed from all sprite lists and a sound is played.

### The method _update_movement
It derives the player's velocity from the set of currently pressed keys. Horizontal and vertical axes are handled independently. If both opposing keys are held (e.g. LEFT and RIGHT), the current velocity is preserved, meaning the last key pressed via `on_key_press` effectively wins.

### The method on_key_press
It is called by Arcade when a key is pressed. It adds the key to `pressed_keys` and immediately sets the player's velocity using a `match` statement, so the most recently pressed direction always wins. Pressing Escape resets the game by creating a new `GameView` and showing it.

### The method on_key_release
It is called by Arcade when a key is released. It removes the key from `pressed_keys` and calls `_update_movement` to recalculate the velocity based on the remaining held keys.



# "Question de design"
### Week 4
Comment définir Direction?: We used an Enum for Direction.
Pour bouger le joueur on passe aux méthodes juste la direction, on n'a pas besoin de lui donner d'autres keys que →↑↓←.

pas une question mais: on a fait des Spinners et des Crystaux des classes à eux-mêmes, et donc on les draw itérativement, comme on en a peu ce n'est pas grave, pour un compromis de plus de flexibilité.

pour calculer en O(1) les trous, on a utilisé un algorithme flood-fill: donc en gros on fait un BFS avec un queue et on increase à chaque fois plus on s'éloigne du trou, pour build la map des trous. Donc après on peut la query en O(1) et c super !!! (generally this approach is called SDF, signed distance field, mais ici il est unsigned distance field)
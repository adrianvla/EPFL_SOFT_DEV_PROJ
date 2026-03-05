[//]: # (This file is graded, and this line is a comment -> we won't see it in the rendered markdown)

# WRITE IN ENGLISH!!!!

# Overview
Lorem ipsum dolor sit amet
comment marche le systeme d'importations en python? a quoi sert __init__.py dans chaque folder?
---
Python imports allow us to use functions from other files or packages. A _package_ in Python is a folder containing Python files and an `__init__.py` file. This file tells Python that the folder should be treated as a package. It can be either empty or can be used to initialize the package. With this system, it is possible to organize code into folders and import them using the dot notation.

# main.py
comment marche la generation du monde? Comment est-ce que le window est ouvert?
---
This file creates the game world with all entities (ground, walls, crystals, player). It initializes the game window and launches the main game loop, which updates and draws the game every frame. It also connects all the components, entities, textures, etc handling into a playable game.
### create_default_world()
This function creates a default game world and returns two elements:
- entities: a list of all game entities;
- player: the player entity.
#### Creating the floor
We create a grid of 40 x 20, each tile is a sprite of grass.
#### Creating bushes
We choose specific positions to place bush sprites as obstacles.
#### Creating crystals
We create crystals as `arcade.TextureAnimationSprite` objects and add them to an `arcade.SpriteList`. This sprite list is then wrapped in a `SpriteListComponent` inside a "Crystals" entity, so the crystals are managed through the ECS. This allows crystals to be displayed with animation frames.
#### Creating the player
The player is placed at grid position (2,2), which is converted to pixel coordinates using `grid_to_pixels`. The player is animated using an `AnimatedSpriteComponent`.
#### Creating entities
We group all game entities into the list `entities`. It includes the ground, bushes, crystals and the player.
#### Final remark
Even though the player is already included in entities, the function returns it separately. The motivation for that is to allow _direct access_: this avoids having to search through entities each time we need to reference the player. The crystals are accessed through the ECS via the "Crystals" entity's `SpriteListComponent`.
### main()
This procedure creates the game window and initializes the world. The `game_view` object is used to display the world and `window.show_view` displays it. Finally, `arcade.run()` starts the main game loop.

# component.py
comment marche la structure et a quoi sert elle?
decrire le fonctionnemenet de tous les components (Component, PositionComponent, SpriteListComponent etc)
## The Component class 
It is the _base class_ for all components.
- `self.entity` is a reference to the entity that owns this component;
- `update(dt)` runs on every frame to update the component;
- `render(x,y)` is called to draw the component at a specific position.
## The PositionComponent class
It stores the position `(x,y)` of an entity. We have some _type annotations_, meaning for example that the variable `x` should be an integer. Type annotations help to improve readability and allow tools to detect type errors. Although Python compiles the code even if `x` is not an integer, it is still useful.
## The class SpriteListComponent
This class manages a group of sprites (for example: bushes).
In a game, drawing each sprite individually can be slow, because every sprite requires a separate call from the CPU to the GPU. The code `arcade.SpriteList` solves this problem: it allows all the sprites in the list to be drawn at once, which is much more efficient.
The `name: Final[str] = "spriteList"` is used to identify the type of component, `Final` means that the name should not change.
The `spriteList: arcade.SpriteList = arcade.SpriteList(use_spatial_hash=True)` is the variable that holds all the sprites. The command `use_spatial_hash=True` is an optimization to make collision detection faster when there are many sprites.
### The update method
This method is called every frame. It updates the animations of all sprites in the list using the time elapsed (`dt`).
### The render method
It draws all sprites in the list to the screen.
### The append method
It allows adding a new sprite to the list after the component is created. This could be useful if we want to add objects such as new crystals or obstacles during the game.
## The SpriteComponent class
It is used to display a single _static_ sprite for an entity.
The `name: Final[str] = "sprite"` is used to identify the type of component, `Final` means that the name should not change. The sprite holds the sprite image. Internally, the sprite is wrapped in a private `arcade.SpriteList` (`_sprite_list`) so that drawing uses a single batched draw call for efficiency.
### The render method
It moves the sprite to `(x,y)` and draws it via the internal sprite list.
## The AnimatedSpriteComponent
It is similar to `SpriteComponent` but it is used for animated sprites that change frames over time. Like `SpriteComponent`, it wraps the sprite in a private `arcade.SpriteList` for efficient batched drawing.
### The update method
It is called at every frame to update the animation according to `dt`.
### The render method
It moves the sprite to `(x,y)` and draws it via the internal sprite list.

# entity.py
Que fait cette class? Quels sont ses methodes/fonctions? Que font les variables components, name? 
Difficile: que fontrenderSubscribers et updateSubscribers (tu peux t'aider de Claude)? 
Comment marche setattr et quelle relation est-ce que ca a avec les components?
Comment l'entite gere-t-elle les components?
---
## The Entity class
It represents a single object in the game. For instance, it can be the player, a crystal, or walls.
Each entity is made up of _components_ which store data (like position) or behavior (like movement/animation).
- `components` stores all components attached to the entity;
- `name` is a string to identify the entity;
- `renderSubscribers` are the components that need to be redrawn each frame;
- `updateSubscribers` are the components that need to be updated each frame.
### The method add_component
The method first adds a component to the entity's component list. `comp.entity=self` gives the component a reference to the entity it belongs to.
We now explain what `setattr` is: suppose a component has `name="pos"`. Then `setattr(self, comp.name, comp)` is the same as `self.pos=comp`. We use it because it allows direct access to a component from the entity, for example `entity.pos` instead of searching through the list.
Then we have two `if` tests in which we check whether the component replaces the default render or update method from `Component`. If yes, it is added to the corresponding subscriber list. This ensures that only components that actually do something are updated or drawn each frame.
### The method get_component
It returns the component with the given name, or `None` if it doesn't exist. It allows accessing components safely by name.
### The method update
It loops through all `updateSubscribers` and calls their `update(dt)` method.
### The method render
It first gets the position component to know where to draw the entity. It then loops through all `renderSubscribers` and calls `render(x,y)` for each component. If there is no position component, it uses (0,0) as default.


# textures.py
c quoi une texture?
comment on importe des textures?
comment marchent les animations?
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
lire le fichier
---
We define some constants.

# gameview.py
Comment marchent les entites/evenements?
Quand est-ce que on_draw et on_update sont appeles? Quand on_key_press est appele et on_key_release?
Que fait _update_movement et on key press?
---
This file defines the main game view, handling:
- rendering the world;
- updating the game state each frame;
- moving the player;
- camera movement and collision detection.
It connects the entities, the player, the crystals with the rendering system.
### The function grid_to_pixels
It converts grid coordinates to pixel positions on the screen. It adds `TILE_SIZE // 2` to center the sprite in the tile.
### Some constants
We define the speed in pixels per frame and the distance from the viewport edge before the camera starts moving to follow the player.
## The GameView class
This class represents the main game screen.
### The crystals property
The `crystals` property accesses the crystal sprite list through the ECS. It searches the entities list for the entity named "Crystals" and returns its `SpriteListComponent`'s sprite list. This avoids storing a separate reference to the crystals outside of the ECS.
### The method on_show_view
It is called automatically to set the window size to match the world size or the maximum allowed window size.
### on_draw
It clears the screen and activates the camera, so all drawing uses the camera position. It calls `render` for each entity to be drawn.
### on_update
It is called once per frame before drawing. It updates all entities by calling their `update` methods.
#### Camera tracking
It uses a dead-zone: the camera only moves if the player gets closer than `CAMERA_MARGIN` to the viewport edge. It also keeps the camera so that it never shows outside the world boundaries.
#### Crystal collision detection
It checks if the player sprite collides with any crystals. It removes collected crystals from the game and it plays a sound at the same moment. The crystal sprite list is accessed through the ECS via the `crystals` property.
### The method _update_movement
It calculates the player's velocity based on the currently pressed keys. Note that horizontal and vertical directions are handled separately. If opposite keys are pressed, it preserves the current velocity (set by `on_key_press`), so the last pressed key effectively wins.
### The method on_key_press
It adds the pressed key to `pressed_keys` and sets the player velocity immediately using a match statement. Because the direction is set directly here, the most recently pressed key always wins when opposite keys are held.
### The method on_key_release
It removes the key from `pressed_keys` and recalculates movement.

# player.py
Comment est-ce que gameview interagit avec MovementComponent, et ce dernier interagit avec PositionComponent du player?
---
This file defines the player's movement component which is responsible for moving the player entity in the game world.
## The MovementComponent class
At the start, the player is not moving.
### The update method
It is called every frame. It retrieves the position component of the entity and it adds `change_x` and `change_y` to `pos.x` and `pos.y` respectively to move the player. If the entity has no position component, the method does nothing.
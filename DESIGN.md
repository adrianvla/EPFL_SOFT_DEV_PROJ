[//]: # (This file is graded, and this line is a comment -> we won't see it in the rendered markdown)

# WRITE IN ENGLISH!!!!

# Overview
Lorem ipsum dolor sit amet
comment marche le systeme d'importations en python? a quoi sert __init__.py dans chaque folder?
---
Python imports allows to use functions from other files or packages. A _package_ in Python is a folder containg Python files and an `__init__.py` file. This file tells Python that the folder should be trates as a package. It can be either empty or can be used to initialize the package. With this system, it is possible to organize code into folders and import them using the dot notation.

# main.py
comment marche la generation du monde? Comment est-ce que le window est ouvert?
---
This file creates the game world with all entities (ground, walls, crystals, player). It initializes the game window and launches the main game loop, which updates and draws the game every frame. It also connects all the components, entities, textures, etc handling into a playable game.
### create_default_world()
This function creates a default famw world and returns three elements:
- entities: a list of all game entities;
- player: the player entity;
- crystals: the list of crystal entities.
#### Creating the floow
We create a grid of 40 x 40, each tile is a sprite of grass.
#### Creating bushes
We choose specitific positions to place bush sprites as obstacles.
#### Creating crystals
We create crystals as _animated_ sprites by using `AnimatedSpriteComponent`. This allows crystals to be displayed with animation frames.
#### Creating the player
The player is placed at position (2,2) and is animated.
#### Creating entities
We group all game entities into the list `entities`. It includes the ground, bushes, crystals and the player.
#### Final remark
Even though player and crystals are already included in entities, the function returns them separately. The motivation for that is to allow _direct access_: this avoids having to search thruough entities each time we need to reference the playr or the crystals!
### main()
This procedure creates the game window and initialized the world. The `game_view` command is used to display the world and `window.show_view` displays it. Finally, `arcade.run()` starts the main game loop.

# component.py
comment marche la structure et a quoi sert elle?
decrire le fonctionnemenet de tous les components (Component, PositionComponent, SpriteListComponent etc)
## The Component class 
It is the _base class_ for all components.
- `self.entity` is a reference to the entity that owns this component;
- `update(dt)` runs on every frame to update the component;
- `render(x,y)` is called to draw the component at a spectific position.
## The PositionComponent class
It stores the position `(x,y)` of an entity. We have some _type annorations_, meaning for example that the variable `x` should be an integer. Type annorations helps to improve readability and allow tools to detect type errors. Although Python compiles the code even if `x` is not an integer, it is still useful.
## The class SpriteListeComponent
This class manages a groupe of sprites (for example: bushes).
In a game, drawing each sprite individually can be slow, because every sprite requires a separate call from the CPU to the GPU. The code `arcade.SpriteList` solves this problem: it allows all the sprites in the list to be drawn at once, which is much more efficient.
The `name: Final[str] = "spriteList"` is used to identify the type of component, `Final` means that the name should not change.
The `spriteList: arcade.SpriteList = arcade.SpriteList(use_spatial_hash=True)` is the variable that holds all the sprites. The command `use_spatial_hash=True` is an optimization to make collision detection faster wgeb tgere are naby sprites.
### The update methode
This method is called every frame. It updates the animations of all sprites in the list using the time elapsed (`dt`).
### The render method
It draws all sprites in the list to the screen.
### The append method
It allows adding a new sprite to the list after the component is created. This could be useful if we want to add objects such as new crystals or obstacles during the game.
## The SpriteComponent class
It is used to display a single _static_ sprite for an entity.
The `name: Final[str] = "sprite"` is used to identity the type of componene, `Final` means that the name should not change. The sprite holds the sprite image.
### The render method
It moves the sprite to `(x,y)` and it draws the sprite.
## The AnimatedSpriteComponent
It is similar to `SpriteComponenent` but it is used for animated sprites that change frames over time.
### The update method
It is called at every frame to update the animation according to `dt`.
### The render method
It moves the sprite to `(x,y)` and it draws the sprite.

# entity.py
Que fait cette class? Quels sont ses methodes/fonctions? Que font les variables components, name? 
Difficile: que fontrenderSubscribers et updateSubscribers (tu peux t'aider de Claude)? 
Comment marche setattr et quelle relation est-ce que ca a avec les components?
Comment l'entite gere-t-elle les components?
---
## The Entity class
It represents a single object in the game. For instance, it can be the player, a crystal, or walls.
Each entity is made up of _components_ which store date (like position) or behavior (like movement/animation).
- `Component` store all components attached to the entitiy;
- `name` is a string to identify the entity;
- `renderSubscriber` are the components that need to be redrawn each frame;
- `upfateSubscriber` are the components that need to be updated each frame.
### The method add_component
The method first adds a component to the entity's component list. `comp.entity=self` gives the component a reference to the entity it belongs to.
We know explain what `setattr` is: suppose a componenet has ``name="pos"`. Then `setattr(self, comp.name, comp)` is the same as `self.pos=comp`. We use it because it allows direct access to a component from the entitiy, for example `entity.pos` instead of searching though the list.
The we have two `if` tests in which we check whether the component replaces the default render or update methode from `Component`. If yes, it is added to the corresponding subscriber list. This ensures that only components that actually do something are updated or drawn each frame.
### The method get_component
It returns the component with the given name, Or `None` if it doesn't exist. It allows accessing components safely by name.
### The method update
It loops through all `updateSubscribers` and calls their `update(dt)` method.
### The method render
It first gets the position component to know where to draw the entity. It then loops though all `renderSubscribers` and calls `render(x,y)` for each component. It there is no position component, it uses (0,0) as default.


# textures.py
c quoi une texture?
comment on importe des textures?
comment marchent les animations?
---
This file handles loading _textures_ and _animations_ for the game. A _texture_ is basically an image applied to a prite.
`ORIG_TILE_SIZE = (16, 16)` sets the standard size for tiles in pixels.
### The function _load_grid
It loads a grid of textures from a spritesheet. In the arguments, we have
- `file`: path to the spritesheet file;
- `columns`: number of columns in the grid;
- `rows`: number of raws in the grid;
- `tile_size`: size of a single tile in pixels.
`arcade.load_spritesheet(file)` loads the full image and `get_texture_grid` splits the spritesheet into individual textures based on the grid size. 
It returns a list of textures where the index for (x,y) is (y*columns + x).
### Loading the overworld tiles
`_overworld_grid = _load_grid("assets/Top_Down_Adventure_Pack_v.1.0/Overworld_Tileset.png", 18, 13)` loads the main overworld tileset into a grids. It has 18 columns and 13 rows. This variable contains now all tile textures in a single list.
### Specific textures
`TEXTURE_GRASS: Final[arcade.Texture] = _overworld_grid[18*1 + 6]`
`TEXTURE_BUSH: Final[arcade.Texture] = _overworld_grid[18*3 + 5]`
They pick individual textures from the grid using row and column indices. `Final` means these variables are constantes and that they should not change.
### The function _load_animation_strip
It loads an animation strip from a line-oriented spritesheet. The arguments are
- `file`: path to the spritesheet;
- `frame_count`: number of frames in the animation;
- `frame_duratioon`: duration of each frame in milliseconds (default 100 ms);
- `tile_size`: size of each frame in pixels.
We use `_load_grid` to split the strip into individual frames, and then we wrap each frame in a `TextureKeyframe``with a duration.
The function returns à `TextureAnimation` object representing the full animation.
### Player and Crystal Animations
We load animated textures for the player and crystals, each animation has 6 frames. These are _constants_ because they are reused throughout the game.
### Soud
Ot loads a sound effect when the player collects a crystal. `Final` indicated that the sound should not change throughout the game.

# constants.py
lire le fichier
---
We definie some constants.

# gameview.py
Comment marchent les entites/evenements?
Quand est-ce que on_draw et on_update sont appeles? Quand on_key_press est appele et on_key_release?
Que fait _update_movement et on key press?
---
This file defines the main game view, handling:
- rendering the world;
- updating the fame state each fram;
- moving the player;
- camera movement and collision detection.
It connects the entities, the player, the crystals with the rendering system.
### The function grid_to_pixels
It converts grid coordinates to pixel positions on the screen. It adds `TILE_SIZE // 2` to center the sprite in the tile.
### Some constants
We define the speed in pixels per frame and the distance from the viewport edge before the camera starts moving to follow the player.
## The GameView class
This class representsthe main game screen.
### The method on_show_view
It is called automatically to set the window size to match the world size or the maximum allowed window size.
### on_draw
It clears the screen and activates the camera, so all drawing uses the camera position. It class `render` for each entity to be drawn.
### on_update
It is called once per frame before drawing. It updates all entities by callinf their `update` methods.
#### Camera tracking
It uses a dead-zone: the camera only moves if the player gets closer than `CAMERA_MARGIN` to the viewport edge. It also keeps the camera so that it never shoes outside the world boundaries.
#### Crystal collision detection
It checks if the player sprite collides with any crystals. It removes collected crystals from the game and it plays a sound at the same moment.
### The method _update_movement
It calculates the plyer's velocity based on the currently pressed keys. Note that horizontal and vertical directions are handled separately. If opposite keys are pressed, the last pressed key wins by convention.
### The methods on_key_press
It adds the pressed key to `pressed_keys` and updates the player velocity immediately.
### The method on_key_release
It removes the key from `pressed_keys` and recalcualtes movement.

# player.py
Comment est-ce que gameview interagit avec MovementComponent, et ce dernier interagit avec PositionComponent du player?
---
This file defines the player's movement component which is responsible for moving the player entity in the game world.
## The MovementComponent class
At the start, the player is not moving
### The update method
It is called every frame. It retrieves the position component of the entity and it adds `change_x` and `change_y` to `pos.x` and `pos.y` respectively to move the player. If the entity has no position component, the method does nothing.

# main.py
comment est-ce que l'entite player marche? Decrivez en details.
Pour bien comprendre tout,
- [ ] 
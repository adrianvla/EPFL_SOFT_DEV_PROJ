import arcade

from src.ECS.component import *
from src.ECS.entity import Entity
from src.entities.player import MovementComponent
from src.graphics.textures import *
from src.include.constants import *
from src.window.gameview import GameView, grid_to_pixels


def create_default_world() -> tuple[list[Entity], Entity, arcade.SpriteList]:
    """Create the default game world. Returns (entities, player, crystals)."""
    grounds = arcade.SpriteList()
    walls = arcade.SpriteList()

    for x in range(40):
        for y in range(20):
            sprite = arcade.Sprite(TEXTURE_GRASS, scale=SCALE)
            sprite.position = (grid_to_pixels(x), grid_to_pixels(y))
            grounds.append(sprite)

    for pos in [(3,6),(7,2),(2,10),(3,8)]:
        sprite = arcade.Sprite(TEXTURE_BUSH, scale=SCALE)
        sprite.position = (grid_to_pixels(pos[0]), grid_to_pixels(pos[1]))
        walls.append(sprite)

    crystals = arcade.SpriteList(use_spatial_hash=True)
    for pos in [(5,2),(6,5),(3,5)]: #[(5,2),(9,5),(3,8)]:
        crystal = arcade.TextureAnimationSprite(animation=ANIMATION_CRYSTAL, scale=SCALE)
        crystal.position = (grid_to_pixels(pos[0]), grid_to_pixels(pos[1]))
        crystals.append(crystal)

    player = Entity("Player", [
        PositionComponent(grid_to_pixels(2), grid_to_pixels(2)),
        AnimatedSpriteComponent(ANIMATION_PLAYER_IDLE_DOWN, scale=SCALE),
        MovementComponent(), # the one that connects the position component and the keyboard through gameview
    ])

    entities = [
        Entity("Ground", [SpriteListComponent(grounds)]),
        Entity("Walls", [SpriteListComponent(walls)]),
        Entity("Crystals", [SpriteListComponent(crystals)]),
        player,
    ]
    return entities, player, crystals


def main() -> None:
    # Create the (unique) Window, setup our GameView, and launch
    window = arcade.Window(MAX_WINDOW_WIDTH, MAX_WINDOW_HEIGHT, WINDOW_TITLE)
    entities, player, crystals = create_default_world()
    game_view = GameView(entities, player, crystals)
    window.show_view(game_view)

    arcade.run()

if __name__ == "__main__":
    main()

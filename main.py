import arcade

from src.ECS.component import *
from src.ECS.entity import Entity
from src.entities.player import MovementComponent
from src.graphics.textures import *
from src.include.constants import *
from src.window.gameview import GameView, grid_to_pixels

def main() -> None:
    # Create the (unique) Window, setup our GameView, and launch
    window = arcade.Window(MAX_WINDOW_WIDTH, MAX_WINDOW_HEIGHT, WINDOW_TITLE)
    grounds = arcade.SpriteList()
    walls = arcade.SpriteList()
    player = Entity("Player",[
        PositionComponent(grid_to_pixels(2), grid_to_pixels(2)),
        SpriteComponent(
            arcade.Sprite(TEXTURE_PLAYER_IDLE_DOWN, scale=SCALE)
        ),
        MovementComponent(),
    ])
    for x in range(40):
        for y in range(20):
            sprite = arcade.Sprite(TEXTURE_GRASS, scale=SCALE)
            sprite.position = (grid_to_pixels(x), grid_to_pixels(y))
            grounds.append(sprite)
    for pos in [(3,6),(7,2),(2,10),(3,8)]:
        sprite = arcade.Sprite(TEXTURE_BUSH, scale=SCALE)
        sprite.position = (grid_to_pixels(pos[0]), grid_to_pixels(pos[1]))
        walls.append(sprite)
    game_view = GameView([
        Entity("Ground",[
            SpriteListComponent(grounds)
        ]),
        Entity("Walls",[
            SpriteListComponent(walls)
        ]),
        player,
    ])
    window.show_view(game_view)




    arcade.run()

if __name__ == "__main__":
    main()

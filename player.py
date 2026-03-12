from typing import Final
import arcade
from utils import *

from constants import *
from direction import Direction
from map import Map
from textures import *

class Player(arcade.TextureAnimationSprite):
    sprite: Final[arcade.TextureAnimationSprite]
    sprite_list: Final[arcade.SpriteList[arcade.TextureAnimationSprite]]
    pressed_directions: set[Direction]

    @property
    def pos(self) -> tuple[float, float]:
        return (self.sprite.center_x, self.sprite.center_y)

    def __init__(self, map: Map) -> None:
        super().__init__()
        # Player
        self.sprite = arcade.TextureAnimationSprite(
            animation=ANIMATION_PLAYER_IDLE_DOWN,
            scale=SCALE,
            center_x=grid_to_pixels(map.player_start_x),
            center_y=grid_to_pixels(map.player_start_y),
        )
        self.sprite_list = arcade.SpriteList()
        self.sprite_list.append(self.sprite)
        self.pressed_directions = set()

    def on_update(self, delta_time: float) -> None:
        self.sprite.update_animation()

    def on_direction_press(self, direction: Direction) -> None:
        self.pressed_directions.add(direction)
        self.sprite.change_x = direction.dx * PLAYER_MOVEMENT_SPEED or self.sprite.change_x
        self.sprite.change_y = direction.dy * PLAYER_MOVEMENT_SPEED or self.sprite.change_y

    def on_direction_release(self, direction: Direction) -> None:
        self.pressed_directions.discard(direction)
        self._update_movement()

    def _update_movement(self) -> None:
        # Horizontal: last-pressed wins when both are held
        if Direction.EST in self.pressed_directions and Direction.OUEST in self.pressed_directions:
            pass  # velocity was already set by on_direction_press
        elif Direction.EST in self.pressed_directions:
            self.sprite.change_x = Direction.EST.dx * PLAYER_MOVEMENT_SPEED
        elif Direction.OUEST in self.pressed_directions:
            self.sprite.change_x = Direction.OUEST.dx * PLAYER_MOVEMENT_SPEED
        else:
            self.sprite.change_x = 0

        # Vertical
        if Direction.NORD in self.pressed_directions and Direction.SUD in self.pressed_directions:
            pass
        elif Direction.NORD in self.pressed_directions:
            self.sprite.change_y = Direction.NORD.dy * PLAYER_MOVEMENT_SPEED
        elif Direction.SUD in self.pressed_directions:
            self.sprite.change_y = Direction.SUD.dy * PLAYER_MOVEMENT_SPEED
        else:
            self.sprite.change_y = 0

    @property
    def change_x(self) -> float:
        return self.sprite.change_x
    @property
    def change_y(self) -> float:
        return self.sprite.change_y
    @change_x.setter
    def change_x(self, value: float) -> None:
        self.sprite.change_x = value
    @change_y.setter
    def change_y(self, value: float) -> None:
        self.sprite.change_y = value

    def draw(self) -> None:
        self.sprite_list.draw()
import random
from math import hypot
from typing import Final

import arcade

from boundary import Boundary, RectangularBoundary
from constants import SLIME_BOUNDARY_SIZE, SLIME_SPEED
from enemy import Enemy
from player import Player
from textures import ANIMATION_SLIME
from utils import grid_to_pixels


class Slime(Enemy):
    """A slime, will pathfind to the player. Will move"""

    position: tuple[int, int]
    destination: tuple[int, int]
    boundary: Final[Boundary]
    _rng: random.Random

    def __init__(
        self,
        x: int,
        y: int,
        scale: float,
        player: Player,
        walls: arcade.SpriteList[arcade.Sprite],
        rng: random.Random | None = None,
    ) -> None:
        super().__init__(animation=ANIMATION_SLIME, scale=scale)
        px = grid_to_pixels(x)
        py = grid_to_pixels(y)
        self.position = (px, py)
        self.player = player
        self.walls = walls

        half_size = SLIME_BOUNDARY_SIZE / 2
        self.boundary = RectangularBoundary(
            left=px - half_size,
            right=px + half_size,
            bottom=py - half_size,
            top=py + half_size,
        )
        self._rng = rng if rng is not None else random.Random()
        self.destination = self.__choose_new_destination()

    def __choose_new_destination(self) -> tuple[int, int]:
        while True:
            x, y = (
                self._rng.randint(-10, 10) + self.center_x,
                self._rng.randint(-10, 10) + self.center_y,
            )
            x, y = self.boundary.clamp(x, y)

            if x != self.center_x or y != self.center_y:
                return x, y

    def on_update(self, delta_time: float) -> None:
        self.update_animation(delta_time)

        remaining_x = self.destination[0] - self.center_x
        remaining_y = self.destination[1] - self.center_y
        distance = hypot(remaining_x, remaining_y)  # euclidean distance

        if distance <= SLIME_SPEED:
            self.center_x = self.destination[0]
            self.center_y = self.destination[1]
        else:
            scale = SLIME_SPEED / distance
            self.center_x += remaining_x * scale
            self.center_y += remaining_y * scale

        if (  # it reached its destination
            self.center_x == self.destination[0]
            and self.center_y == self.destination[1]
        ):
            self.destination = self.__choose_new_destination()
        if (  # sees the player
            arcade.has_line_of_sight(self.position, self.player.pos, self.walls)
        ):
            self.destination = self.player.pos

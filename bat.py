from __future__ import annotations

import random
from collections.abc import Callable
from typing import Final

import arcade
import math

from boundary import Boundary, CircleBoundary
from constants import BAT_BOUNDARY_RADIUS, BAT_SPEED, BAT_CHANGE_DIRECTION_PROBABILITY
from direction import AngledDirection
from enemy import Enemy
from map import Map
from player import Player
from textures import ANIMATION_BAT
from utils import grid_to_pixels


class Bat(Enemy):
    """A bat. Irregular movement, uses random."""

    position: tuple[int, int]
    boundary: Final[Boundary]
    direction: AngledDirection
    _rng: random.Random
    center_x: float
    center_y: float

    @staticmethod
    def _compute_boundary(x: int, y: int) -> CircleBoundary:
        px = grid_to_pixels(x)
        py = grid_to_pixels(y)
        return CircleBoundary(px, py, BAT_BOUNDARY_RADIUS)

    def __init__(
        self, x: int, y: int, scale: float, rng: random.Random | None = None
    ) -> None:
        super().__init__(animation=ANIMATION_BAT, scale=scale)
        self.position = (grid_to_pixels(x), grid_to_pixels(y))
        self.boundary = Bat._compute_boundary(x, y)
        self.direction = AngledDirection(0.0)
        self._rng = rng if rng is not None else random.Random()

    def on_map_swap(
        self,
        game_map: Map,
        player: Player,
        obstacles: Callable[[], arcade.SpriteList],
    ) -> None:
        self.boundary.recenter(self.center_x, self.center_y)

    def on_update(self, delta_time: float) -> None:
        self.update_animation(delta_time)
        self._update_hitbox()

        adjusted_speed = BAT_SPEED * self.speed_multiplier
        next_x = float(self.center_x) + self.direction.dx * adjusted_speed
        next_y = float(self.center_y) + self.direction.dy * adjusted_speed

        if not self.boundary.contains(next_x, next_y):
            self.direction = self.direction.opposite
            next_x = float(self.center_x) + self.direction.dx * adjusted_speed
            next_y = float(self.center_y) + self.direction.dy * adjusted_speed

        if self._rng.random() < BAT_CHANGE_DIRECTION_PROBABILITY:
            self.direction += self._rng.gauss(mu=0.0, sigma=math.pi / 12.0)

        self.center_x = next_x
        self.center_y = next_y

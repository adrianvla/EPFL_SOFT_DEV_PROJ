from __future__ import annotations

import random
from typing import Final

import math

import constants as game_constants
from boundary import Boundary, CircleBoundary
from constants import BAT_BOUNDARY_RADIUS, BAT_SPEED, BAT_CHANGE_DIRECTION_PROBABILITY
from direction import AngledDirection
from enemy import Enemy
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

    def _calculate_next(self, delta_time: float) -> tuple[float, float]:
        move_dt = delta_time if game_constants.FPS_SENSITIVE_MODE else 1.0 / 60.0
        adjusted_speed = BAT_SPEED * self.speed_multiplier * move_dt
        return float(self.center_x) + self.direction.dx * adjusted_speed, float(self.center_y) + self.direction.dy * adjusted_speed

    def _do_update(self, delta_time: float) -> None:
        next_x, next_y = self._calculate_next(delta_time)

        if not self.boundary.contains(next_x, next_y):
            self.direction = self.direction.opposite
            next_x, next_y = self._calculate_next(delta_time)

        if self._rng.random() < BAT_CHANGE_DIRECTION_PROBABILITY:
            self.direction += self._rng.gauss(mu=0.0, sigma=math.pi / 12.0)

        self.center_x = next_x
        self.center_y = next_y

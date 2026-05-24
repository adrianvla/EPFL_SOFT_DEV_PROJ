from __future__ import annotations

from collections.abc import Callable

import arcade

from boundary import Boundary, RectangularBoundary
from constants import SPINNER_SPEED, TILE_SIZE
from enemy import Enemy
from map import Map
from player import Player
from textures import ANIMATION_SPINNER
from utils import grid_to_pixels
from cell_types import GridCell


class Spinner(Enemy):
    """An enemy that bounces back and forth along one axis."""

    boundary: Boundary
    _horizontal: bool
    center_x: float
    center_y: float
    change_x: float
    change_y: float
    _base_speed: float

    @staticmethod
    def _compute_boundary(game_map: Map, x: int, y: int, horizontal: bool) -> RectangularBoundary:
        if horizontal:
            start, fixed = x, y
            end = game_map.width
        else:
            start, fixed = y, x
            end = game_map.height

        lo = start
        for c in range(start - 1, -1, -1):
            check_x = c if horizontal else fixed
            check_y = fixed if horizontal else c
            try:
                if game_map.get(check_x, check_y) == GridCell.BUSH: # forgot about the spec, the spec says that it must be a bush so we can't use game_map.can_go_here
                    break
            except IndexError:
                break
            lo = c

        hi = start
        for c in range(start + 1, end):
            check_x = c if horizontal else fixed
            check_y = fixed if horizontal else c
            try:
                if game_map.get(check_x, check_y) == GridCell.BUSH:
                    break
            except IndexError:
                break
            hi = c

        if horizontal:
            return RectangularBoundary(
                left=float(grid_to_pixels(lo)),
                right=float(grid_to_pixels(hi)),
                bottom=float("-inf"),
                top=float("inf"),
            )
        return RectangularBoundary(
            left=float("-inf"),
            right=float("inf"),
            bottom=float(grid_to_pixels(lo)),
            top=float(grid_to_pixels(hi)),
        )

    def __init__(
        self, x: int, y: int, horizontal: bool, game_map: Map, scale: float
    ) -> None:
        super().__init__(animation=ANIMATION_SPINNER, scale=scale)
        self.position = (grid_to_pixels(x), grid_to_pixels(y))
        self._horizontal = horizontal
        self._base_speed = SPINNER_SPEED
        if horizontal:
            self.change_x = +SPINNER_SPEED
            self.change_y = 0
        else:
            self.change_x = 0
            self.change_y = +SPINNER_SPEED
        self.boundary = Spinner._compute_boundary(game_map, x, y, horizontal)

    def update_map(self, game_map: Map) -> None:
        gx = round((self.center_x - TILE_SIZE // 2) / TILE_SIZE)
        gy = round((self.center_y - TILE_SIZE // 2) / TILE_SIZE)
        self.boundary = Spinner._compute_boundary(game_map, gx, gy, self._horizontal)

    def on_map_swap(
        self,
        game_map: Map,
        player: Player,
        obstacles: Callable[[], arcade.SpriteList],
    ) -> None:
        self.update_map(game_map)

    def on_update(self, delta_time: float) -> None:
        self.update_animation(delta_time)
        self._update_hitbox()

        adjusted_change_x = self.change_x * self.speed_multiplier
        adjusted_change_y = self.change_y * self.speed_multiplier

        next_x = float(self.center_x) + adjusted_change_x
        next_y = float(self.center_y) + adjusted_change_y

        if not self.boundary.contains(next_x, next_y):
            next_x, next_y = self.boundary.clamp(
                next_x, next_y
            )  # since our detection algorithm is when the spinner goes out of bounds, this re-puts it in bounds
            self.change_x = -self.change_x
            self.change_y = -self.change_y

        self.center_x = next_x
        self.center_y = next_y

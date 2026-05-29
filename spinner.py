from __future__ import annotations

import arcade

import constants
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
    _spawn_x: int
    _spawn_y: int

    @staticmethod
    def _compute_boundary(game_map: Map, x: int, y: int, horizontal: bool) -> RectangularBoundary:
        if horizontal:
            start, fixed = x, y
            left_limit = game_map.min_x - 1 if game_map.is_infinite else 0
            right_limit = game_map.max_x + 2 if game_map.is_infinite else game_map.width
        else:
            start, fixed = y, x
            left_limit = game_map.min_y - 1 if game_map.is_infinite else 0
            right_limit = game_map.max_y + 2 if game_map.is_infinite else game_map.height

        lo = start
        hit_edge_lo = False
        for c in range(start - 1, left_limit - 1, -1):
            check_x = c if horizontal else fixed
            check_y = fixed if horizontal else c
            try:
                if game_map.get(check_x, check_y) == GridCell.BUSH: # forgot about the spec, the spec says that it must be a bush so we can't use game_map.can_go_here
                    break
            except IndexError:
                if game_map.is_infinite:
                    hit_edge_lo = True
                break
            lo = c

        hi = start
        hit_edge_hi = False
        for c in range(start + 1, right_limit):
            check_x = c if horizontal else fixed
            check_y = fixed if horizontal else c
            try:
                if game_map.get(check_x, check_y) == GridCell.BUSH:
                    break
            except IndexError:
                if game_map.is_infinite:
                    hit_edge_hi = True
                break
            hi = c

        if horizontal:
            return RectangularBoundary(
                left=float("-inf") if hit_edge_lo else float(grid_to_pixels(lo)),
                right=float("inf") if hit_edge_hi else float(grid_to_pixels(hi)),
                bottom=float("-inf"),
                top=float("inf"),
            )
        return RectangularBoundary(
            left=float("-inf"),
            right=float("inf"),
            bottom=float("-inf") if hit_edge_lo else float(grid_to_pixels(lo)),
            top=float("inf") if hit_edge_hi else float(grid_to_pixels(hi)),
        )

    def __init__(
        self, x: int, y: int, horizontal: bool, game_map: Map, scale: float
    ) -> None:
        super().__init__(animation=ANIMATION_SPINNER, scale=scale)
        self.position = (grid_to_pixels(x), grid_to_pixels(y))
        self._horizontal = horizontal
        self._base_speed = SPINNER_SPEED
        self._spawn_x = x
        self._spawn_y = y
        if horizontal:
            self.change_x = +SPINNER_SPEED
            self.change_y = 0
        else:
            self.change_x = 0
            self.change_y = +SPINNER_SPEED
        self.boundary = Spinner._compute_boundary(game_map, x, y, horizontal)

    def update_map(self, game_map: Map) -> None:
        self.boundary = Spinner._compute_boundary(
            game_map, self._spawn_x, self._spawn_y, self._horizontal
        )

    def on_map_update(
        self,
        game_map: Map,
        player: Player,
        obstacles: arcade.SpriteList,
    ) -> None:
        self.update_map(game_map)

    def _do_update(self, delta_time: float) -> None:
        move_dt = delta_time if constants.FPS_SENSITIVE_MODE else 1.0 / 60.0
        adjusted_change_x = self.change_x * self.speed_multiplier * move_dt
        adjusted_change_y = self.change_y * self.speed_multiplier * move_dt

        next_x = float(self.center_x) + adjusted_change_x
        next_y = float(self.center_y) + adjusted_change_y

        boundary = self.boundary
        assert isinstance(boundary, RectangularBoundary)

        if not boundary.contains(next_x, next_y):
            if self._horizontal:
                if (
                    self.change_x > 0
                    and self.center_x <= boundary.right
                    and next_x > boundary.right
                ):
                    next_x, next_y = boundary.clamp(next_x, next_y)
                    self.change_x = -self.change_x
                elif (
                    self.change_x < 0
                    and self.center_x >= boundary.left
                    and next_x < boundary.left
                ):
                    next_x, next_y = boundary.clamp(next_x, next_y)
                    self.change_x = -self.change_x
            else:
                if (
                    self.change_y > 0
                    and self.center_y <= boundary.top
                    and next_y > boundary.top
                ):
                    next_x, next_y = boundary.clamp(next_x, next_y)
                    self.change_y = -self.change_y
                elif (
                    self.change_y < 0
                    and self.center_y >= boundary.bottom
                    and next_y < boundary.bottom
                ):
                    next_x, next_y = boundary.clamp(next_x, next_y)
                    self.change_y = -self.change_y

        self.center_x = next_x
        self.center_y = next_y

from __future__ import annotations

from collections import deque
from typing import TYPE_CHECKING

import arcade

from constants import HOLE_FALL_DISTANCE
from textures import TEXTURE_HOLE
from utils import grid_to_pixels
from vector import Vec2i

if TYPE_CHECKING:
    from gameview import GameView


class Hole(arcade.Sprite):
    """A hole in the ground -- the player falls if they get too close."""

    def __init__(self, x: int, y: int, scale: float) -> None:
        super().__init__(TEXTURE_HOLE, scale=scale)
        self.position = (grid_to_pixels(x), grid_to_pixels(y))
        self._draw_list: arcade.SpriteList = arcade.SpriteList()
        self._draw_list.append(self)

    def cleanup(self, game_view: "GameView") -> None:
        if self in game_view.holes:
            game_view.holes.remove(self)

    def draw(self) -> None:
        self._draw_list.draw()


def compute_hole_danger_zone(holes: list[Hole]) -> set[Vec2i]:
    """Precompute the set of integer pixel coordinates within fall distance of any hole.

    Uses BFS flood-fill at pixel granularity so that runtime collision checks
    are O(1) set lookups. See DESIGN.md for details.
    """
    danger: set[Vec2i] = set()
    r_sq = HOLE_FALL_DISTANCE * HOLE_FALL_DISTANCE

    for hole in holes:
        cx, cy = int(hole.center_x), int(hole.center_y)
        visited: set[Vec2i] = set()
        queue: deque[Vec2i] = deque()
        start = Vec2i(cx, cy)
        queue.append(start)
        visited.add(start)

        while queue:
            pos = queue.popleft()
            dx, dy = pos.x - cx, pos.y - cy
            if dx * dx + dy * dy > r_sq:
                continue
            danger.add(pos)
            for nx, ny in ((pos.x + 1, pos.y), (pos.x - 1, pos.y), (pos.x, pos.y + 1), (pos.x, pos.y - 1)):
                neighbor = Vec2i(nx, ny)
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)

    return danger

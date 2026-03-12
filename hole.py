import math
from collections import deque

import arcade

from constants import HOLE_FALL_DISTANCE
from textures import TEXTURE_HOLE
from utils import grid_to_pixels


class Hole(arcade.Sprite):
    """A hole in the ground. The player falls if they get too close."""

    def __init__(self, x: int, y: int, scale: float) -> None:
        super().__init__(TEXTURE_HOLE, scale=scale)
        self.position = (grid_to_pixels(x), grid_to_pixels(y))
        self._draw_list: arcade.SpriteList = arcade.SpriteList()
        self._draw_list.append(self)

    def is_player_falling(self, px: float, py: float) -> bool:
        dx = px - self.center_x
        dy = py - self.center_y
        return math.sqrt(dx * dx + dy * dy) <= HOLE_FALL_DISTANCE

    def draw(self) -> None:
        self._draw_list.draw()


def compute_hole_danger_zone(holes: list[Hole]) -> set[tuple[int, int]]: #voir DESIGN.md
    danger: set[tuple[int, int]] = set()
    r_sq = HOLE_FALL_DISTANCE * HOLE_FALL_DISTANCE

    for hole in holes:
        cx, cy = int(hole.center_x), int(hole.center_y)
        visited: set[tuple[int, int]] = set()
        queue: deque[tuple[int, int]] = deque()
        queue.append((cx, cy)) # this is a normal non-recursive bfs algorithm, if you don't get it look it up
        visited.add((cx, cy)) # to not loop

        while queue:
            x, y = queue.popleft()
            dx, dy = x - cx, y - cy
            if dx * dx + dy * dy > r_sq:
                continue
            danger.add((x, y))
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if (nx, ny) not in visited:
                    visited.add((nx, ny))
                    queue.append((nx, ny))

    return danger

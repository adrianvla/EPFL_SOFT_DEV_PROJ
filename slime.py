import math
import random
from typing import Final

import arcade
import networkx as nx

import constants as game_constants
from boundary import Boundary, RectangularBoundary
from constants import (
    NAVMESH_NODES_PER_CELL,
    SLIME_BOUNDARY_SIZE,
    SLIME_SPEED,
    TILE_SIZE,
)
from enemy import Enemy
from graph_utils import nearest_navmesh_coordinate
from map import Map
from player import Player
from textures import ANIMATION_SLIME
from utils import grid_to_pixels
from vector import Vec2i


class Slime(Enemy):
    """A slime, will pathfind to the player. Will move"""

    destination: tuple[float, float]
    boundary: Final[Boundary]
    _rng: random.Random
    _map: Map
    _path: list[tuple[float, float]]
    _goal: tuple[float, float] | None
    _last_player_cell: Vec2i | None

    @staticmethod
    def _compute_boundary(x: int, y: int) -> RectangularBoundary:
        px = grid_to_pixels(x)
        py = grid_to_pixels(y)
        half_size = SLIME_BOUNDARY_SIZE / 2
        return RectangularBoundary(
            left=px - half_size,
            right=px + half_size,
            bottom=py - half_size,
            top=py + half_size,
        )

    def __init__(
        self,
        x: int,
        y: int,
        scale: float,
        game_map: Map,
        player: Player,
        walls: arcade.SpriteList[arcade.Sprite],
        rng: random.Random | None = None,
    ) -> None:
        super().__init__(animation=ANIMATION_SLIME, scale=scale)
        self.position = (grid_to_pixels(x), grid_to_pixels(y))
        self._map = game_map
        self.player = player
        self._walls = walls
        self.boundary = Slime._compute_boundary(x, y)
        self._rng = rng if rng is not None else random.Random()
        self._path = []
        self._goal = None
        self._last_player_cell = None
        self.destination = (float(grid_to_pixels(x)), float(grid_to_pixels(y)))
        self.__pick_random_path()

    @property
    def path(self) -> list[tuple[float, float]]:
        return self._path

    def __nearest_node(self, x: float, y: float) -> tuple[float, float]:
        node_x = nearest_navmesh_coordinate(x, NAVMESH_NODES_PER_CELL)
        node_y = nearest_navmesh_coordinate(y, NAVMESH_NODES_PER_CELL)
        node = (node_x, node_y)
        if node in self._map.graph:
            return node

        return min(
            self._map.graph.nodes,
            key=lambda candidate: math.hypot(candidate[0] - x, candidate[1] - y),
        )

    def __path_anchor(
        self,
    ) -> tuple[
        tuple[float, float], list[tuple[float, float]]
    ]:
        if self._path and (self.center_x, self.center_y) != self.destination:
            return self._path[0], [self._path[0]]

        start = self.__nearest_node(self.center_x, self.center_y)
        if (self.center_x, self.center_y) != start:
            return start, [start]

        return start, []

    def __set_path_to(self, destination: tuple[float, float]) -> None:
        start, prefix = ( #prefix is a small piece of path to preserve smooth movement.
            self.__path_anchor()
        )  # when the player decides to move, the path may be recalculated and the slime may return to it's original path position. Because of this, we must make logic like this to remove the first position in the path
        goal = self.__nearest_node(*destination)
        if goal == self._goal and self._path:
            return

        try:
            path = nx.astar_path(
                self._map.graph,
                start,
                goal,
                heuristic=lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1]),
                weight="weight",
            )
        except (
            nx.NetworkXNoPath,
            nx.NodeNotFound,
        ):
            self._path = []
            self._goal = None
            self.destination = (self.center_x, self.center_y)
            return

        self._goal = goal
        self._path = (
            prefix + path[1:]
        )  # we remove the first position of the path and replace it with the second one, to not make the slime go backwards

        if (
            self._path
        ):  # if we have a path, we set the destination to the first node of the path
            next_node = self._path[0]
            self.destination = (float(next_node[0]), float(next_node[1]))
        else:  # else we don't go anywhere
            self.destination = (self.center_x, self.center_y)

    def __pick_random_path(self) -> None:
        current_node = self.__nearest_node(self.center_x, self.center_y)
        candidates = [  # list of nodes that are in the boundary and not the current node
            node
            for node in self._map.graph.nodes
            if node != current_node and self.boundary.contains(node[0], node[1])
        ]

        if not candidates:
            self._path = []
            self._goal = None
            self.destination = (self.center_x, self.center_y)
            return

        node = self._rng.choice(candidates)
        self.__set_path_to((float(node[0]), float(node[1])))

    def __advance_path(self) -> None:
        if not self._path:
            self.destination = (self.center_x, self.center_y)
            return

        if (self.center_x, self.center_y) == self.destination:
            self._path.pop(0)
            if self._path:
                next_node = self._path[0]
                self.destination = (float(next_node[0]), float(next_node[1]))
            else:
                self._goal = None
                self.destination = (self.center_x, self.center_y)

    def update_map(
        self,
        game_map: Map,
        player: Player,
        walls: arcade.SpriteList[arcade.Sprite],
    ) -> None:
        self._map = game_map
        self.player = player
        self._walls = walls
        self._path = []
        self._goal = None
        self._last_player_cell = None

    def on_map_update(
        self,
        game_map: Map,
        player: Player,
        obstacles: arcade.SpriteList[arcade.Sprite],
    ) -> None:
        self.update_map(game_map, player, obstacles)
        super().on_map_update(game_map, player, obstacles)

    def _do_update(self, delta_time: float) -> None:
        if arcade.has_line_of_sight(  # if we can see the player, we set the path to the player
            (self.center_x, self.center_y), self.player.pos, self._walls
        ):
            px, py = self.player.pos
            player_cell = Vec2i(int(px // TILE_SIZE), int(py // TILE_SIZE))
            if player_cell != self._last_player_cell or not self._path:
                self._last_player_cell = player_cell
                self.__set_path_to(self.player.pos)
        elif not self._path:  # else we pick a random path
            self.__pick_random_path()

        remaining_x = self.destination[0] - self.center_x
        remaining_y = self.destination[1] - self.center_y
        distance = math.hypot(remaining_x, remaining_y)

        move_dt = delta_time if game_constants.FPS_SENSITIVE_MODE else 1.0 / 60.0
        adjusted_speed = SLIME_SPEED * self.speed_multiplier * move_dt

        if distance <= adjusted_speed:
            self.center_x = self.destination[0]
            self.center_y = self.destination[1]
        else:
            scale = adjusted_speed / distance
            self.center_x += remaining_x * scale
            self.center_y += remaining_y * scale

        self.__advance_path()
        if (
            not self._path and (self.center_x, self.center_y) == self.destination
        ):  # if we are at the destination and there is no path, we pick a new path
            self.__pick_random_path()

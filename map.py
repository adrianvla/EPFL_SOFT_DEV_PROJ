from enum import Enum
from itertools import product
from typing import Final, Any

import networkx as nx
from math import hypot

from constants import NAVMESH_NODES_PER_CELL, MAP_GRAPH_BAD_BUSH_RADIUS
from graph_utils import TypeNode, navmesh_positions_in_cell
from switch_gate_system import SwitchGateSystem, Switch, Gate
from utils import grid_to_pixels
import yaml


class GridCell(Enum):
    GRASS = "grass"
    BUSH = "bush"
    CRYSTAL = "crystal"
    SPINNER_H = "spinner_h"
    SPINNER_V = "spinner_v"
    HOLE = "hole"
    BAT = "bat"
    SLIME = "slime"
    SWITCH = "switch"
    GATE = "gate"


class InvalidMapFileException(Exception):
    pass


class Map:
    """Immutable representation of a parsed game map."""

    _width: Final[int]
    _height: Final[int]
    _player_start_x: Final[int]
    _player_start_y: Final[int]
    _grid: Final[list[list[GridCell]]]
    _graph: nx.Graph[TypeNode]

    def __init__(  
        self,
        width: int,
        height: int,
        player_start_x: int,
        player_start_y: int,
        grid: list[list[GridCell]],
    ) -> None:
        self._width = width
        self._height = height
        self._player_start_x = player_start_x
        self._player_start_y = player_start_y
        self._grid = [row[:] for row in grid]
        self._graph = self.__build_graph()

    @property
    def width(self) -> int:
        return self._width

    @property
    def height(self) -> int:
        return self._height

    @property
    def player_start_x(self) -> int:
        return self._player_start_x

    @property
    def player_start_y(self) -> int:
        return self._player_start_y

    @property
    def graph(self) -> nx.Graph[TypeNode]:
        return self._graph

    def get(self, x: int, y: int) -> GridCell:
        if x < 0 or x >= self._width or y < 0 or y >= self._height:
            raise IndexError(
                f"Grid coordinates ({x}, {y}) out of bounds for {self._width}x{self._height} map"
            )
        return self._grid[y][x]

    def __can_go_here(self, x: int, y: int) -> bool:
        cell = self.get(x, y)
        return cell not in (GridCell.HOLE, GridCell.BUSH, GridCell.GATE)

    def __cell_navmesh_positions(self, grid_coordinate: int) -> list[float]:
        return navmesh_positions_in_cell(grid_coordinate, NAVMESH_NODES_PER_CELL)

    def __build_graph(self) -> nx.Graph[TypeNode]:
        graph: nx.Graph[TypeNode] = nx.Graph() # A NetworkX graph that will hold all walkable positions and their connections.
        nodes_by_index: dict[tuple[int, int], TypeNode] = {} # A dictionary to map grid cell + local navmesh indices to the actual node in pixel coordinates.

        for y in range(self.height):
            for x in range(self.width):
                if not self.__can_go_here(x, y):
                    continue

                x_positions = self.__cell_navmesh_positions(x)
                y_positions = self.__cell_navmesh_positions(y)

                nearby_bushes = []
                for dy in (-1, 0, 1):
                    for dx in (
                        -1,
                        0,
                        1,
                    ):  # test only the 3x3 square around the current node
                        bx, by = x + dx, y + dy
                        if 0 <= bx < self.width and 0 <= by < self.height:
                            if self.get(bx, by) == GridCell.BUSH:
                                nearby_bushes.append(
                                    (grid_to_pixels(bx), grid_to_pixels(by))
                                )

                for local_x, node_x in enumerate(x_positions):
                    for local_y, node_y in enumerate(y_positions):
                        if any(  # skip nodes that are too close to bush
                            hypot(node_x - bush_x, node_y - bush_y)
                            < MAP_GRAPH_BAD_BUSH_RADIUS
                            for bush_x, bush_y in nearby_bushes
                        ):
                            continue

                        node = (node_x, node_y)
                        graph.add_node(node)
                        nodes_by_index[
                            (
                                x * NAVMESH_NODES_PER_CELL + local_x,
                                y * NAVMESH_NODES_PER_CELL + local_y,
                            )
                        ] = node

        for index_x, index_y in nodes_by_index:
            node_x, node_y = nodes_by_index[(index_x, index_y)]
            for dx, dy in product((-1, 0, 1), repeat=2):
                if dx == 0 and dy == 0:
                    continue

                neighbor_index = (index_x + dx, index_y + dy)
                neighbor = nodes_by_index.get(neighbor_index)
                if neighbor is None:
                    continue
                if neighbor_index < (index_x, index_y):
                    continue

                graph.add_edge(
                    (node_x, node_y),
                    neighbor,
                    weight=hypot(neighbor[0] - node_x, neighbor[1] - node_y),
                )

        return graph


_CHAR_TO_CELL: dict[str, GridCell] = {
    " ": GridCell.GRASS,
    "x": GridCell.BUSH,
    "*": GridCell.CRYSTAL,
    "s": GridCell.SPINNER_H,
    "S": GridCell.SPINNER_V,
    "O": GridCell.HOLE,
    "v": GridCell.BAT,
    "P": GridCell.GRASS,  # player start is grass underneath
    "b": GridCell.SLIME,
    "^": GridCell.SWITCH,
    "|": GridCell.GATE,
}


def load_map_from_string(text: str) -> tuple[Map, SwitchGateSystem]:
    """Parse a map from YAML, then an ASCII string."""
    lines = text.split("\n")
    idx = 0

    found_separator = False
    while idx < len(lines):
        line = lines[idx]
        idx += 1
        if line == "---":
            found_separator = True
            break

    if not found_separator:
        raise InvalidMapFileException("Missing '---' separator after configuration")

    if idx == 0:
        raise InvalidMapFileException("Empty map")

    yaml_string: str = "\n".join(lines[: idx - 1])
    config: dict[str, Any] = yaml.safe_load(yaml_string)
    switches: list[Any] = config.get("switches", [])
    gates: list[Any] = config.get("gates", [])
    if not isinstance(switches, list) or not all(isinstance(s, dict) for s in switches):
        raise InvalidMapFileException("switches must be a list of objects")
    if not isinstance(gates, list) or not all(isinstance(g, dict) for g in gates):
        raise InvalidMapFileException("gates must be a list of objects")

    if "width" not in config:
        raise InvalidMapFileException("Missing 'width' in configuration")
    if "height" not in config:
        raise InvalidMapFileException("Missing 'height' in configuration")

    try:
        w = int(config["width"])
    except ValueError as e:
        raise InvalidMapFileException(f"Invalid width: '{config['width']}'") from e
    try:
        h = int(config["height"])
    except ValueError as e:
        raise InvalidMapFileException(f"Invalid height: '{config['height']}'") from e

    if w <= 0:
        raise InvalidMapFileException(f"Width must be strictly positive, got {w}")
    if h <= 0:
        raise InvalidMapFileException(f"Height must be strictly positive, got {h}")

    # ── Parse grid section ──────────────────────────────────────
    raw_rows: list[str] = []
    found_end = False
    while idx < len(lines):
        line = lines[idx]
        idx += 1
        if line == "---":
            found_end = True
            break
        raw_rows.append(line)

    if not found_end:
        raise InvalidMapFileException("Missing '---' terminator after map grid")

    if len(raw_rows) != h:
        raise InvalidMapFileException(f"Expected {h} grid rows, got {len(raw_rows)}")

    player_x: int | None = None
    player_y: int | None = None
    grid: list[list[GridCell]] = []

    # First raw row = top of the map = y index h-1
    for row_idx, raw_line in enumerate(raw_rows):
        y = h - 1 - row_idx

        if len(raw_line) > w:
            raise InvalidMapFileException(
                f"Row {row_idx} has {len(raw_line)} characters, but width is {w}"
            )

        # Pad to width with spaces
        padded = raw_line.ljust(w)

        row: list[GridCell] = []
        for x, ch in enumerate(padded):
            if ch not in _CHAR_TO_CELL:
                raise InvalidMapFileException(f"Unknown character '{ch}' at ({x}, {y})")
            if ch == "P":
                if player_x is not None:
                    raise InvalidMapFileException(
                        "Multiple player start positions found"
                    )
                player_x = x
                player_y = y
            row.append(_CHAR_TO_CELL[ch])
        grid.append(row)

    if player_x is None or player_y is None:
        raise InvalidMapFileException("No player start position ('P') found")

    # raw_rows were top-to-bottom, so grid[0] = y=h-1, grid[h-1] = y=0
    # We need grid indexed by y, so reverse
    grid.reverse()

    return Map(w, h, player_x, player_y, grid), SwitchGateSystem(switches, gates)


def load_map_from_file(path: str) -> tuple[Map, SwitchGateSystem]:
    with open(path, "r") as f:
        return load_map_from_string(f.read())


def compute_spinner_limits(
    game_map: Map, x: int, y: int, horizontal: bool
) -> tuple[int, int]:
    """Scan outward from (x, y) to find the nearest bush or map edge in each direction.

    Returns (lo, hi) grid coordinates for the spinner's movement range.
    """
    if horizontal:
        left = x
        for lx in range(x - 1, -1, -1):
            if game_map.get(lx, y) == GridCell.BUSH:
                break
            left = lx

        right = x
        for rx in range(x + 1, game_map.width):
            if game_map.get(rx, y) == GridCell.BUSH:
                break
            right = rx

        return (left, right)
    else:
        bottom = y
        for by in range(y - 1, -1, -1):
            if game_map.get(x, by) == GridCell.BUSH:
                break
            bottom = by

        top = y
        for ty in range(y + 1, game_map.height):
            if game_map.get(x, ty) == GridCell.BUSH:
                break
            top = ty

        return (bottom, top)

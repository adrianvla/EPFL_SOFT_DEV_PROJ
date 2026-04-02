from enum import Enum
from typing import Final

import networkx as nx
from math import hypot

from graph_utils import TypeNode
from utils import grid_to_pixels


class GridCell(Enum):
    GRASS = "grass"
    BUSH = "bush"
    CRYSTAL = "crystal"
    SPINNER_H = "spinner_h"
    SPINNER_V = "spinner_v"
    HOLE = "hole"
    BAT = "bat"
    SLIME = "slime"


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
        return cell not in (GridCell.HOLE, GridCell.BUSH)

    def __build_graph(self) -> nx.Graph[TypeNode]:
        graph: nx.Graph[TypeNode] = nx.Graph()

        for y in range(self.height):
            for x in range(self.width):
                if not self.__can_go_here(x, y):
                    continue

                node = (grid_to_pixels(x), grid_to_pixels(y))
                graph.add_node(node)

                neighbors_to_add: list[tuple[int, int]] = []

                if x > 0:
                    neighbors_to_add.append((x - 1, y))
                if y > 0:
                    neighbors_to_add.append((x, y - 1))
                if x > 0 and y > 0:
                    neighbors_to_add.append((x - 1, y - 1))
                if x < self.width - 1 and y > 0:
                    neighbors_to_add.append((x + 1, y - 1))

                for neighbor_x, neighbor_y in neighbors_to_add:
                    if not self.__can_go_here(neighbor_x, neighbor_y):
                        continue

                    graph.add_edge(node,(grid_to_pixels(neighbor_x), grid_to_pixels(neighbor_y)), weight=hypot(neighbor_x - x, neighbor_y - y))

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
}


def load_map_from_string(text: str) -> Map:
    """Parse a map from a text string with key-value header and ASCII grid."""
    lines = text.split("\n")
    idx = 0

    config: dict[str, str] = {}
    found_separator = False
    while idx < len(lines):
        line = lines[idx]
        idx += 1
        if line == "---":
            found_separator = True
            break
        if ":" not in line:
            raise InvalidMapFileException(f"Invalid config line: '{line}'")
        key, sep, value = line.partition(": ")
        if sep != ": ":
            raise InvalidMapFileException(
                f"Invalid config format (expected 'key: value'): '{line}'"
            )
        config[key] = value

    if not found_separator:
        raise InvalidMapFileException("Missing '---' separator after configuration")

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

    return Map(w, h, player_x, player_y, grid)


def load_map_from_file(path: str) -> Map:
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

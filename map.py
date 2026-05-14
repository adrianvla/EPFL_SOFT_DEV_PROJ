from __future__ import annotations

from itertools import product
from typing import Final, Any, Iterator

import networkx as nx
from math import hypot

from cell_types import GridCell, InvalidMapFileException
from chunk import Chunk
from constants import CHUNK_SIZE, NAVMESH_NODES_PER_CELL, MAP_GRAPH_BAD_BUSH_RADIUS
from graph_utils import TypeNode, navmesh_positions_in_cell
# from profiler_helper import profile
from switch_gate_system import SwitchGateSystem
from utils import grid_to_pixels
import yaml


class Map: # const
    """Immutable representation of a parsed game map.

    For text (grid-based) maps, width and height bound the playable area.
    For chunk-based (infinite) maps, width/height are None and the map
    contains only the chunks that have been generated.
    """

    _chunks: dict[tuple[int, int], Chunk]
    _width: int | None
    _height: int | None
    _player_start_x: int
    _player_start_y: int
    _graph: nx.Graph[TypeNode]
    _nodes_by_index: dict[tuple[int, int], TypeNode]
    _pending_chunk_coords: set[tuple[int, int]]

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
        self._chunks = {}

        for chunk_y in range((height + CHUNK_SIZE - 1) // CHUNK_SIZE):
            for chunk_x in range((width + CHUNK_SIZE - 1) // CHUNK_SIZE):
                chunk_grid: list[list[GridCell]] = []
                for local_y in range(CHUNK_SIZE):
                    row: list[GridCell] = []
                    for local_x in range(CHUNK_SIZE):
                        map_x = chunk_x * CHUNK_SIZE + local_x
                        map_y = chunk_y * CHUNK_SIZE + local_y
                        if map_x < width and map_y < height:
                            row.append(grid[map_y][map_x])
                        else:
                            row.append(GridCell.GRASS)
                    chunk_grid.append(row)
                self._chunks[(chunk_x, chunk_y)] = Chunk(chunk_x, chunk_y, chunk_grid)

        self._graph = nx.Graph()
        self._nodes_by_index = {}
        self._pending_chunk_coords = set()
        self.__build_graph()

    @classmethod
    def from_chunks(
        cls,
        chunks: dict[tuple[int, int], Chunk],
        player_start_x: int,
        player_start_y: int,
    ) -> "Map":
        """Create a Map from existing Chunk objects.

        Chunks are stored as-is; they are expected to already have the
        correct orientation (local_y=0 maps to absolute y=0).
        """
        instance = cls.__new__(cls)
        instance._chunks = dict(chunks)
        instance._player_start_x = player_start_x
        instance._player_start_y = player_start_y
        instance._width = None
        instance._height = None
        instance._graph = nx.Graph()
        instance._nodes_by_index = {}
        instance._pending_chunk_coords = set()
        instance.__build_graph()
        return instance

    @property
    def width(self) -> int:
        if self._width is not None:
            return self._width
        if not self._chunks:
            return 1
        min_cx = min(cx for cx, cy in self._chunks)
        max_cx = max(cx for cx, cy in self._chunks)
        return (max_cx - min_cx + 1) * CHUNK_SIZE

    @property
    def height(self) -> int:
        if self._height is not None:
            return self._height
        if not self._chunks:
            return 1
        min_cy = min(cy for cx, cy in self._chunks)
        max_cy = max(cy for cx, cy in self._chunks)
        return (max_cy - min_cy + 1) * CHUNK_SIZE

    @property
    def player_start_x(self) -> int:
        return self._player_start_x

    @property
    def player_start_y(self) -> int:
        return self._player_start_y

    @property
    def graph(self) -> nx.Graph[TypeNode]:
        return self._graph

    def add_chunk(self, chunk: Chunk) -> None:
        """Add a chunk to the map. Graph is NOT updated until regenerate_graph() is called."""
        coord = (chunk.chunk_x, chunk.chunk_y)
        self._chunks[coord] = chunk
        self._pending_chunk_coords.add(coord)

    def regenerate_graph(self) -> None:
        """Incrementally update graph for all pending chunks."""
        if not self._pending_chunk_coords:
            return

        def pending_cells() -> Iterator[tuple[int, int, GridCell]]:
            for chunk_x, chunk_y in self._pending_chunk_coords:
                chunk = self._chunks[(chunk_x, chunk_y)]
                for local_y in range(CHUNK_SIZE):
                    for local_x in range(CHUNK_SIZE):
                        abs_x = chunk_x * CHUNK_SIZE + local_x
                        abs_y = chunk_y * CHUNK_SIZE + local_y
                        yield (abs_x, abs_y, chunk.get(local_x, local_y))

        new_indices = self._build_nodes_for_cells(pending_cells())
        self._build_edges_for_indices(new_indices, skip_dedup=True)
        self._pending_chunk_coords.clear()

    def get(self, x: int, y: int) -> GridCell:
        if self._width is not None and self._height is not None:
            if x < 0 or x >= self._width or y < 0 or y >= self._height:
                raise IndexError(f"Grid coordinates ({x}, {y}) out of bounds")

        chunk_x = x // CHUNK_SIZE
        chunk_y = y // CHUNK_SIZE
        local_x = x % CHUNK_SIZE
        local_y = y % CHUNK_SIZE

        chunk = self._chunks.get((chunk_x, chunk_y))
        if chunk is None:
            raise IndexError(f"Grid coordinates ({x}, {y}) out of bounds")
        return chunk.get(local_x, local_y)

    def items(self) -> Iterator[tuple[int, int, GridCell]]: # this is an iterator to yield items of the map dynamically, to compact the logic into this single place because this isn't "just" iterating over x and y anymore
        if self._width is not None and self._height is not None:
            for y in range(self._height):
                for x in range(self._width):
                    yield (x, y, self.get(x, y))
        else:
            for (chunk_x, chunk_y), chunk in self._chunks.items():
                for local_y in range(CHUNK_SIZE):
                    for local_x in range(CHUNK_SIZE):
                        abs_x = chunk_x * CHUNK_SIZE + local_x
                        abs_y = chunk_y * CHUNK_SIZE + local_y
                        yield (abs_x, abs_y, chunk.get(local_x, local_y))

    def __can_go_here(self, x: int, y: int) -> bool:
        cell = self.get(x, y)
        return cell not in (GridCell.HOLE, GridCell.BUSH, GridCell.GATE)

    def __cell_navmesh_positions(self, grid_coordinate: int) -> list[float]:
        return navmesh_positions_in_cell(grid_coordinate, NAVMESH_NODES_PER_CELL)

    def _build_nodes_for_cells(
        self,
        cells: Iterator[tuple[int, int, GridCell]],
    ) -> set[tuple[int, int]]:
        new_indices: set[tuple[int, int]] = set()

        for x, y, cell in cells:
            if not self.__can_go_here(x, y):
                continue

            x_positions = self.__cell_navmesh_positions(x)
            y_positions = self.__cell_navmesh_positions(y)

            nearby_bushes = []
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    bx, by = x + dx, y + dy
                    try:
                        if self.get(bx, by) == GridCell.BUSH:
                            nearby_bushes.append(
                                (grid_to_pixels(bx), grid_to_pixels(by))
                            )
                    except IndexError:
                        pass

            for local_x, node_x in enumerate(x_positions):
                for local_y, node_y in enumerate(y_positions):
                    if any(
                        hypot(node_x - bush_x, node_y - bush_y)
                        < MAP_GRAPH_BAD_BUSH_RADIUS
                        for bush_x, bush_y in nearby_bushes
                    ):
                        continue

                    index = (
                        x * NAVMESH_NODES_PER_CELL + local_x,
                        y * NAVMESH_NODES_PER_CELL + local_y,
                    )
                    if index in self._nodes_by_index:
                        continue

                    node = (node_x, node_y)
                    self._graph.add_node(node)
                    self._nodes_by_index[index] = node
                    new_indices.add(index)

        return new_indices

    def _build_edges_for_indices(
        self,
        indices: set[tuple[int, int]],
        *,
        skip_dedup: bool = False,
    ) -> None:
        for index_x, index_y in indices:
            node_x, node_y = self._nodes_by_index[(index_x, index_y)]
            for dx, dy in product((-1, 0, 1), repeat=2):
                if dx == 0 and dy == 0:
                    continue

                neighbor_index = (index_x + dx, index_y + dy)
                neighbor = self._nodes_by_index.get(neighbor_index)
                if neighbor is None:
                    continue
                if not skip_dedup and neighbor_index < (index_x, index_y):
                    continue

                self._graph.add_edge(
                    (node_x, node_y),
                    neighbor,
                    weight=hypot(neighbor[0] - node_x, neighbor[1] - node_y),
                )

    # @profile
    def __build_graph(self) -> nx.Graph[TypeNode]:
        self._graph.clear()
        self._nodes_by_index.clear()

        new_indices = self._build_nodes_for_cells(self.items())
        self._build_edges_for_indices(
            set(self._nodes_by_index.keys()), skip_dedup=False
        )

        return self._graph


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
    "£": GridCell.LAVA,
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

    Returns (lo, hi) absolute grid coordinates for the spinner's movement range.
    """
    if horizontal:
        start, fixed = x, y
        end = game_map.width
        get = lambda c, f: game_map.get(c, f)
    else:
        start, fixed = y, x
        end = game_map.height
        get = lambda c, f: game_map.get(f, c)

    lo = start
    for c in range(start - 1, -1, -1):
        if get(c, fixed) == GridCell.BUSH:
            break
        lo = c

    hi = start
    for c in range(start + 1, end):
        if get(c, fixed) == GridCell.BUSH:
            break
        hi = c

    return (lo, hi)

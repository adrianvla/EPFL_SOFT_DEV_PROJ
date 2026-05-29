from __future__ import annotations

import math
from itertools import product
from typing import Final, Iterator

import networkx as nx

from cell_types import GridCell, InvalidMapFileException
from chunk import Chunk
from constants import CHUNK_SIZE, NAVMESH_NODES_PER_CELL, MAP_GRAPH_BAD_BUSH_RADIUS
from graph_utils import navmesh_positions_in_cell
# from profiler_helper import profile
from switch_gate_system import SwitchGateSystem
from utils import grid_to_pixels
from vector import Vec2i
import yaml


class Map: # const
    """Immutable representation of a parsed game map.

    For text (grid-based) maps, width and height bound the playable area.
    For chunk-based (infinite) maps, width/height are None and the map
    contains only the chunks that have been generated.
    """

    _chunks: dict[Vec2i, Chunk]
    _width: int | None
    _height: int | None
    _player_start_x: int
    _player_start_y: int
    _graph: nx.Graph[tuple[float, float]]
    _nodes_by_index: dict[Vec2i, tuple[float, float]]
    _nodes_by_chunk: dict[Vec2i, set[Vec2i]]
    _pending_chunk_coords: set[Vec2i]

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
                self._chunks[Vec2i(chunk_x, chunk_y)] = Chunk(chunk_x, chunk_y, chunk_grid)

        self._graph = nx.Graph()
        self._nodes_by_index = {}
        self._nodes_by_chunk = {}
        self._pending_chunk_coords = set()
        self.__build_graph()

    @classmethod
    def from_chunks(
        cls,
        chunks: dict[Vec2i, Chunk],
        player_start_x: int,
        player_start_y: int,
        width: int | None = None,
        height: int | None = None,
    ) -> "Map":
        """Create a Map from existing Chunk objects.

        Chunks are stored as-is; they are expected to already have the
        correct orientation (local_y=0 maps to absolute y=0).
        """
        instance = cls.__new__(cls)
        instance._chunks = dict(chunks)
        instance._player_start_x = player_start_x
        instance._player_start_y = player_start_y
        instance._width = width
        instance._height = height
        instance._graph = nx.Graph()
        instance._nodes_by_index = {}
        instance._nodes_by_chunk = {}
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
    def is_infinite(self) -> bool: # we added this or else in negative chunks the spinners would just hit an invisible barrier
        return self._width is None or self._height is None

    @property
    def min_x(self) -> int:
        if self._width is not None:
            return 0
        if not self._chunks:
            return 0
        return min(cx for cx, cy in self._chunks) * CHUNK_SIZE

    @property
    def max_x(self) -> int:
        if self._width is not None:
            return self._width - 1
        if not self._chunks:
            return 0
        return (max(cx for cx, cy in self._chunks) + 1) * CHUNK_SIZE - 1

    @property
    def min_y(self) -> int:
        if self._height is not None:
            return 0
        if not self._chunks:
            return 0
        return min(cy for cx, cy in self._chunks) * CHUNK_SIZE

    @property
    def max_y(self) -> int:
        if self._height is not None:
            return self._height - 1
        if not self._chunks:
            return 0
        return (max(cy for cx, cy in self._chunks) + 1) * CHUNK_SIZE - 1

    @property
    def player_start_x(self) -> int:
        return self._player_start_x

    @property
    def player_start_y(self) -> int:
        return self._player_start_y

    @property
    def graph(self) -> nx.Graph[tuple[float, float]]:
        return self._graph

    def add_chunk(self, chunk: Chunk) -> None:
        """Add a chunk to the map. Graph is NOT updated until regenerate_graph() is called."""
        coord = Vec2i(chunk.chunk_x, chunk.chunk_y)
        self._chunks[coord] = chunk
        self._pending_chunk_coords.add(coord)

    def remove_chunk(self, chunk_x: int, chunk_y: int) -> None:
        """Remove a chunk and its graph nodes from the map."""
        coord = Vec2i(chunk_x, chunk_y)
        if coord not in self._chunks:
            return

        del self._chunks[coord]
        self._pending_chunk_coords.discard(coord)

        indices = self._nodes_by_chunk.pop(coord, set())
        nodes_to_remove: list[tuple[float, float]] = []
        for index in indices:
            node = self._nodes_by_index.pop(index, None)
            if node is not None:
                nodes_to_remove.append(node)

        if nodes_to_remove:
            self._graph.remove_nodes_from(nodes_to_remove)

    def regenerate_graph(self) -> None:
        """Incrementally update graph for all pending chunks."""
        if not self._pending_chunk_coords:
            return

        def pending_cells() -> Iterator[tuple[int, int, GridCell]]:
            for chunk_x, chunk_y in self._pending_chunk_coords:
                chunk = self._chunks[Vec2i(chunk_x, chunk_y)]
                for local_y in range(CHUNK_SIZE):
                    for local_x in range(CHUNK_SIZE):
                        abs_x, abs_y = chunk.local_to_global(local_x, local_y)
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

        chunk = self._chunks.get(Vec2i(chunk_x, chunk_y))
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
                        abs_x, abs_y = chunk.local_to_global(local_x, local_y)
                        yield (abs_x, abs_y, chunk.get(local_x, local_y))

    def can_go_here(self, x: int, y: int) -> bool:
        cell = self._get_cell_fast(x, y)
        if cell is None:
            return False
        return cell not in (GridCell.HOLE, GridCell.BUSH, GridCell.GATE)

    def _get_cell_fast(self, x: int, y: int) -> GridCell | None:
        if self._width is not None and self._height is not None:
            if x < 0 or x >= self._width or y < 0 or y >= self._height:
                return None
        chunk_x = x // CHUNK_SIZE
        chunk_y = y // CHUNK_SIZE
        chunk = self._chunks.get(Vec2i(chunk_x, chunk_y))
        if chunk is None:
            return None
        return chunk.get(x % CHUNK_SIZE, y % CHUNK_SIZE)

    def __cell_navmesh_positions(self, grid_coordinate: int) -> list[float]:
        return navmesh_positions_in_cell(grid_coordinate, NAVMESH_NODES_PER_CELL)

    def _build_nodes_for_cells(
        self,
        cells: Iterator[tuple[int, int, GridCell]],
    ) -> set[Vec2i]:
        new_indices: set[Vec2i] = set()
        chunk_nodes: dict[Vec2i, set[Vec2i]] = {}

        for x, y, cell in cells:
            if cell in (GridCell.HOLE, GridCell.BUSH, GridCell.GATE):
                continue

            chunk_x = x // CHUNK_SIZE
            chunk_y = y // CHUNK_SIZE
            chunk_coord = Vec2i(chunk_x, chunk_y)

            x_positions = self.__cell_navmesh_positions(x)
            y_positions = self.__cell_navmesh_positions(y)

            nearby_bushes: list[tuple[float, float]] = []
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    bx, by = x + dx, y + dy
                    neighbor_cell = self._get_cell_fast(bx, by)
                    if neighbor_cell == GridCell.BUSH:
                        nearby_bushes.append(
                            (grid_to_pixels(bx), grid_to_pixels(by))
                        )

            for local_x, node_x in enumerate(x_positions):
                for local_y, node_y in enumerate(y_positions):
                    node_vec = (node_x, node_y)
                    if any(
                        math.hypot(node_x - bush_x, node_y - bush_y)
                        < MAP_GRAPH_BAD_BUSH_RADIUS
                        for bush_x, bush_y in nearby_bushes
                    ):
                        continue

                    index = Vec2i(
                        x * NAVMESH_NODES_PER_CELL + local_x,
                        y * NAVMESH_NODES_PER_CELL + local_y,
                    )
                    if index in self._nodes_by_index:
                        continue

                    self._graph.add_node(node_vec)
                    self._nodes_by_index[index] = node_vec
                    new_indices.add(index)
                    if chunk_coord not in chunk_nodes:
                        chunk_nodes[chunk_coord] = set()
                    chunk_nodes[chunk_coord].add(index)

        for chunk_coord, indices in chunk_nodes.items():
            if chunk_coord not in self._nodes_by_chunk:
                self._nodes_by_chunk[chunk_coord] = set()
            self._nodes_by_chunk[chunk_coord].update(indices)

        return new_indices

    def _build_edges_for_indices(
        self,
        indices: set[Vec2i],
        *,
        skip_dedup: bool = False,
    ) -> None:
        edges: list[tuple[tuple[float, float], tuple[float, float], dict[str, float]]] = []
        for index in indices:
            node_vec = self._nodes_by_index[index]
            for dx, dy in product((-1, 0, 1), repeat=2):
                if dx == 0 and dy == 0:
                    continue

                neighbor_index = Vec2i(index.x + dx, index.y + dy)
                neighbor_vec = self._nodes_by_index.get(neighbor_index)
                if neighbor_vec is None:
                    continue
                if not skip_dedup and neighbor_index < index:
                    continue

                edges.append(
                    (
                        node_vec,
                        neighbor_vec,
                        {"weight": math.hypot(neighbor_vec[0] - node_vec[0], neighbor_vec[1] - node_vec[1])},
                    )
                )
        self._graph.add_edges_from(edges)

    # @profile
    def __build_graph(self) -> nx.Graph[tuple[float, float]]:
        self._graph.clear()
        self._nodes_by_index.clear()
        self._nodes_by_chunk.clear()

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
    config = yaml.safe_load(yaml_string)
    switches = config.get("switches", [])
    gates = config.get("gates", [])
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




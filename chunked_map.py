from typing import Final, Callable
import random

from cell_types import GridCell
from chunk import Chunk
from constants import CHUNK_SIZE, MAP_GENERATION_SEED, MAP_GENERATION_RADIUS, TILE_SIZE
from map import Map
from profiler_helper import profile


def _generate_cell( #btw this is just a test
        chunk_x: int, chunk_y: int, local_x: int, local_y: int
) -> GridCell:
    random.seed(MAP_GENERATION_SEED + chunk_x * 1000 + chunk_y * 10000 + local_x * 7 + local_y * 13)
    rand = random.random()
    if rand < 0.9:
        return GridCell.GRASS
    elif rand < 0.95:
        return GridCell.BUSH
    elif rand < 0.99:
        return GridCell.BAT
    else:
        return GridCell.CRYSTAL


class ChunkedMapManager:
    _memory: dict[tuple[int, int], Chunk]
    _chunk_size: Final[int] = CHUNK_SIZE
    _auto_expand: bool # if true will generate map
    on_map_update: Callable[[Map, list[tuple[int, int]]], None] | None = None

    def __init__(self, auto_expand: bool = True) -> None:
        self._memory = {}
        self._auto_expand = auto_expand

    @profile
    def update(self, player_position: tuple[float, float]) -> None:
        if not self._auto_expand:
            return

        px, py = player_position
        player_chunk_x = int(px // (self._chunk_size * TILE_SIZE))
        player_chunk_y = int(py // (self._chunk_size * TILE_SIZE))

        new_chunks: list[tuple[int, int]] = []

        for dy in range(-MAP_GENERATION_RADIUS, MAP_GENERATION_RADIUS + 1):
            for dx in range(-MAP_GENERATION_RADIUS, MAP_GENERATION_RADIUS + 1):
                chunk_x = player_chunk_x + dx
                chunk_y = player_chunk_y + dy
                if (chunk_x, chunk_y) not in self._memory:
                    chunk = self._generate_chunk(chunk_x, chunk_y)
                    self._memory[(chunk_x, chunk_y)] = chunk
                    new_chunks.append((chunk_x, chunk_y))

        if new_chunks and self.on_map_update is not None:
            new_map = self.build_map()
            self.on_map_update(new_map, new_chunks)

    @profile
    def build_map(self) -> Map:
        """Build a Map from all chunks currently in memory."""
        if not self._memory:
            return Map(1, 1, 0, 0, [[GridCell.GRASS]])

        chunks: dict[tuple[int, int], Chunk] = {}
        for (cx, cy), chunk in self._memory.items():
            grid: list[list[GridCell]] = []
            for local_y in range(self._chunk_size):
                row: list[GridCell] = []
                for local_x in range(self._chunk_size):
                    row.append(chunk.get(local_x, local_y))
                grid.append(row)
            # Flip so local_y=0 corresponds to absolute y=0 (bottom)
            grid.reverse()
            chunks[(cx, cy)] = Chunk(cx, cy, grid)

        if (0, 0) in self._memory:
            player_start_x = self._chunk_size // 2
            player_start_y = self._chunk_size // 2
        else:
            min_cx = min(cx for cx, cy in self._memory)
            max_cx = max(cx for cx, cy in self._memory)
            min_cy = min(cy for cx, cy in self._memory)
            max_cy = max(cy for cx, cy in self._memory)
            player_start_x = (min_cx + max_cx + 1) * self._chunk_size // 2
            player_start_y = (min_cy + max_cy + 1) * self._chunk_size // 2

        return Map.from_chunks(chunks, player_start_x, player_start_y)

    def _generate_chunk(self, chunk_x: int, chunk_y: int) -> Chunk:
        grid = []
        for local_y in range(self._chunk_size):
            row = []
            for local_x in range(self._chunk_size):
                cell = _generate_cell(chunk_x, chunk_y, local_x, local_y)
                row.append(cell)
            grid.append(row)
        return Chunk(chunk_x, chunk_y, grid)

    def get(self, chunk_x: int, chunk_y: int) -> Chunk | None:
        return self._memory.get((chunk_x, chunk_y))

    def clear_memory(self) -> None:
        self._memory.clear()

    @property
    def loaded_chunks(self) -> list[tuple[int, int]]:
        return list(self._memory.keys())

    @classmethod
    def from_map(cls, game_map: Map) -> "ChunkedMapManager": # it will init
        cmm = cls(auto_expand=False)
        for chunk_y in range((game_map.height + CHUNK_SIZE - 1) // CHUNK_SIZE):
            for chunk_x in range((game_map.width + CHUNK_SIZE - 1) // CHUNK_SIZE):
                grid = []
                for local_y in range(CHUNK_SIZE):
                    row = []
                    for local_x in range(CHUNK_SIZE):
                        map_x = chunk_x * CHUNK_SIZE + local_x
                        map_y = chunk_y * CHUNK_SIZE + local_y
                        if map_x < game_map.width and map_y < game_map.height:
                            row.append(game_map.get(map_x, map_y))
                        else:
                            row.append(GridCell.GRASS)
                    grid.append(row)
                # Flip so local_y=0 is the top row (matches procedural chunks)
                grid.reverse()
                chunk = Chunk(chunk_x, chunk_y, grid)
                cmm._memory[(chunk_x, chunk_y)] = chunk
        return cmm

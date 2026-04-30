from typing import Final
import random

from chunk import Chunk
from constants import CHUNK_SIZE, MAP_GENERATION_SEED, MAP_GENERATION_RADIUS, TILE_SIZE
from map import GridCell, Map


def _generate_cell(
        chunk_x: int, chunk_y: int, local_x: int, local_y: int
) -> GridCell:
    """Decide what type of tile to place at this position (grass, bush, crystal...)."""
    random.seed(MAP_GENERATION_SEED + chunk_x * 1000 + chunk_y * 10000 + local_x * 7 + local_y * 13)

    rand = random.random()
    if rand < 0.6:
        return GridCell.GRASS
    elif rand < 0.8:
        return GridCell.BUSH
    else:
        return GridCell.CRYSTAL


class ChunkedMapManager:
    """Chunks are generated and stored in memory."""

    _memory: dict[tuple[int, int], Chunk]
    _chunk_size: Final[int] = CHUNK_SIZE
    _new_chunks: list[tuple[int, int]]

    def __init__(self) -> None:
        self._memory = {}
        self._new_chunks = []


    @property
    def new_chunks(self) -> list[tuple[int, int]]:
        return self._new_chunks.copy()

    def update(self, player_position: tuple[float, float]) -> None:
        """Update chunks around the player position."""
        self._new_chunks.clear()
        px, py = player_position
        player_chunk_x = int(px // (self._chunk_size * TILE_SIZE))
        player_chunk_y = int(py // (self._chunk_size * TILE_SIZE))

        for dy in range(-MAP_GENERATION_RADIUS, MAP_GENERATION_RADIUS + 1):
            for dx in range(-MAP_GENERATION_RADIUS, MAP_GENERATION_RADIUS + 1):
                chunk_x = player_chunk_x + dx
                chunk_y = player_chunk_y + dy
                if (chunk_x, chunk_y) not in self._memory:
                    chunk = self._generate_chunk(chunk_x, chunk_y)
                    self._memory[(chunk_x, chunk_y)] = chunk
                    self._new_chunks.append((chunk_x, chunk_y))
                    print(f"Chunk ({chunk_x},{chunk_y}) generated")

    def build_map(self) -> Map:
        """Build a Map from all chunks currently in memory."""
        if not self._memory:
            return Map(1, 1, 0, 0, [[GridCell.GRASS]])

        min_cx = min(cx for cx, cy in self._memory)
        max_cx = max(cx for cx, cy in self._memory)
        min_cy = min(cy for cx, cy in self._memory)
        max_cy = max(cy for cx, cy in self._memory)

        width = (max_cx - min_cx + 1) * self._chunk_size
        height = (max_cy - min_cy + 1) * self._chunk_size

        grid: list[list[GridCell]] = [
            [GridCell.GRASS for _ in range(width)] for _ in range(height)
        ]

        for (cx, cy), chunk in self._memory.items():
            world_x_offset = (cx - min_cx) * self._chunk_size
            world_y_offset = (cy - min_cy) * self._chunk_size
            for local_y in range(self._chunk_size):
                for local_x in range(self._chunk_size):
                    # Flip y so Map's y=0 is the bottom
                    map_y = world_y_offset + (self._chunk_size - 1 - local_y)
                    map_x = world_x_offset + local_x
                    grid[map_y][map_x] = chunk.get(local_x, local_y)

        # Player start at center of chunk (0, 0) if it exists
        if (0, 0) in self._memory:
            player_start_x = -min_cx * self._chunk_size + self._chunk_size // 2
            player_start_y = -min_cy * self._chunk_size + self._chunk_size // 2
        else:
            player_start_x = width // 2
            player_start_y = height // 2

        return Map(width, height, player_start_x, player_start_y, grid)

    def _generate_chunk(self, chunk_x: int, chunk_y: int) -> Chunk:
        """Build a 16x16 zone by creating each tile one by one."""
        grid = []
        for local_y in range(self._chunk_size):
            row = []
            for local_x in range(self._chunk_size):
                cell = _generate_cell(chunk_x, chunk_y, local_x, local_y)
                row.append(cell)
            grid.append(row)
        
        return Chunk(chunk_x, chunk_y, grid)

    def get(self, chunk_x: int, chunk_y: int) -> Chunk | None:
        """Get a chunk by its coordinates."""
        return self._memory.get((chunk_x, chunk_y))

    def clear_memory(self) -> None:
        """Clear all stored chunks from memory."""
        self._memory.clear()
        self._instructions.clear()
        self._new_chunks.clear()

    @classmethod
    def from_map(cls, game_map: Map) -> ChunkedMapManager:
        cmm = cls()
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
                chunk = Chunk(chunk_x, chunk_y, grid)
                cmm._memory[(chunk_x, chunk_y)] = chunk
        return cmm

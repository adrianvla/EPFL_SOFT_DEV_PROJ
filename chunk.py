from typing import Final

from constants import CHUNK_SIZE
from cell_types import GridCell


class Chunk:
    """Immutable 16x16 chunk of tiles."""

    _chunk_x: Final[int]
    _chunk_y: Final[int]
    _grid: Final[list[list[GridCell]]]

    def __init__(self, chunk_x: int, chunk_y: int, grid: list[list[GridCell]]) -> None:
        self._chunk_x = chunk_x
        self._chunk_y = chunk_y
        self._grid = [row.copy() for row in grid]

    @property
    def chunk_x(self) -> int:
        return self._chunk_x

    @property
    def chunk_y(self) -> int:
        return self._chunk_y

    def local_to_global(self, local_x: int, local_y: int) -> tuple[int, int]:
        return self._chunk_x * CHUNK_SIZE + local_x, self._chunk_y * CHUNK_SIZE + local_y

    def get(self, local_x: int, local_y: int) -> GridCell:
        if local_x < 0 or local_x >= CHUNK_SIZE or local_y < 0 or local_y >= CHUNK_SIZE:
            raise IndexError(
                f"Local chunk coordinates ({local_x}, {local_y}) out of bounds for {CHUNK_SIZE}x{CHUNK_SIZE} chunk"
            )
        return self._grid[local_y][local_x]
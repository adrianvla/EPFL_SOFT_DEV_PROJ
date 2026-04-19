from typing import Final
import random

from chunk import Chunk
from map import GridCell


class ChunkMemory:
    """Chunks are generated and stored in memory."""

    _memory: dict[tuple[int, int], Chunk]
    _seed: Final[int]
    _chunk_size: Final[int] = Chunk.CHUNK_SIZE

    def __init__(self, seed: int) -> None:
        self._seed = seed
        self._memory = {}

    def get_chunk(self, chunk_x: int, chunk_y: int) -> Chunk:
        """Get or generate a chunk at the given coordinates."""
        key = (chunk_x, chunk_y)
        
        # If the chunk is already in memory, we return it
        if key in self._memory:
            return self._memory[key]
        
        # Otherwise, generate and store the new chunk
        chunk = self._generate_chunk(chunk_x, chunk_y)
        self._memory[key] = chunk
        return chunk

    def _generate_chunk(self, chunk_x: int, chunk_y: int) -> Chunk:
        """Build a 16x16 zone by creating each tile one by one."""
        grid = []
        
        # Create a 16x16 grid
        for local_y in range(self._chunk_size):
            row = []
            for local_x in range(self._chunk_size):
                cell = self._generate_cell(chunk_x, chunk_y, local_x, local_y)
                row.append(cell)
            grid.append(row)
        
        return Chunk(chunk_x, chunk_y, grid)

    def _generate_cell(
        self, chunk_x: int, chunk_y: int, local_x: int, local_y: int
    ) -> GridCell:
        """Decide what type of tile to place at this position (grass, bush, crystal...)."""
        # Created a unique seed for this cell
        random.seed(self._seed + chunk_x * 1000 + chunk_y * 10000 + local_x * 7 + local_y * 13)
        
        # Random generation based on the seed ### TO MODIFY !!! (IF necessary)###
        rand = random.random()
        if rand < 0.6:
            return GridCell.GRASS
        elif rand < 0.8:
            return GridCell.BUSH
        else:
            return GridCell.CRYSTAL

    def clear_memory(self) -> None:
        """Clear all stored chunks from memory."""
        self._memory.clear()

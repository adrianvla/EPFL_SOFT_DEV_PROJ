from chunk_memory import ChunkMemory
from chunk import Chunk
from map import Map, GridCell


class InfiniteMapGenerator:
    """Combine chunks from memory into a playable map."""

    def __init__(self, chunk_memory: ChunkMemory) -> None:
        self.chunk_memory = chunk_memory

    def build_map(self, width: int, height: int) -> Map:
        """Build a map by assembling chunks."""
        grid = []
        
        for y in range(height):
            row = []
            for x in range(width):
                # Cells belongs to which chunk ?
                chunk_x = x // Chunk.CHUNK_SIZE
                chunk_y = y // Chunk.CHUNK_SIZE
                
                # Position inside the chunk
                local_x = x % Chunk.CHUNK_SIZE
                local_y = y % Chunk.CHUNK_SIZE
                
                # Get the chunk and the cell
                chunk = self.chunk_memory.get_chunk(chunk_x, chunk_y)
                cell = chunk.get(local_x, local_y)
                
                row.append(cell)
            grid.append(row)
        
        # Player starts in the middle
        player_start_x = width // 2
        player_start_y = height // 2
        
        return Map(width, height, player_start_x, player_start_y, grid)

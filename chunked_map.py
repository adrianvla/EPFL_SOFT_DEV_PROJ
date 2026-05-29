from typing import Final, Callable
import random

from cell_types import GridCell
from chunk import Chunk
from constants import CHUNK_SIZE, MAP_GENERATION_SEED, MAP_GENERATION_RADIUS, TILE_SIZE, LAZY_CHUNK_PROCESSING_PER_FRAME
from map import Map
from switch_gate_system import SwitchGateSystem
from vector import Vec2i
# from profiler_helper import profile


class ChunkedMapManager:
    _memory: dict[Vec2i, Chunk]
    _current_map: Map | None
    _chunk_size: Final[int] = CHUNK_SIZE
    _auto_expand: bool
    _source_map: Map | None
    _base_map: Map | None
    on_map_update: Callable[[Map, list[Vec2i] | None, list[Vec2i] | None], None] | None = None

    def __init__(self, auto_expand: bool = True) -> None:
        self._memory = {}
        self._current_map = None
        self._auto_expand = auto_expand
        self._source_map = None
        self._base_map = None

    # @profile
    def update(self, player_position: tuple[float, float]) -> None:
        if not self._auto_expand:
            return

        px, py = player_position
        player_chunk_x = int(px // (self._chunk_size * TILE_SIZE))
        player_chunk_y = int(py // (self._chunk_size * TILE_SIZE))

        new_chunks: list[Vec2i] = []

        for dy in range(-MAP_GENERATION_RADIUS, MAP_GENERATION_RADIUS + 1):
            for dx in range(-MAP_GENERATION_RADIUS, MAP_GENERATION_RADIUS + 1):
                chunk_x = player_chunk_x + dx
                chunk_y = player_chunk_y + dy
                chunk_coord = Vec2i(chunk_x, chunk_y)
                if chunk_coord not in self._memory:
                    chunk = self._generate_chunk(chunk_x, chunk_y)
                    self._memory[chunk_coord] = chunk
                    new_chunks.append(chunk_coord)
                    if len(new_chunks) >= LAZY_CHUNK_PROCESSING_PER_FRAME:
                        break
            if len(new_chunks) >= LAZY_CHUNK_PROCESSING_PER_FRAME:
                break

        if new_chunks and self.on_map_update is not None:
            if self._current_map is None:
                self._current_map = self.build_map()
            else:
                for chunk_coord in new_chunks:
                    chunk = self._memory[chunk_coord]
                    self._current_map.add_chunk(chunk)
                self._current_map.regenerate_graph()

            self.on_map_update(self._current_map, new_chunks, None)

    def remove_chunks(self, chunks: list[Vec2i]) -> None:
        if not chunks:
            return
        for chunk_coord in chunks:
            self._memory.pop(chunk_coord, None)
        # self._current_map = None # we have commented this out since this results in a 3x speedup in chunk generation, so the lag spike is less
        if self.on_map_update is not None:
            if self._current_map is None:
                self._current_map = self.build_map()
            self.on_map_update(self._current_map, None, chunks)

    # @profile
    def build_map(self) -> Map:
        """Build a Map from all chunks currently in memory."""
        if not self._memory:
            return Map(1, 1, 0, 0, [[GridCell.GRASS]])

        chunks: dict[Vec2i, Chunk] = {}
        for chunk_coord, chunk in self._memory.items():
            chunks[chunk_coord] = chunk

        if self._source_map is not None:
            player_start_x = self._source_map.player_start_x
            player_start_y = self._source_map.player_start_y
            return Map.from_chunks(
                chunks, player_start_x, player_start_y,
                self._source_map.width, self._source_map.height
            )

        if self._base_map is not None:
            player_start_x = self._base_map.player_start_x
            player_start_y = self._base_map.player_start_y
            return Map.from_chunks(chunks, player_start_x, player_start_y)

        if Vec2i(0, 0) in self._memory:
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

    def _generate_cell(
        self, chunk_x: int, chunk_y: int, local_x: int, local_y: int
    ) -> GridCell:
        random.seed(
            MAP_GENERATION_SEED
            + chunk_x * 1000
            + chunk_y * 10000
            + local_x * 7
            + local_y * 13
        )
        rand = random.random()
        if rand < 0.9:
            return GridCell.GRASS
        elif rand < 0.95:
            return GridCell.BUSH
        elif rand < 0.99:
            return GridCell.BAT
        else:
            return GridCell.CRYSTAL

    def _generate_chunk(self, chunk_x: int, chunk_y: int) -> Chunk:
        grid = []
        for local_y in range(self._chunk_size):
            row = []
            for local_x in range(self._chunk_size):
                cell = self._generate_cell(chunk_x, chunk_y, local_x, local_y)
                row.append(cell)
            grid.append(row)
        return Chunk(chunk_x, chunk_y, grid)

    def get(self, chunk_x: int, chunk_y: int) -> Chunk | None:
        return self._memory.get(Vec2i(chunk_x, chunk_y))

    def clear_memory(self) -> None:
        self._memory.clear()
        self._current_map = None

    @property
    def loaded_chunks(self) -> list[Vec2i]:
        return list(self._memory.keys())

    @classmethod
    def from_map(cls, game_map: Map) -> "ChunkedMapManager":
        cmm = cls(auto_expand=False)
        cmm._source_map = game_map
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
                cmm._memory[Vec2i(chunk_x, chunk_y)] = chunk
        return cmm


class TiledChunkedMapManager(ChunkedMapManager):
    def __init__(self, base_map: Map, base_sgs: "SwitchGateSystem") -> None:
        super().__init__(auto_expand=True)
        self._base_map = base_map
        self._base_sgs = base_sgs
        self._materialized_tiles: set[Vec2i] = {Vec2i(0, 0)}

    def _generate_cell(
        self, chunk_x: int, chunk_y: int, local_x: int, local_y: int
    ) -> GridCell:
        assert self._base_map is not None
        abs_x = chunk_x * self._chunk_size + local_x
        abs_y = chunk_y * self._chunk_size + local_y
        base_x = abs_x % self._base_map.width
        base_y = abs_y % self._base_map.height
        return self._base_map.get(base_x, base_y)

    def clear_memory(self) -> None:
        super().clear_memory()
        self._materialized_tiles = {Vec2i(0, 0)}

    def _generate_chunk(self, chunk_x: int, chunk_y: int) -> Chunk:
        chunk = super()._generate_chunk(chunk_x, chunk_y)
        self._materialize_tile_copies_for_chunk(chunk_x, chunk_y)
        return chunk

    def _materialize_tile_copies_for_chunk(self, chunk_x: int, chunk_y: int) -> None:
        assert self._base_map is not None
        abs_x_start = chunk_x * self._chunk_size
        abs_x_end = abs_x_start + self._chunk_size - 1
        abs_y_start = chunk_y * self._chunk_size
        abs_y_end = abs_y_start + self._chunk_size - 1
        map_w = self._base_map.width
        map_h = self._base_map.height
        min_tx = abs_x_start // map_w
        max_tx = abs_x_end // map_w
        min_ty = abs_y_start // map_h
        max_ty = abs_y_end // map_h
        for tx in range(min_tx, max_tx + 1):
            for ty in range(min_ty, max_ty + 1):
                tile_x_start = tx * map_w
                tile_x_end = tile_x_start + map_w - 1
                tile_y_start = ty * map_h
                tile_y_end = tile_y_start + map_h - 1
                if (
                    abs_x_start <= tile_x_end
                    and abs_x_end >= tile_x_start
                    and abs_y_start <= tile_y_end
                    and abs_y_end >= tile_y_start
                ):
                    tile_coord = Vec2i(tx, ty)
                    if tile_coord not in self._materialized_tiles:
                        self._base_sgs.add_tiled_copy(tx, ty, map_w, map_h)
                        self._materialized_tiles.add(tile_coord)

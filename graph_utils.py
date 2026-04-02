from typing import TypeAlias

from constants import TILE_SIZE

TypeNode: TypeAlias = tuple[float, float]


def navmesh_positions_in_cell(grid_coordinate: int, node_count: int) -> list[float]:
    if node_count <= 0 or node_count % 2 == 0:
        raise ValueError("node_count must be a strictly positive odd integer")

    cell_origin = grid_coordinate * TILE_SIZE
    return [
        cell_origin + ((2 * i + 1) * TILE_SIZE) / (2 * node_count)
        for i in range(node_count)
    ]


def nearest_navmesh_coordinate(value: float, node_count: int) -> float:
    step = TILE_SIZE / node_count
    origin = step / 2
    return round((value - origin) / step) * step + origin

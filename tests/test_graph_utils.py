import pytest

from constants import NAVMESH_NODES_PER_CELL
from graph_utils import navmesh_positions_in_cell
from map import GridCell, Map
from utils import grid_to_pixels
from vector import Vec2


def test_build_grid_graph_places_nodes_at_cell_centers() -> None:
    game_map = Map(2, 2, 0, 0, [[GridCell.GRASS] * 2 for _ in range(2)])

    graph = game_map.graph

    assert Vec2(grid_to_pixels(0), grid_to_pixels(0)) in graph.nodes
    assert Vec2(grid_to_pixels(1), grid_to_pixels(0)) in graph.nodes
    assert Vec2(grid_to_pixels(0), grid_to_pixels(1)) in graph.nodes
    assert Vec2(grid_to_pixels(1), grid_to_pixels(1)) in graph.nodes
    assert len(graph.nodes) == 4 * NAVMESH_NODES_PER_CELL**2


def test_build_grid_graph_connects_cardinal_and_diagonal_neighbors() -> None:
    game_map = Map(3, 3, 0, 0, [[GridCell.GRASS] * 3 for _ in range(3)])

    graph = game_map.graph
    center = Vec2(grid_to_pixels(1), grid_to_pixels(1))
    step = (
        navmesh_positions_in_cell(1, NAVMESH_NODES_PER_CELL)[1]
        - navmesh_positions_in_cell(1, NAVMESH_NODES_PER_CELL)[0]
    )
    neighbors = set(graph.neighbors(center))
    valid_x = (center[0] - step, center[0], center[0] + step)
    valid_y = (center[1] - step, center[1], center[1] + step)

    assert len(neighbors) == 8
    assert all(
        any(neighbor[0] == pytest.approx(x) for x in valid_x)
        and any(neighbor[1] == pytest.approx(y) for y in valid_y)
        for neighbor in neighbors
    )
    assert all(neighbor != center for neighbor in neighbors)


def test_build_grid_graph_skips_holes_and_walls() -> None:
    game_map = Map(
        3,
        3,
        0,
        0,
        [
            [GridCell.GRASS, GridCell.GRASS, GridCell.GRASS],
            [GridCell.GRASS, GridCell.HOLE, GridCell.BUSH],
            [GridCell.GRASS, GridCell.GRASS, GridCell.GRASS],
        ],
    )

    graph = game_map.graph
    hole = Vec2(grid_to_pixels(1), grid_to_pixels(1))
    wall = Vec2(grid_to_pixels(2), grid_to_pixels(1))
    left_of_hole = Vec2(grid_to_pixels(0), grid_to_pixels(1))
    right_of_hole = Vec2(grid_to_pixels(2), grid_to_pixels(1))

    assert hole not in graph.nodes
    assert wall not in graph.nodes
    assert not graph.has_edge(left_of_hole, hole)
    assert not graph.has_edge(left_of_hole, right_of_hole)


def test_build_grid_graph_skips_gates() -> None:
    game_map = Map(
        3,
        3,
        0,
        0,
        [
            [GridCell.GRASS, GridCell.GRASS, GridCell.GRASS],
            [GridCell.GRASS, GridCell.GATE, GridCell.GRASS],
            [GridCell.GRASS, GridCell.GRASS, GridCell.GRASS],
        ],
    )

    graph = game_map.graph
    gate = Vec2(grid_to_pixels(1), grid_to_pixels(1))
    left_of_gate = Vec2(grid_to_pixels(0), grid_to_pixels(1))
    right_of_gate = Vec2(grid_to_pixels(2), grid_to_pixels(1))

    assert gate not in graph.nodes
    assert not graph.has_edge(left_of_gate, gate)
    assert not graph.has_edge(left_of_gate, right_of_gate)


def test_build_grid_graph_skips_nodes_too_close_to_bush_centers() -> None:
    game_map = Map(
        3,
        3,
        0,
        0,
        [
            [GridCell.GRASS, GridCell.GRASS, GridCell.GRASS],
            [GridCell.GRASS, GridCell.BUSH, GridCell.GRASS],
            [GridCell.GRASS, GridCell.GRASS, GridCell.GRASS],
        ],
    )

    graph = game_map.graph
    left_cell_x = navmesh_positions_in_cell(0, NAVMESH_NODES_PER_CELL)[2]
    center_cell_y = navmesh_positions_in_cell(1, NAVMESH_NODES_PER_CELL)[1]
    below_cell_y = navmesh_positions_in_cell(0, NAVMESH_NODES_PER_CELL)[2]

    assert Vec2(left_cell_x, center_cell_y) not in graph.nodes
    assert Vec2(grid_to_pixels(1), below_cell_y) not in graph.nodes
    assert Vec2(float(grid_to_pixels(0)), float(grid_to_pixels(0))) in graph.nodes

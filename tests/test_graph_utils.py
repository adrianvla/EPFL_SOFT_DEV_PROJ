from map import GridCell, Map
from utils import grid_to_pixels


def test_build_grid_graph_places_nodes_at_cell_centers() -> None:
    game_map = Map(2, 2, 0, 0, [[GridCell.GRASS] * 2 for _ in range(2)])

    graph = game_map.graph

    assert set(graph.nodes) == {
        (grid_to_pixels(0), grid_to_pixels(0)),
        (grid_to_pixels(1), grid_to_pixels(0)),
        (grid_to_pixels(0), grid_to_pixels(1)),
        (grid_to_pixels(1), grid_to_pixels(1)),
    }


def test_build_grid_graph_connects_cardinal_and_diagonal_neighbors() -> None:
    game_map = Map(3, 3, 0, 0, [[GridCell.GRASS] * 3 for _ in range(3)])

    graph = game_map.graph
    center = (grid_to_pixels(1), grid_to_pixels(1))

    assert set(graph.neighbors(center)) == {
        (grid_to_pixels(0), grid_to_pixels(1)),
        (grid_to_pixels(2), grid_to_pixels(1)),
        (grid_to_pixels(1), grid_to_pixels(0)),
        (grid_to_pixels(1), grid_to_pixels(2)),
        (grid_to_pixels(0), grid_to_pixels(0)),
        (grid_to_pixels(2), grid_to_pixels(0)),
        (grid_to_pixels(0), grid_to_pixels(2)),
        (grid_to_pixels(2), grid_to_pixels(2)),
    }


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
    hole = (grid_to_pixels(1), grid_to_pixels(1))
    wall = (grid_to_pixels(2), grid_to_pixels(1))
    left_of_hole = (grid_to_pixels(0), grid_to_pixels(1))
    right_of_hole = (grid_to_pixels(2), grid_to_pixels(1))

    assert hole not in graph.nodes
    assert wall not in graph.nodes
    assert not graph.has_edge(left_of_hole, hole)
    assert not graph.has_edge(left_of_hole, right_of_hole)

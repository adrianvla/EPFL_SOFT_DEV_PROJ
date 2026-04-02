from unittest.mock import patch

import arcade
import pytest

from constants import NAVMESH_NODES_PER_CELL, SCALE
from textures import TEXTURE_BUSH
from graph_utils import navmesh_positions_in_cell
from map import GridCell, Map
from player import Player
from slime import Slime
from utils import grid_to_pixels


def test_slime_uses_navmesh_to_avoid_blocked_tile() -> None:
    game_map = Map(
        3,
        2,
        2,
        0,
        [
            [GridCell.SLIME, GridCell.BUSH, GridCell.GRASS],
            [GridCell.GRASS, GridCell.GRASS, GridCell.GRASS],
        ],
    )
    player = Player(game_map)
    walls = arcade.SpriteList()
    slime = Slime(0, 0, SCALE, game_map, player, lambda: walls)
    slime.destination = (slime.center_x, slime.center_y)
    slime._path = []

    with patch("arcade.has_line_of_sight", return_value=True):
        slime.on_update(1 / 60)

    assert slime.path[-1] == (float(grid_to_pixels(2)), float(grid_to_pixels(0)))
    assert slime.destination == slime.path[0]
    assert (float(grid_to_pixels(1)), float(grid_to_pixels(1))) in slime.path
    assert slime.center_x == pytest.approx(grid_to_pixels(0))
    assert slime.center_y > grid_to_pixels(0)


def test_slime_returns_to_navmesh_before_next_edge() -> None:
    game_map = Map(
        3,
        2,
        2,
        0,
        [
            [GridCell.SLIME, GridCell.BUSH, GridCell.GRASS],
            [GridCell.GRASS, GridCell.GRASS, GridCell.GRASS],
        ],
    )
    player = Player(game_map)
    walls = arcade.SpriteList()
    slime = Slime(0, 0, SCALE, game_map, player, lambda: walls)
    slime.center_x = grid_to_pixels(0) + 5
    slime.center_y = grid_to_pixels(0) + 3
    slime.destination = (slime.center_x, slime.center_y)
    slime._path = []

    with patch("arcade.has_line_of_sight", return_value=True):
        slime.on_update(1 / 60)

    assert slime.destination == slime.path[0]
    assert slime.path[0] == (float(grid_to_pixels(0)), float(grid_to_pixels(0)))
    assert slime.path[-1] == (float(grid_to_pixels(2)), float(grid_to_pixels(0)))


def test_slime_does_not_vibrate_while_chasing_same_goal() -> None:
    game_map = Map(
        3,
        2,
        2,
        0,
        [
            [GridCell.SLIME, GridCell.BUSH, GridCell.GRASS],
            [GridCell.GRASS, GridCell.GRASS, GridCell.GRASS],
        ],
    )
    player = Player(game_map)
    walls = arcade.SpriteList()
    slime = Slime(0, 0, SCALE, game_map, player, lambda: walls)
    slime.destination = (slime.center_x, slime.center_y)
    slime._path = []

    positions: list[tuple[float, float]] = []
    with patch("arcade.has_line_of_sight", return_value=True):
        for _ in range(5):
            slime.on_update(1 / 60)
            positions.append((slime.center_x, slime.center_y))

    assert positions[0][1] < positions[-1][1]
    assert len(set(positions)) == len(positions)


def test_slime_keeps_following_current_edge_when_goal_changes() -> None:
    game_map = Map(
        3,
        2,
        2,
        0,
        [
            [GridCell.SLIME, GridCell.BUSH, GridCell.GRASS],
            [GridCell.GRASS, GridCell.GRASS, GridCell.GRASS],
        ],
    )
    player = Player(game_map)
    walls = arcade.SpriteList()
    slime = Slime(0, 0, SCALE, game_map, player, lambda: walls)
    slime.destination = (slime.center_x, slime.center_y)
    slime._path = []

    with patch("arcade.has_line_of_sight", return_value=True):
        slime.on_update(1 / 60)
        player.sprite.center_x = grid_to_pixels(2)
        player.sprite.center_y = grid_to_pixels(1)
        slime.on_update(1 / 60)

    assert slime.destination == slime.path[0]
    assert slime.path[-1] == (float(grid_to_pixels(2)), float(grid_to_pixels(1)))
    assert (float(grid_to_pixels(1)), float(grid_to_pixels(1))) in slime.path


def test_slime_targets_off_center_navmesh_node_when_bush_blocks_diagonal_center() -> (
    None
):
    game_map = Map(
        3,
        2,
        2,
        0,
        [
            [GridCell.SLIME, GridCell.BUSH, GridCell.GRASS],
            [GridCell.GRASS, GridCell.GRASS, GridCell.GRASS],
        ],
    )
    player = Player(game_map)
    walls = arcade.SpriteList()
    slime = Slime(0, 0, SCALE, game_map, player, lambda: walls)
    slime.destination = (slime.center_x, slime.center_y)
    slime._path = []

    player.sprite.center_x = navmesh_positions_in_cell(2, NAVMESH_NODES_PER_CELL)[0]
    player.sprite.center_y = navmesh_positions_in_cell(0, NAVMESH_NODES_PER_CELL)[2]

    with patch("arcade.has_line_of_sight", return_value=True):
        slime.on_update(1 / 60)

    assert slime.path[-1][1] == pytest.approx(
        navmesh_positions_in_cell(0, NAVMESH_NODES_PER_CELL)[2]
    )
    assert any(
        slime.path[-1][0] == pytest.approx(x)
        for x in navmesh_positions_in_cell(2, NAVMESH_NODES_PER_CELL)
    )
    assert slime.path[-1] != (float(grid_to_pixels(2)), float(grid_to_pixels(0)))


def test_slime_los_uses_current_obstacles() -> None:
    game_map = Map(
        3,
        3,
        2,
        0,
        [
            [GridCell.SLIME, GridCell.GRASS, GridCell.GRASS],
            [GridCell.GRASS, GridCell.GRASS, GridCell.GRASS],
            [GridCell.GRASS, GridCell.GRASS, GridCell.GRASS],
        ],
    )
    player = Player(game_map)

    current_obstacles_ref: list[arcade.Sprite] = []

    slime = Slime(0, 0, SCALE, game_map, player, lambda: current_obstacles_ref)
    slime.destination = (slime.center_x, slime.center_y)
    slime._path = []

    with patch("arcade.has_line_of_sight", return_value=False) as mock_los:
        slime.on_update(1 / 60)
        mock_los.assert_called_once()
        call_args = mock_los.call_args[0]
        assert call_args[2] is current_obstacles_ref
        assert len(call_args[2]) == 0

    blocker = arcade.Sprite(TEXTURE_BUSH, scale=SCALE)
    blocker.position = (grid_to_pixels(1), grid_to_pixels(1))
    current_obstacles_ref.append(blocker)

    with patch("arcade.has_line_of_sight", return_value=False) as mock_los:
        slime.on_update(1 / 60)
        mock_los.assert_called_once()
        call_args = mock_los.call_args[0]
        assert call_args[2] is current_obstacles_ref
        assert blocker in call_args[2]

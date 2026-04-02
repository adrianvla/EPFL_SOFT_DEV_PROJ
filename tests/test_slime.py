from unittest.mock import patch

import arcade

from constants import SCALE, SLIME_SPEED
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
    slime = Slime(0, 0, SCALE, game_map, player, walls)
    slime.destination = (slime.center_x, slime.center_y)
    slime._path = []

    with patch("arcade.has_line_of_sight", return_value=True):
        slime.on_update(1 / 60)

    assert slime.path == [
        (grid_to_pixels(1), grid_to_pixels(1)),
        (grid_to_pixels(2), grid_to_pixels(0)),
    ]
    assert slime.destination == (float(grid_to_pixels(1)), float(grid_to_pixels(1)))
    assert slime.center_x == grid_to_pixels(0) + SLIME_SPEED / 2**0.5
    assert slime.center_y == grid_to_pixels(0) + SLIME_SPEED / 2**0.5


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
    slime = Slime(0, 0, SCALE, game_map, player, walls)
    slime.center_x = grid_to_pixels(0) + 5
    slime.center_y = grid_to_pixels(0) + 3
    slime.destination = (slime.center_x, slime.center_y)
    slime._path = []

    with patch("arcade.has_line_of_sight", return_value=True):
        slime.on_update(1 / 60)

    assert slime.destination == (float(grid_to_pixels(0)), float(grid_to_pixels(0)))
    assert slime.path == [
        (grid_to_pixels(0), grid_to_pixels(0)),
        (grid_to_pixels(1), grid_to_pixels(1)),
        (grid_to_pixels(2), grid_to_pixels(0)),
    ]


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
    slime = Slime(0, 0, SCALE, game_map, player, walls)
    slime.destination = (slime.center_x, slime.center_y)
    slime._path = []

    positions: list[tuple[float, float]] = []
    with patch("arcade.has_line_of_sight", return_value=True):
        for _ in range(5):
            slime.on_update(1 / 60)
            positions.append((slime.center_x, slime.center_y))

    assert positions[0][0] < positions[-1][0]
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
    slime = Slime(0, 0, SCALE, game_map, player, walls)
    slime.destination = (slime.center_x, slime.center_y)
    slime._path = []

    with patch("arcade.has_line_of_sight", return_value=True):
        slime.on_update(1 / 60)
        player.sprite.center_x = grid_to_pixels(2)
        player.sprite.center_y = grid_to_pixels(1)
        slime.on_update(1 / 60)

    assert slime.destination == (float(grid_to_pixels(1)), float(grid_to_pixels(1)))
    assert slime.path == [
        (grid_to_pixels(1), grid_to_pixels(1)),
        (grid_to_pixels(2), grid_to_pixels(1)),
    ]

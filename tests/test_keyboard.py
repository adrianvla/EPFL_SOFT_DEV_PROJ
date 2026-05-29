import math

import arcade

from chunked_map import ChunkedMapManager
from constants import PLAYER_MOVEMENT_SPEED
from gameview import GameView
from map import GridCell, Map


def _make_open_map(player: tuple[int, int] = (2, 2)) -> Map:
    w, h = 10, 10
    grid = [[GridCell.GRASS] * w for _ in range(h)]
    for x in range(w):
        grid[0][x] = GridCell.BUSH
        grid[h - 1][x] = GridCell.BUSH
    for y in range(1, h - 1):
        grid[y][0] = GridCell.BUSH
        grid[y][w - 1] = GridCell.BUSH
    return Map(w, h, player[0], player[1], grid)


def _make_view(window: arcade.Window) -> GameView:
    game_map = _make_open_map()
    view = GameView(game_map, chunked_map_manager=ChunkedMapManager.from_map(game_map))
    window.show_view(view)
    return view


def test_opposite_key_overlap(window: arcade.Window) -> None:
    view = _make_view(window)

    view.on_key_press(arcade.key.RIGHT, 0)
    assert view.player.sprite.change_x > 0

    view.on_key_press(arcade.key.LEFT, 0)
    assert view.player.sprite.change_x < 0

    view.on_key_release(arcade.key.RIGHT, 0)
    assert view.player.sprite.change_x < 0

    view.on_key_release(arcade.key.LEFT, 0)
    assert view.player.sprite.change_x == 0


def test_opposite_key_overlap_vertical(window: arcade.Window) -> None:
    view = _make_view(window)

    view.on_key_press(arcade.key.UP, 0)
    assert view.player.sprite.change_y > 0

    view.on_key_press(arcade.key.DOWN, 0)
    assert view.player.sprite.change_y < 0

    view.on_key_release(arcade.key.UP, 0)
    assert view.player.sprite.change_y < 0

    view.on_key_release(arcade.key.DOWN, 0)
    assert view.player.sprite.change_y == 0


def test_diagonal_movement(window: arcade.Window) -> None:
    view = _make_view(window)

    view.on_key_press(arcade.key.RIGHT, 0)
    view.on_key_press(arcade.key.UP, 0)
    assert view.player.sprite.change_x > 0
    assert view.player.sprite.change_y > 0

    view.on_key_release(arcade.key.RIGHT, 0)
    assert view.player.sprite.change_x == 0
    assert view.player.sprite.change_y > 0

    view.on_key_release(arcade.key.UP, 0)
    assert view.player.sprite.change_x == 0
    assert view.player.sprite.change_y == 0


def test_diagonal_speed_is_normalized(window: arcade.Window) -> None:
    view = _make_view(window)

    view.on_key_press(arcade.key.RIGHT, 0)
    view.on_key_press(arcade.key.UP, 0)
    speed = math.hypot(view.player.sprite.change_x, view.player.sprite.change_y)
    assert math.isclose(speed, PLAYER_MOVEMENT_SPEED, rel_tol=1e-6)

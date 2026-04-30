"""Tests for the boomerang projectile."""

import arcade

from boomerang import Boomerang, BoomerangState
from chunked_map import ChunkedMapManager
from gameview import GameView
from map import GridCell, Map


def _make_boomerang_map() -> Map:
    """10x5 map with border bushes and open interior."""
    w, h = 10, 5
    grid = [[GridCell.GRASS] * w for _ in range(h)]
    for x in range(w):
        grid[0][x] = GridCell.BUSH
        grid[h - 1][x] = GridCell.BUSH
    for y in range(1, h - 1):
        grid[y][0] = GridCell.BUSH
        grid[y][w - 1] = GridCell.BUSH
    return Map(w, h, 1, 2, grid)


def _make_spinner_map() -> Map:
    """10x5 map with a horizontal spinner at (5,2) and player at (1,2)."""
    w, h = 10, 5
    grid = [[GridCell.GRASS] * w for _ in range(h)]
    for x in range(w):
        grid[0][x] = GridCell.BUSH
        grid[h - 1][x] = GridCell.BUSH
    for y in range(1, h - 1):
        grid[y][0] = GridCell.BUSH
        grid[y][w - 1] = GridCell.BUSH
    grid[2][5] = GridCell.SPINNER_H
    return Map(w, h, 1, 2, grid)


def _get_boomerang(view: GameView) -> Boomerang:
    """Extract the Boomerang weapon from the loadout."""
    weapon = view.loadout.weapons[Boomerang]
    assert isinstance(weapon, Boomerang)
    return weapon


def test_launch_sets_state(window: arcade.Window) -> None:
    game_map = _make_boomerang_map()
    view = GameView(game_map, chunked_map_manager=ChunkedMapManager.from_map(game_map))
    window.show_view(view)

    assert _get_boomerang(view).state == BoomerangState.INACTIVE

    view.on_key_press(arcade.key.D, 0)
    assert _get_boomerang(view).state == BoomerangState.LAUNCHING


def test_double_launch_ignored(window: arcade.Window) -> None:
    game_map = _make_boomerang_map()
    view = GameView(game_map, chunked_map_manager=ChunkedMapManager.from_map(game_map))
    window.show_view(view)

    view.on_key_press(arcade.key.D, 0)
    boomerang = _get_boomerang(view)
    assert boomerang.state == BoomerangState.LAUNCHING

    # Second launch while active should be ignored
    initial_x = boomerang._sprite.center_x
    view.on_key_press(arcade.key.D, 0)
    assert boomerang.state == BoomerangState.LAUNCHING


def test_boomerang_returns_after_max_range(window: arcade.Window) -> None:
    game_map = _make_boomerang_map()
    view = GameView(game_map, chunked_map_manager=ChunkedMapManager.from_map(game_map))
    window.show_view(view)

    # Face right, then let on_update process the facing change
    view.on_key_press(arcade.key.RIGHT, 0)
    window.test(1)
    view.on_key_release(arcade.key.RIGHT, 0)
    view.on_key_press(arcade.key.D, 0)

    # Run enough frames for the boomerang to reach wall and return
    window.test(120)

    assert _get_boomerang(view).state == BoomerangState.INACTIVE


def test_boomerang_kills_spinner(window: arcade.Window) -> None:
    game_map = _make_spinner_map()
    view = GameView(game_map, chunked_map_manager=ChunkedMapManager.from_map(game_map))
    window.show_view(view)

    assert len(view.enemies) == 1

    # Face right, let on_update process facing, then launch boomerang
    view.on_key_press(arcade.key.RIGHT, 0)
    window.test(1)
    view.on_key_release(arcade.key.RIGHT, 0)
    view.on_key_press(arcade.key.D, 0)

    # Run enough frames for boomerang to reach the spinner and return
    window.test(120)

    assert len(view.enemies) == 0


def test_boomerang_hits_wall_and_returns(window: arcade.Window) -> None:
    game_map = _make_boomerang_map()
    view = GameView(game_map, chunked_map_manager=ChunkedMapManager.from_map(game_map))
    window.show_view(view)

    # Face right, let on_update process facing, then launch
    view.on_key_press(arcade.key.RIGHT, 0)
    window.test(1)
    view.on_key_release(arcade.key.RIGHT, 0)
    view.on_key_press(arcade.key.D, 0)

    # After a few frames, boomerang should hit wall and start returning
    window.test(30)
    assert _get_boomerang(view).state == BoomerangState.RETURNING

    # After more frames, it should return to player
    window.test(90)
    assert _get_boomerang(view).state == BoomerangState.INACTIVE

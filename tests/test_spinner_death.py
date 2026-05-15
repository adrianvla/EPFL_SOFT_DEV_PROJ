"""Tests for spinner-player collision (death)."""

import arcade

from chunked_map import ChunkedMapManager
from gameview import GameView
from map import GridCell, Map
from utils import grid_to_pixels


def _make_spinner_death_map() -> Map:
    """5x3 map with player at (1,1) and horizontal spinner at (3,1)."""
    w, h = 5, 3
    grid = [[GridCell.GRASS] * w for _ in range(h)]
    for x in range(w):
        grid[0][x] = GridCell.BUSH
        grid[h - 1][x] = GridCell.BUSH
    for y in range(1, h - 1):
        grid[y][0] = GridCell.BUSH
        grid[y][w - 1] = GridCell.BUSH
    grid[1][3] = GridCell.SPINNER_H
    return Map(w, h, 1, 1, grid)


def test_spinner_kills_player(window: arcade.Window) -> None:
    game_map = _make_spinner_death_map()
    view = GameView(game_map, chunked_map_manager=ChunkedMapManager.from_map(game_map))
    window.show_view(view)

    # Place player directly on the spinner
    spinner = view.enemies[0]
    view.player.sprite.center_x = spinner.center_x
    view.player.sprite.center_y = spinner.center_y

    view.on_update(1 / 60)

    # View should have been replaced (player died)
    assert window.current_view is not view


def test_spinner_does_not_kill_at_distance(window: arcade.Window) -> None:
    game_map = _make_spinner_death_map()
    view = GameView(game_map, chunked_map_manager=ChunkedMapManager.from_map(game_map))
    window.show_view(view)

    # Player stays at start position, far from spinner
    window.test(5)

    # Player should still be alive
    assert window.current_view is view

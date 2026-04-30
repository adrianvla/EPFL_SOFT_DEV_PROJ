import arcade

from chunked_map import ChunkedMapManager
from gameview import GameView
from map import GridCell, Map
from utils import grid_to_pixels


def _make_crystal_map() -> Map:
    """Build a small map with the player and crystals at known positions.

    Layout (5x3, border bushes):
      xxxxx
      xP*_x   <- player at (1,1), crystal at (2,1)
      xxxxx
    """
    w, h = 5, 3
    grid = [[GridCell.GRASS] * w for _ in range(h)]
    for x in range(w):
        grid[0][x] = GridCell.BUSH
        grid[h - 1][x] = GridCell.BUSH
    for y in range(1, h - 1):
        grid[y][0] = GridCell.BUSH
        grid[y][w - 1] = GridCell.BUSH
    grid[1][2] = GridCell.CRYSTAL
    return Map(w, h, 1, 1, grid)


def test_collect_crystal(window: arcade.Window) -> None:
    game_map = _make_crystal_map()
    view = GameView(game_map, chunked_map_manager=ChunkedMapManager.from_map(game_map))
    window.show_view(view)

    assert len(view.crystals) == 1

    # Move right toward the crystal (1 tile = 32px away, at 4px/frame = 8 frames minimum)
    view.on_key_press(arcade.key.RIGHT, 0)
    window.test(30)

    assert len(view.crystals) == 0


def test_crystal_count_does_not_change_without_collection(
    window: arcade.Window,
) -> None:
    game_map = _make_crystal_map()
    view = GameView(game_map, chunked_map_manager=ChunkedMapManager.from_map(game_map))
    window.show_view(view)

    assert len(view.crystals) == 1

    # Run frames without moving - crystal should stay
    window.test(30)
    assert len(view.crystals) == 1

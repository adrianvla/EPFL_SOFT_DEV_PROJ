# Tests for hole mechanics

import arcade
import math

from chunked_map import ChunkedMapManager
from gameview import GameView
from map import GridCell, Map, load_map_from_string
from constants import TILE_SIZE, HOLE_FALL_DISTANCE
from utils import grid_to_pixels


def _make_hole_map(
    width: int, height: int, holes: list[tuple[int, int]], player: tuple[int, int]
) -> Map:
    grid = [[GridCell.GRASS] * width for _ in range(height)]
    for hx, hy in holes:
        grid[hy][hx] = GridCell.HOLE
    return Map(width, height, player[0], player[1], grid)


def test_hole_parsed_from_map_string() -> None:
    # The 'O' character in a map file produces a HOLE cell
    text = "width: 3\nheight: 3\n---\n   \n O \nP  \n---\n"
    m, _ = load_map_from_string(text)
    assert m.get(1, 1) == GridCell.HOLE


def test_player_falls_into_hole(window: arcade.Window) -> None:
    # Player standing on a hole center should die
    # Player starts at (2,1), hole at (2,1) — same position
    m = _make_hole_map(5, 3, [(2, 1)], (2, 1))
    view = GameView(m, chunked_map_manager=ChunkedMapManager.from_map(m))
    window.show_view(view)

    # One frame is enough — player is exactly on the hole
    window.test(1)

    # View should have been replaced (player died)
    assert window.current_view is not view


def test_player_walks_between_holes_with_gap(window: arcade.Window) -> None:
    # Player can walk between two holes separated by one grass cell
    # Holes at x=1 and x=3, player walks on x=2 (grass between them)
    # Distance from (2,1) to each hole center = 1 tile = 32px > 16
    m = _make_hole_map(5, 3, [(1, 1), (3, 1)], (2, 1))
    view = GameView(m, chunked_map_manager=ChunkedMapManager.from_map(m))
    window.show_view(view)

    # Run a few frames — player stays at (2,1), should not fall
    window.test(10)
    assert window.current_view is view


def test_player_cannot_pass_between_adjacent_holes(window: arcade.Window) -> None:
    # Player cannot walk between two adjacent holes without falling
    # Holes at x=1 and x=2, player starts at y=0 (safe) and moves up to y=1
    # Midpoint between hole centers at x=1.5 is 0.5 * 32 = 16px from each — exactly ≤ 16
    m = _make_hole_map(5, 3, [(1, 1), (2, 1)], (1, 0))
    view = GameView(m, chunked_map_manager=ChunkedMapManager.from_map(m))
    window.show_view(view)

    # Move player to exactly between the two holes
    px = (grid_to_pixels(1) + grid_to_pixels(2)) / 2
    py = grid_to_pixels(1)
    view.player.sprite.center_x = px
    view.player.sprite.center_y = py

    # Run one frame to trigger collision check
    window.test(1)

    # Player should have died
    assert window.current_view is not view


def test_hole_distance_just_outside(window: arcade.Window) -> None:
    # Player at distance > 16 from hole center should survive
    m = _make_hole_map(5, 3, [(2, 1)], (0, 0))
    view = GameView(m, chunked_map_manager=ChunkedMapManager.from_map(m))
    window.show_view(view)

    # Place player just outside fallradius  (17px away horizontally)
    hole_cx = grid_to_pixels(2)
    hole_cy = grid_to_pixels(1)
    view.player.sprite.center_x = hole_cx + 17
    view.player.sprite.center_y = hole_cy

    window.test(1)
    assert window.current_view is view


def test_hole_distance_exactly_16(window: arcade.Window) -> None:
    # Player at exactly 16px from hole center should fall
    m = _make_hole_map(5, 3, [(2, 1)], (0, 0))
    view = GameView(m, chunked_map_manager=ChunkedMapManager.from_map(m))
    window.show_view(view)

    hole_cx = grid_to_pixels(2)
    hole_cy = grid_to_pixels(1)
    view.player.sprite.center_x = hole_cx + 16
    view.player.sprite.center_y = hole_cy

    window.test(1)
    assert window.current_view is not view

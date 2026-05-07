import timeit

import arcade
import pytest

from gameview import GameView
from map import GridCell, Map
from utils import grid_to_pixels


def _make_lava_map(lava_count: int) -> Map:
    w = lava_count + 3
    h = 3
    grid = [[GridCell.GRASS] * w for _ in range(h)]

    for x in range(w):
        grid[0][x] = GridCell.BUSH
        grid[h - 1][x] = GridCell.BUSH

    for y in range(1, h - 1):
        grid[y][0] = GridCell.BUSH
        grid[y][w - 1] = GridCell.BUSH

    player_x = w // 2
    grid[1][player_x] = GridCell.GRASS

    for x in range(1, w - 1):
        if x != player_x:
            grid[1][x] = GridCell.LAVA

    return Map(w, h, player_x, 1, grid)


@pytest.mark.parametrize("lava_count", [10, 100, 1000, 10000])
def test_spatial_hash_performance(window: arcade.Window, lava_count: int) -> None:
    game_map = _make_lava_map(lava_count)
    view = GameView(game_map)
    window.show_view(view)

    number = 10000 if lava_count <= 100 else (1000 if lava_count <= 1000 else 100)

    res = timeit.timeit(
        lambda: arcade.check_for_collision_with_list(view.player.sprite, view.lava),
        number=number,
    )

    avg_time_us = (res / number) * 1_000_000
    print(
        f"\n  Lava count: {lava_count:>6} | "
        f"Iterations: {number:>5} | "
        f"Time per check: {avg_time_us:>10.2f} µs | "
        f"Spatial hash: ON"
    )


@pytest.mark.parametrize("lava_count", [10, 100, 1000, 10000])
def test_spatial_hash_comparison(window: arcade.Window, lava_count: int) -> None:
    game_map = _make_lava_map(lava_count)
    view = GameView(game_map)
    window.show_view(view)

    lava_no_hash = arcade.SpriteList(use_spatial_hash=False)
    for x, y, cell in game_map.items():
        if cell == GridCell.LAVA:
            sprite = arcade.Sprite(":resources:images/tiles/grassCenter.png", scale=2.0)
            sprite.position = (grid_to_pixels(x), grid_to_pixels(y))
            lava_no_hash.append(sprite)

    number = 10000 if lava_count <= 100 else (1000 if lava_count <= 1000 else 100)

    res_with = timeit.timeit(
        lambda: arcade.check_for_collision_with_list(view.player.sprite, view.lava),
        number=number,
    )

    res_without = timeit.timeit(
        lambda: arcade.check_for_collision_with_list(view.player.sprite, lava_no_hash),
        number=number,
    )

    avg_with_us = (res_with / number) * 1_000_000
    avg_without_us = (res_without / number) * 1_000_000
    ratio = avg_without_us / avg_with_us if avg_with_us > 0 else float("inf")

    print(
        f"\n  Count: {lava_count:>6} | "
        f"With SH: {avg_with_us:>10.2f} µs | "
        f"Without SH: {avg_without_us:>10.2f} µs | "
        f"Speedup: {ratio:>6.1f}x"
    )

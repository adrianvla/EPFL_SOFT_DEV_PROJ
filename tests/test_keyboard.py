import arcade

from main import create_default_world
from src.entities.player import MovementComponent
from src.window.gameview import GameView


def test_opposite_key_overlap(window: arcade.Window) -> None:
    """Press RIGHT, press LEFT, release RIGHT -> player should still move LEFT."""
    entities, player = create_default_world()
    view = GameView(entities, player)
    window.show_view(view)

    movement = player.get_component('movement', MovementComponent)
    assert movement is not None

    # Press RIGHT
    view.on_key_press(arcade.key.RIGHT, 0)
    assert movement.change_x > 0

    # Press LEFT while RIGHT is still held
    view.on_key_press(arcade.key.LEFT, 0)
    assert movement.change_x < 0  # last pressed key wins

    # Release RIGHT -> LEFT is still held, should keep moving left
    view.on_key_release(arcade.key.RIGHT, 0)
    assert movement.change_x < 0

    # Release LEFT -> no keys held, should stop
    view.on_key_release(arcade.key.LEFT, 0)
    assert movement.change_x == 0


def test_opposite_key_overlap_vertical(window: arcade.Window) -> None:
    """Press UP, press DOWN, release UP -> player should still move DOWN."""
    entities, player = create_default_world()
    view = GameView(entities, player)
    window.show_view(view)

    movement = player.get_component('movement', MovementComponent)
    assert movement is not None

    # Press UP
    view.on_key_press(arcade.key.UP, 0)
    assert movement.change_y > 0

    # Press DOWN while UP is still held
    view.on_key_press(arcade.key.DOWN, 0)
    assert movement.change_y < 0

    # Release UP -> DOWN is still held
    view.on_key_release(arcade.key.UP, 0)
    assert movement.change_y < 0

    # Release DOWN -> stop
    view.on_key_release(arcade.key.DOWN, 0)
    assert movement.change_y == 0

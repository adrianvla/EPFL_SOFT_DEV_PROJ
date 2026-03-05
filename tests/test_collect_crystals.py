import arcade

from main import create_default_world
from src.window.gameview import GameView


def test_collect_crystals(window: arcade.Window) -> None:
    entities, player = create_default_world()
    view = GameView(entities, player)
    window.show_view(view)

    INITIAL_CRYSTAL_COUNT = 3

    # Make sure we have the amount of crystals we expect at the start
    crystals = view.crystals
    assert crystals is not None
    assert len(crystals) == INITIAL_CRYSTAL_COUNT

    # Start moving right
    view.on_key_press(arcade.key.RIGHT, 0)

    # Let the game run for 1 second
    window.test(60)

    # We should have collected the first crystal
    crystals = view.crystals
    assert crystals is not None
    assert len(crystals) == INITIAL_CRYSTAL_COUNT - 1

    # Stop moving right, move up
    view.on_key_release(arcade.key.RIGHT, 0)
    view.on_key_press(arcade.key.UP, 0)

    # Let the game run for 1 more second
    window.test(60)

    # We should have collected the second crystal
    crystals = view.crystals
    assert crystals is not None
    assert len(crystals) == INITIAL_CRYSTAL_COUNT - 2

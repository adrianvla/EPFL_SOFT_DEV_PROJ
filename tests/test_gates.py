import arcade

from chunked_map import ChunkedMapManager
from constants import TILE_SIZE
from gameview import GameView
from map import GridCell, Map
from utils import grid_to_pixels
from switch_gate_system import GateState, SwitchGateSystem


def _make_gate_view(window: arcade.Window) -> tuple[GameView, SwitchGateSystem]:
    game_map = Map(
        4,
        3,
        1,
        1,
        [
            [GridCell.BUSH, GridCell.BUSH, GridCell.BUSH, GridCell.BUSH],
            [GridCell.BUSH, GridCell.GRASS, GridCell.GATE, GridCell.BUSH],
            [GridCell.BUSH, GridCell.BUSH, GridCell.BUSH, GridCell.BUSH],
        ],
    )
    sgs = SwitchGateSystem(
        switches=[{"id": "a", "x": 1, "y": 1, "state": "off"}],
        gates=[{"x": 2, "y": 1, "open_if": {"switch_is_on": "a"}}],
    )
    view = GameView(game_map, sgs, chunked_map_manager=ChunkedMapManager.from_map(game_map))
    window.show_view(view)
    return view, sgs


def test_closed_gate_is_in_player_blockers(window: arcade.Window) -> None:
    view, sgs = _make_gate_view(window)

    gate = sgs.gates[0]
    assert gate.state == GateState.CLOSED
    assert gate in view.obstacles


def test_open_gate_is_removed_from_player_blockers(window: arcade.Window) -> None:
    view, sgs = _make_gate_view(window)

    switch = sgs.get_switch("a")
    gate = sgs.gates[0]
    switch.toggle_state()
    view.on_update(1 / 60)

    assert gate.state == GateState.OPEN
    assert gate not in view.obstacles


def test_only_closed_gates_block_slime_line_of_sight(window: arcade.Window) -> None:
    view, sgs = _make_gate_view(window)

    gate = sgs.gates[0]
    blocked = arcade.has_line_of_sight((32, 48), (96, 48), view.obstacles)
    assert not blocked

    sgs.get_switch("a").toggle_state()
    view.on_update(1 / 60)

    assert gate.state == GateState.OPEN
    assert arcade.has_line_of_sight((32, 48), (96, 48), view.obstacles)


def test_gate_stays_single_sprite_when_closed() -> None:
    sgs = SwitchGateSystem(
        switches=[{"id": "a", "x": 1, "y": 1, "state": "off"}],
        gates=[{"x": 2, "y": 1, "open_if": {"switch_is_on": "a"}}],
    )

    gate = sgs.gates[0]
    assert gate.is_closed
    assert gate.position == (grid_to_pixels(2), grid_to_pixels(1))

    sgs.get_switch("a").toggle_state()
    gate.draw()

    assert not gate.is_closed
    assert gate.position == (grid_to_pixels(2), grid_to_pixels(1))


def test_open_gate_keeps_base_sprite_at_gate_cell() -> None:
    sgs = SwitchGateSystem(
        switches=[{"id": "a", "x": 1, "y": 1, "state": "on"}],
        gates=[{"x": 2, "y": 1, "open_if": {"switch_is_on": "a"}}],
    )

    gate = sgs.gates[0]
    assert gate.state == GateState.OPEN
    assert gate.position == (grid_to_pixels(2), grid_to_pixels(1))


def test_player_cannot_walk_through_closed_gate(window: arcade.Window) -> None:
    view, _ = _make_gate_view(window)

    start_x = view.player.sprite.center_x
    gate_x = grid_to_pixels(2)
    view.on_key_press(arcade.key.RIGHT, 0)
    window.test(TILE_SIZE)
    view.on_key_release(arcade.key.RIGHT, 0)

    assert view.player.sprite.center_x < gate_x
    assert view.player.sprite.center_x >= start_x

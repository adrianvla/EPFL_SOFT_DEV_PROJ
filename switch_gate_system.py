from __future__ import annotations # to not crash and burn, for future references, since we can't have .h files because this is python

from enum import Enum, auto
from typing import Any

import arcade
from utils import grid_to_pixels
from textures import (
    TEXTURE_SWITCH_OFF,
    TEXTURE_SWITCH_ON,
    TEXTURE_GATE_OPEN,
    TEXTURE_GATE_CLOSED,
)
from constants import SCALE


class SwitchState(Enum):
    OFF = auto()  # the order is important here.
    ON = auto()


class GateState(Enum):
    CLOSED = auto()  # the order is also important here.
    OPEN = auto()


class Switch(arcade.Sprite):
    id: str
    grid_x: int
    grid_y: int
    _state: SwitchState
    _impacted_gates: set[Gate]
    _draw_list: arcade.SpriteList[arcade.Sprite]

    def __init__(
        self, id: str, x: int, y: int, state: SwitchState = SwitchState.OFF
    ) -> None:
        self.id = id
        self.grid_x = x
        self.grid_y = y
        self._state = state
        super().__init__(
            self._get_texture(),
            scale=0.25,
        )
        self._impacted_gates = set()
        self.position = (grid_to_pixels(self.grid_x), grid_to_pixels(self.grid_y))
        self._draw_list = arcade.SpriteList()
        self._draw_list.append(self)

    def __hash__(self) -> int:
        return hash(self.id)

    def get_state(self) -> SwitchState:
        return self._state

    def set_state(self, state: SwitchState) -> None:
        self._state = state
        self.texture = self._get_texture()
        self._update_subscribers()

    def toggle_state(self) -> None:
        self._state = (
            SwitchState.ON if self._state == SwitchState.OFF else SwitchState.OFF
        )
        self.texture = self._get_texture()
        self._update_subscribers()

    def _update_subscribers(self) -> None:
        for gate in self._impacted_gates:
            gate.state = gate.compute_state()

    def subscribe(self, gate: Gate) -> None:
        self._impacted_gates.add(gate)

    def _get_texture(self) -> arcade.Texture:
        return (
            TEXTURE_SWITCH_ON if self._state == SwitchState.ON else TEXTURE_SWITCH_OFF
        )

    def draw(self) -> None:
        self.texture = self._get_texture()
        self._draw_list.draw()


class Gate(arcade.Sprite):
    grid_x: int
    grid_y: int
    open_if: dict[str, Any]
    sensitivity: set[str] = set()
    state: GateState = GateState.CLOSED
    _system: SwitchGateSystem
    _draw_list: arcade.SpriteList[arcade.Sprite]

    def __init__(
        self, x: int, y: int, open_if: dict[str, Any], system: SwitchGateSystem
    ) -> None:
        self.grid_x = x
        self.grid_y = y
        self.open_if = open_if
        self._system = system
        self.sensitivity = self._compute_sensitivity(open_if)
        self.state = self.compute_state()
        super().__init__(self._get_texture(), scale=SCALE)
        self.position = (grid_to_pixels(self.grid_x), grid_to_pixels(self.grid_y))
        self._draw_list = arcade.SpriteList()
        self._draw_list.append(self)

    def __hash__(self) -> int:
        return hash((self.grid_x, self.grid_y))

    def _compute_sensitivity(self, conditions: dict[str, Any] | list) -> set[str]:
        r: set[str] = set()

        if isinstance(conditions, list):
            for condition in conditions:
                r.update(self._compute_sensitivity(condition))
        else:
            for key, value in conditions.items():
                if key == "switch_is_on":
                    r.add(value)
                else:
                    r.update(self._compute_sensitivity(value))
        return r

    def compute_state(self) -> GateState:
        switches = {s.id: s.get_state() for s in self._system.switches}
        print(f"Recomputed state for gate {self.grid_x}, {self.grid_y}")

        def evaluate(conditions: dict[str, Any] | list) -> bool:
            if isinstance(conditions, list):
                return any(evaluate(c) for c in conditions)
            for key, value in conditions.items():
                if key == "switch_is_on":
                    return switches.get(value) == SwitchState.ON
                elif key == "not":
                    return not evaluate(value)
                elif key == "and":
                    return all(evaluate(item) for item in value)
                elif key == "or":
                    return any(evaluate(item) for item in value)
            return False

        return GateState.OPEN if evaluate(self.open_if) else GateState.CLOSED

    def _get_texture(self) -> arcade.Texture:
        return (
            TEXTURE_GATE_OPEN if self.state == GateState.OPEN else TEXTURE_GATE_CLOSED
        )

    @property
    def is_closed(self) -> bool:
        return self.state == GateState.CLOSED

    def draw(self) -> None:
        self.texture = self._get_texture()
        self._draw_list.draw()


class SwitchGateSystem:
    switches: list[Switch]
    gates: list[Gate]
    _id_to_switch: dict[str, Switch]
    _switch_configs: list[dict]
    _gate_configs: list[dict]

    def __init__(self, switches: list[dict], gates: list[dict]) -> None:
        self._switch_configs = list(switches)
        self._gate_configs = list(gates)
        self._id_to_switch = {}
        self.switches = [self._parse_switch(s) for s in switches]
        self.gates = [self._parse_gate(g) for g in gates]
        for switch in self.switches:
            self._id_to_switch[switch.id] = switch
        self._populate_switch_impact_gates()

    @property
    def switch_configs(self) -> list[dict]:
        return self._switch_configs

    @property
    def gate_configs(self) -> list[dict]:
        return self._gate_configs

    def add_tiled_copy(self, tile_x: int, tile_y: int, map_width: int, map_height: int) -> None:
        """Create switches and gates for a tile copy at the given tile offset."""
        if tile_x == 0 and tile_y == 0:
            return

        prefix = f"{tile_x}_{tile_y}"

        for sw_config in self._switch_configs:
            new_id = f"{sw_config['id']}_{prefix}"
            if new_id in self._id_to_switch:
                continue
            new_x = sw_config["x"] + tile_x * map_width
            new_y = sw_config["y"] + tile_y * map_height
            state_val = sw_config.get("state", "off")
            if isinstance(state_val, bool):
                state = SwitchState.ON if state_val else SwitchState.OFF
            else:
                state = SwitchState.ON if state_val == "on" else SwitchState.OFF
            switch = Switch(new_id, new_x, new_y, state)
            self.switches.append(switch)
            self._id_to_switch[new_id] = switch

        for gate_config in self._gate_configs:
            new_x = gate_config["x"] + tile_x * map_width
            new_y = gate_config["y"] + tile_y * map_height
            new_open_if = self._rewrite_open_if(gate_config["open_if"], prefix)
            gate = Gate(new_x, new_y, new_open_if, self)
            self.gates.append(gate)

        self._populate_switch_impact_gates()

    def _rewrite_open_if(self, open_if: Any, prefix: str) -> Any:
        if isinstance(open_if, list):
            return [self._rewrite_open_if(item, prefix) for item in open_if]
        result = {}
        for key, value in open_if.items():
            if key == "switch_is_on":
                result[key] = f"{value}_{prefix}"
            elif key in ("and", "or", "not"):
                result[key] = self._rewrite_open_if(value, prefix)
            else:
                result[key] = value
        return result

    def _parse_switch(self, switch_data: dict) -> Switch:
        id = switch_data["id"]
        x = switch_data["x"]
        y = switch_data["y"]
        state_val = switch_data.get("state", "off")
        if isinstance(state_val, bool):
            state = SwitchState.ON if state_val else SwitchState.OFF
        else:
            state = SwitchState.ON if state_val == "on" else SwitchState.OFF
        return Switch(id, x, y, state)

    def _parse_gate(self, gate_data: dict) -> Gate:
        x = gate_data["x"]
        y = gate_data["y"]
        open_if = gate_data["open_if"]
        return Gate(x, y, open_if, self)

    def get_switch(self, id: str) -> Switch:
        return self._id_to_switch[id]

    def _populate_switch_impact_gates(
        self,
    ) -> None:  # subscribe gate to this switch so we can call its recalculation function (compute state) when this switch changes
        for gate in self.gates:
            for switch_id in gate.sensitivity:
                self.get_switch(switch_id).subscribe(
                    gate
                )  # to then update the gate's state when the switch changes automatically and reactively.

    def draw(self) -> None:
        for gate in self.gates:
            gate.draw()
        for switch in self.switches:
            switch.draw()

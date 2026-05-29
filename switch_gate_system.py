from __future__ import annotations # to not crash and burn, for future references, since we can't have .h files because this is python

from abc import ABC, abstractmethod
from enum import Enum, auto
from typing import TypeAlias

import weakref

import arcade

from mixins import DrawableSprite
from utils import grid_to_pixels
from textures import (
    TEXTURE_SWITCH_OFF,
    TEXTURE_SWITCH_ON,
    TEXTURE_GATE_OPEN,
    TEXTURE_GATE_CLOSED,
)
from constants import SCALE


OpenIfExpr: TypeAlias = dict[str, "str | list[OpenIfExpr]"] # recursive type to type whatever our gates are going to have as a binary tree of expressions


class SwitchState(Enum):
    OFF = auto()
    ON = auto()


class GateState(Enum):
    CLOSED = auto()
    OPEN = auto()


class StateDrawable(arcade.Sprite, DrawableSprite, ABC):
    """Base for switch/gate entities with sprite and state."""

    grid_x: int
    grid_y: int

    def __init__(self, x: int, y: int, scale: float) -> None:
        self.grid_x = x
        self.grid_y = y
        super().__init__(self._get_texture(), scale=scale)
        self.position = (grid_to_pixels(self.grid_x), grid_to_pixels(self.grid_y))
        self._init_drawable()

    @abstractmethod
    def _get_texture(self) -> arcade.Texture:
        ...

    def draw(self) -> None:
        self.texture = self._get_texture()
        self._draw_list.draw()


class Switch(StateDrawable):
    id: str
    _state: SwitchState
    _impacted_gates: weakref.WeakSet[Gate] # we use weakref

    def __init__(
        self, id: str, x: int, y: int, state: SwitchState = SwitchState.OFF
    ) -> None:
        self.id = id
        self._state = state
        self._impacted_gates = weakref.WeakSet()
        super().__init__(x, y, 0.25)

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


class Gate(StateDrawable):
    open_if: OpenIfExpr
    sensitivity: set[str] = set()
    state: GateState = GateState.CLOSED
    _system: weakref.ref[SwitchGateSystem]

    def __init__(
        self, x: int, y: int, open_if: OpenIfExpr, system: SwitchGateSystem
    ) -> None:
        self.open_if = open_if
        self._system = weakref.ref(system)
        self.sensitivity = self._compute_sensitivity(open_if)
        self.state = self.compute_state()
        super().__init__(x, y, SCALE)

    def __hash__(self) -> int:
        return hash((self.grid_x, self.grid_y))

    def _compute_sensitivity(self, conditions: OpenIfExpr | list[OpenIfExpr]) -> set[str]:
        r: set[str] = set()

        if isinstance(conditions, list):
            for condition in conditions:
                r.update(self._compute_sensitivity(condition))
            return r

        for key, value in conditions.items():
            if key == "switch_is_on":
                assert isinstance(value, str)
                r.add(value)
            elif isinstance(value, list):
                r.update(self._compute_sensitivity(value))
        return r

    def compute_state(self) -> GateState:
        system = self._system()
        if system is None:
            return self.state
        switches = {s.id: s.get_state() for s in system.switches}
        # print(f"Recomputed state for gate {self.grid_x}, {self.grid_y}")

        def evaluate(conditions: OpenIfExpr | list[OpenIfExpr]) -> bool:
            if isinstance(conditions, list):
                return any(evaluate(c) for c in conditions)
            for key, value in conditions.items():
                if key == "switch_is_on":
                    assert isinstance(value, str)
                    return switches.get(value) == SwitchState.ON
                elif key == "not":
                    assert isinstance(value, list)
                    return not evaluate(value)
                elif key == "and":
                    assert isinstance(value, list)
                    return all(evaluate(item) for item in value)
                elif key == "or":
                    assert isinstance(value, list)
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
            open_if = gate_config["open_if"]
            assert isinstance(open_if, dict)
            new_open_if = self._rewrite_open_if(open_if, prefix)
            gate = Gate(new_x, new_y, new_open_if, self)
            self.gates.append(gate)

        self._populate_switch_impact_gates()

    def _rewrite_open_if(self, open_if: OpenIfExpr, prefix: str) -> OpenIfExpr:
        result: OpenIfExpr = {}
        for key, value in open_if.items():
            assert isinstance(key, str)
            if key == "switch_is_on":
                assert isinstance(value, str)
                result[key] = f"{value}_{prefix}"
            elif key in ("and", "or", "not"):
                assert isinstance(value, list)
                result[key] = [self._rewrite_open_if(item, prefix) for item in value]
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
        assert isinstance(open_if, dict)
        return Gate(x, y, open_if, self)

    def get_switch(self, id: str) -> Switch:
        return self._id_to_switch[id]

    def _populate_switch_impact_gates(
        self,
    ) -> None:  # subscribe gate to this switch so we can call its recalculation function (compute state) when this switch changes
        for gate in self.gates:
            for switch_id in gate.sensitivity:
                self.get_switch(switch_id).subscribe(gate) # to then update the gate's state when the switch changes automatically and reactively.

    def draw(self) -> None:
        for gate in self.gates:
            gate.draw()
        for switch in self.switches:
            switch.draw()


def handle_weapon_switch_collisions(sprite: arcade.Sprite, switches: list[Switch], hit_switches: set[str]) -> None:
    for switch in switches:
        if arcade.check_for_collision(sprite, switch):
            if switch.id not in hit_switches:
                switch.toggle_state()
                hit_switches.add(switch.id)
        else:
            hit_switches.discard(switch.id)

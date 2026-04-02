from enum import Enum, auto
from typing import Any


class SwitchState(Enum):
    OFF = auto()  # the order is important here.
    ON = auto()


class GateState(Enum):
    CLOSED = auto()  # the order is also important here.
    OPEN = auto()


class Switch:
    id: str
    x: int
    y: int
    _state: SwitchState
    _impacted_gates: set[Gate]

    def __init__(
        self, id: str, x: int, y: int, state: SwitchState = SwitchState.OFF
    ) -> None:
        self.id = id
        self.x = x
        self.y = y
        self._state = state
        self._impacted_gates = set()

    def __hash__(self):
        return hash(self.id)

    def get_state(self) -> SwitchState:
        return self._state

    def set_state(self, state: SwitchState) -> None:
        self._state = state
        self.__update_subscribers()

    def toggle_state(self) -> None:
        self._state = (
            SwitchState.ON if self._state == SwitchState.OFF else SwitchState.OFF
        )
        self.__update_subscribers()

    def __update_subscribers(self) -> None:
        for gate in self._impacted_gates:
            gate.state = gate.compute_state()

    def subscribe(self, gate: Gate) -> None:
        self._impacted_gates.add(gate)


class Gate:
    x: int
    y: int
    open_if: dict[str, Any]
    sensitivity: set[str] = set()
    state: GateState = GateState.CLOSED
    _system: SwitchGateSystem

    def __init__(
        self, x: int, y: int, open_if: dict[str, Any], system: SwitchGateSystem
    ) -> None:
        self.x = x
        self.y = y
        self.open_if = open_if
        self._system = system
        self.sensitivity = self._compute_sensitivity(open_if)
        self.state = self.compute_state()

    def __hash__(self) -> int:
        return hash((self.x, self.y))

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
        print(f"Recomputed state for gate {self.x}, {self.y}")

        def evaluate(conditions: dict[str, Any] | list) -> bool:
            if isinstance(conditions, list):
                return any(evaluate(c) for c in conditions)
            for key, value in conditions.items():
                if key == "switch_is_on":
                    return switches.get(value) == SwitchState.ON
                elif key == "not":
                    return not evaluate(value)
                elif key in ("and", "or"):
                    return evaluate(value)
            return False

        return GateState.OPEN if evaluate(self.open_if) else GateState.CLOSED


class SwitchGateSystem:
    switches: list[Switch]
    gates: list[Gate]
    _id_to_switch: dict[str, Switch] = {}

    def __init__(self, switches: list[dict], gates: list[dict]) -> None:
        self.switches = [self.__parse_switch(s) for s in switches]
        self.gates = [self.__parse_gate(g) for g in gates]
        self.__populate_switch_impact_gates()
        for switch in self.switches:
            self._id_to_switch[switch.id] = switch


    def __parse_switch(self, switch_data: dict) -> Switch:
        id = switch_data["id"]
        x = switch_data["x"]
        y = switch_data["y"]
        state_str = switch_data.get("state", "off")
        state = SwitchState.ON if state_str == "on" else SwitchState.OFF
        return Switch(id, x, y, state)

    def __parse_gate(self, gate_data: dict) -> Gate:
        x = gate_data["x"]
        y = gate_data["y"]
        open_if = gate_data["open_if"]
        return Gate(x, y, open_if, self)
    def get_switch(self, id: str) -> Switch:
        return self._id_to_switch[id]

    def __populate_switch_impact_gates(
        self,
    ) -> None:  # subscribe gate to this switch so we can call its recalculation function (compute state) when this switch changes
        for gate in self.gates:
            for switch_id in gate.sensitivity:
                self.get_switch(switch_id).subscribe(gate)  # to then update the gate's state when the switch changes automatically and reactively.

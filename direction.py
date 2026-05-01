from __future__ import annotations # to not crash on forward refs

import math
from enum import Enum, auto


class Direction(Enum):
    """Cardinal directions used for player facing and movement."""

    NORD = auto()
    EST = auto()
    SUD = auto()
    OUEST = auto()

    @property
    def dx(self) -> int:
        return _DX[self]

    @property
    def dy(self) -> int:
        return _DY[self]

    @property
    def opposite(self) -> "Direction":
        return _OPPOSITE[self]


_DX: dict[Direction, int] = {
    Direction.EST: 1,
    Direction.OUEST: -1,
    Direction.NORD: 0,
    Direction.SUD: 0,
}

_DY: dict[Direction, int] = {
    Direction.NORD: 1,
    Direction.SUD: -1,
    Direction.EST: 0,
    Direction.OUEST: 0,
}

_OPPOSITE: dict[Direction, Direction] = {
    Direction.NORD: Direction.SUD,
    Direction.SUD: Direction.NORD,
    Direction.EST: Direction.OUEST,
    Direction.OUEST: Direction.EST,
}


class AngledDirection:
    """A continuous direction defined by an angle in radians."""

    def __init__(self, angle: float = 0.0) -> None:
        self._angle = angle

    @property
    def angle(self) -> float:
        return self._angle

    @angle.setter
    def angle(self, value: float) -> None:
        self._angle = value

    @property
    def dx(self) -> float:
        return math.cos(self._angle)

    @property
    def dy(self) -> float:
        return math.sin(self._angle)

    @property
    def opposite(self) -> AngledDirection:
        return AngledDirection(self._angle + math.pi)

    def __add__(self, other: "AngledDirection | float") -> "AngledDirection":
        if isinstance(other, AngledDirection): # Type check
            return AngledDirection(self._angle + other._angle)
        return AngledDirection(self._angle + other)

    def __sub__(self, other: "AngledDirection | float") -> "AngledDirection":
        if isinstance(other, AngledDirection):
            return AngledDirection(self._angle - other._angle)
        return AngledDirection(self._angle - other)

    def __mul__(self, scalar: float) -> AngledDirection:
        return AngledDirection(self._angle * scalar) # multiplier 2 vecteurs ne fait pas sens

    def __truediv__(self, scalar: float) -> AngledDirection:
        return AngledDirection(self._angle / scalar)

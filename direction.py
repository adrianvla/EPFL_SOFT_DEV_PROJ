from enum import Enum


class Direction(Enum):
    """Cardinal directions used for player facing and movement."""

    NORD = 0
    EST = 1
    SUD = 2
    OUEST = 3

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

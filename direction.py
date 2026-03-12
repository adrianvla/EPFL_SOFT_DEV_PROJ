from enum import Enum


class Direction(Enum):
    NORD = 0
    EST = 1
    SUD = 2
    OUEST = 3

    @property
    def dx(self) -> int:
        return {Direction.EST: 1, Direction.OUEST: -1}.get(self, 0)

    @property
    def dy(self) -> int:
        return {Direction.NORD: 1, Direction.SUD: -1}.get(self, 0)

    @property
    def opposite(self) -> "Direction":
        return {Direction.NORD: Direction.SUD, Direction.SUD: Direction.NORD,
                Direction.EST: Direction.OUEST, Direction.OUEST: Direction.EST}[self]
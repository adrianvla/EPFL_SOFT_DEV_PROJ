from enum import Enum


class GridCell(Enum):
    GRASS = "grass"
    BUSH = "bush"
    CRYSTAL = "crystal"
    SPINNER_H = "spinner_h"
    SPINNER_V = "spinner_v"
    HOLE = "hole"
    BAT = "bat"
    SLIME = "slime"
    SWITCH = "switch"
    GATE = "gate"
    LAVA = "lava"


class InvalidMapFileException(Exception):
    pass

from enum import Enum
from typing import Final


class GridCell(Enum):
    GRASS = "grass"
    BUSH = "bush"
    CRYSTAL = "crystal"
    SPINNER_H = "spinner_h"
    SPINNER_V = "spinner_v"


class InvalidMapFileException(Exception):
    pass


class Map:
    _width: Final[int]
    _height: Final[int]
    _player_start_x: Final[int]
    _player_start_y: Final[int]
    _grid: Final[list[list[GridCell]]]

    def __init__(
        self,
        width: int,
        height: int,
        player_start_x: int,
        player_start_y: int,
        grid: list[list[GridCell]],
    ) -> None:
        self._width = width
        self._height = height
        self._player_start_x = player_start_x
        self._player_start_y = player_start_y
        self._grid = [row[:] for row in grid] #copy

    @property
    def width(self) -> int:
        return self._width

    @property
    def height(self) -> int:
        return self._height

    @property
    def player_start_x(self) -> int:
        return self._player_start_x

    @property
    def player_start_y(self) -> int:
        return self._player_start_y

    def get(self, x: int, y: int) -> GridCell:
        if x < 0 or x >= self._width or y < 0 or y >= self._height:
            raise IndexError(f"Grid coordinates ({x}, {y}) out of bounds for {self._width}x{self._height} map")
        return self._grid[y][x]


_CHAR_TO_CELL: dict[str, GridCell] = {
    " ": GridCell.GRASS,
    "x": GridCell.BUSH,
    "*": GridCell.CRYSTAL,
    "s": GridCell.SPINNER_H,
    "S": GridCell.SPINNER_V,
    "P": GridCell.GRASS,  # player start is grass underneath
}


def load_map_from_string(text: str) -> Map:
    """Parse a map from a string in the map file format.

    Raises InvalidMapFileException on any format error.
    """
    lines = text.split("\n")
    idx = 0

    # ── Parse configuration section ─────────────────────────────
    config: dict[str, str] = {}
    found_separator = False
    while idx < len(lines):
        line = lines[idx]
        idx += 1
        if line == "---":
            found_separator = True
            break
        if ":" not in line:
            raise InvalidMapFileException(f"Invalid config line: '{line}'")
        key, _, value = line.partition(": ")
        if _ != ": ":
            raise InvalidMapFileException(f"Invalid config format (expected 'key: value'): '{line}'")
        config[key] = value

    if not found_separator:
        raise InvalidMapFileException("Missing '---' separator after configuration")

    # Extract width and height
    if "width" not in config:
        raise InvalidMapFileException("Missing 'width' in configuration")
    if "height" not in config:
        raise InvalidMapFileException("Missing 'height' in configuration")

    try:
        w = int(config["width"])
    except ValueError:
        raise InvalidMapFileException(f"Invalid width: '{config['width']}'")
    try:
        h = int(config["height"])
    except ValueError:
        raise InvalidMapFileException(f"Invalid height: '{config['height']}'")

    if w <= 0:
        raise InvalidMapFileException(f"Width must be strictly positive, got {w}")
    if h <= 0:
        raise InvalidMapFileException(f"Height must be strictly positive, got {h}")

    # ── Parse grid section ──────────────────────────────────────
    raw_rows: list[str] = []
    found_end = False
    while idx < len(lines):
        line = lines[idx]
        idx += 1
        if line == "---":
            found_end = True
            break
        raw_rows.append(line)

    if not found_end:
        raise InvalidMapFileException("Missing '---' terminator after map grid")

    if len(raw_rows) != h:
        raise InvalidMapFileException(f"Expected {h} grid rows, got {len(raw_rows)}")

    player_x: int | None = None
    player_y: int | None = None
    grid: list[list[GridCell]] = []

    # First raw row = top of the map = y index h-1
    for row_idx, raw_line in enumerate(raw_rows):
        y = h - 1 - row_idx

        if len(raw_line) > w:
            raise InvalidMapFileException(
                f"Row {row_idx} has {len(raw_line)} characters, but width is {w}"
            )

        # Pad to width with spaces
        padded = raw_line.ljust(w)

        row: list[GridCell] = []
        for x, ch in enumerate(padded):
            if ch not in _CHAR_TO_CELL:
                raise InvalidMapFileException(f"Unknown character '{ch}' at ({x}, {y})")
            if ch == "P":
                if player_x is not None:
                    raise InvalidMapFileException("Multiple player start positions found")
                player_x = x
                player_y = y
            row.append(_CHAR_TO_CELL[ch])
        grid.append(row)

    if player_x is None or player_y is None:
        raise InvalidMapFileException("No player start position ('P') found")

    # raw_rows were top-to-bottom, so grid[0] = y=h-1, grid[h-1] = y=0
    # We need grid indexed by y, so reverse
    grid.reverse()

    return Map(w, h, player_x, player_y, grid)


def load_map_from_file(path: str) -> Map:
    """Load a map from a file path.

    Raises InvalidMapFileException on format errors,
    and FileNotFoundError / OSError on I/O errors.
    """
    with open(path, "r") as f:
        return load_map_from_string(f.read())


def _build_decouverte() -> Map:
    """Build the hard-coded 'découverte' map (40×20)."""
    w, h = 40, 20
    grid: list[list[GridCell]] = [
        [GridCell.GRASS] * w for _ in range(h)
    ]

    # Border bushes
    for x in range(w):
        grid[0][x] = GridCell.BUSH
        grid[h - 1][x] = GridCell.BUSH
    for y in range(1, h - 1):
        grid[y][0] = GridCell.BUSH
        grid[y][w - 1] = GridCell.BUSH

    # Interior bushes
    for bx, by in [(3, 6), (7, 2), (2, 10), (3, 8)]:
        grid[by][bx] = GridCell.BUSH

    # Crystals
    for cx, cy in [(5, 2), (6, 5), (3, 5)]:
        grid[cy][cx] = GridCell.CRYSTAL

    return Map(w, h, 2, 2, grid)


MAP_DECOUVERTE: Final[Map] = _build_decouverte()


def compute_spinner_limits(
    map: Map, x: int, y: int, horizontal: bool
) -> tuple[int, int]:
    """Compute the movement limits for a spinner at grid position (x, y).

    For a horizontal spinner, returns (left_x, right_x) in grid coordinates:
    the spinner bounces between these two columns (inclusive).

    For a vertical spinner, returns (bottom_y, top_y) in grid coordinates:
    the spinner bounces between these two rows (inclusive).

    The limits are the nearest non-BUSH cells before hitting a bush (or the
    map edge) in each direction.
    """
    if horizontal:
        # Scan left for the nearest bush or map edge
        left = x
        for lx in range(x - 1, -1, -1):
            if map.get(lx, y) == GridCell.BUSH:
                break
            left = lx

        # Scan right for the nearest bush or map edge
        right = x
        for rx in range(x + 1, map.width):
            if map.get(rx, y) == GridCell.BUSH:
                break
            right = rx

        return (left, right)
    else:
        # Scan down for the nearest bush or map edge
        bottom = y
        for by in range(y - 1, -1, -1):
            if map.get(x, by) == GridCell.BUSH:
                break
            bottom = by

        # Scan up for the nearest bush or map edge
        top = y
        for ty in range(y + 1, map.height):
            if map.get(x, ty) == GridCell.BUSH:
                break
            top = ty

        return (bottom, top)
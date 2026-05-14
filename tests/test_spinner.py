# Tests for spinner limit computation (pure-Python, no Arcade dependency)

from map import GridCell, Map
from spinner import Spinner
from utils import grid_to_pixels


def _make_map(width: int, height: int, cells: dict[tuple[int, int], GridCell],
              player: tuple[int, int] = (0, 0)) -> Map:
    grid = [[GridCell.GRASS] * width for _ in range(height)]
    for (x, y), cell in cells.items():
        grid[y][x] = cell
    return Map(width, height, player[0], player[1], grid)


# ── Horizontal spinner tests ────────────────────────────────────────

class TestHorizontalSpinnerLimits:
    def test_open_row(self) -> None:
        m = _make_map(10, 3, {(5, 1): GridCell.SPINNER_H})
        boundary = Spinner._compute_boundary(m, 5, 1, horizontal=True)
        assert boundary.left == grid_to_pixels(0)
        assert boundary.right == grid_to_pixels(9)

    def test_bounded_by_bushes(self) -> None:
        m = _make_map(10, 3, {
            (2, 1): GridCell.BUSH,
            (5, 1): GridCell.SPINNER_H,
            (8, 1): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 5, 1, horizontal=True)
        assert boundary.left == grid_to_pixels(3)
        assert boundary.right == grid_to_pixels(7)

    def test_adjacent_bush_left(self) -> None:
        m = _make_map(10, 3, {
            (3, 1): GridCell.BUSH,
            (4, 1): GridCell.SPINNER_H,
        })
        boundary = Spinner._compute_boundary(m, 4, 1, horizontal=True)
        assert boundary.left == grid_to_pixels(4)
        assert boundary.right == grid_to_pixels(9)

    def test_adjacent_bush_right(self) -> None:
        m = _make_map(10, 3, {
            (4, 1): GridCell.SPINNER_H,
            (5, 1): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 4, 1, horizontal=True)
        assert boundary.left == grid_to_pixels(0)
        assert boundary.right == grid_to_pixels(4)

    def test_at_left_edge(self) -> None:
        m = _make_map(5, 3, {
            (0, 1): GridCell.SPINNER_H,
            (3, 1): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 0, 1, horizontal=True)
        assert boundary.left == grid_to_pixels(0)
        assert boundary.right == grid_to_pixels(2)

    def test_at_right_edge(self) -> None:
        m = _make_map(5, 3, {
            (1, 1): GridCell.BUSH,
            (4, 1): GridCell.SPINNER_H,
        })
        boundary = Spinner._compute_boundary(m, 4, 1, horizontal=True)
        assert boundary.left == grid_to_pixels(2)
        assert boundary.right == grid_to_pixels(4)

    def test_boxed_in(self) -> None:
        m = _make_map(5, 3, {
            (1, 1): GridCell.BUSH,
            (2, 1): GridCell.SPINNER_H,
            (3, 1): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 2, 1, horizontal=True)
        assert boundary.left == grid_to_pixels(2)
        assert boundary.right == grid_to_pixels(2)


# ── Vertical spinner tests ──────────────────────────────────────────

class TestVerticalSpinnerLimits:
    def test_open_column(self) -> None:
        m = _make_map(3, 10, {(1, 5): GridCell.SPINNER_V})
        boundary = Spinner._compute_boundary(m, 1, 5, horizontal=False)
        assert boundary.bottom == grid_to_pixels(0)
        assert boundary.top == grid_to_pixels(9)

    def test_bounded_by_bushes(self) -> None:
        m = _make_map(3, 10, {
            (1, 2): GridCell.BUSH,
            (1, 5): GridCell.SPINNER_V,
            (1, 8): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 1, 5, horizontal=False)
        assert boundary.bottom == grid_to_pixels(3)
        assert boundary.top == grid_to_pixels(7)

    def test_adjacent_bush_below(self) -> None:
        m = _make_map(3, 10, {
            (1, 3): GridCell.BUSH,
            (1, 4): GridCell.SPINNER_V,
        })
        boundary = Spinner._compute_boundary(m, 1, 4, horizontal=False)
        assert boundary.bottom == grid_to_pixels(4)
        assert boundary.top == grid_to_pixels(9)

    def test_adjacent_bush_above(self) -> None:
        m = _make_map(3, 10, {
            (1, 4): GridCell.SPINNER_V,
            (1, 5): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 1, 4, horizontal=False)
        assert boundary.bottom == grid_to_pixels(0)
        assert boundary.top == grid_to_pixels(4)

    def test_boxed_in(self) -> None:
        m = _make_map(3, 5, {
            (1, 1): GridCell.BUSH,
            (1, 2): GridCell.SPINNER_V,
            (1, 3): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 1, 2, horizontal=False)
        assert boundary.bottom == grid_to_pixels(2)
        assert boundary.top == grid_to_pixels(2)
